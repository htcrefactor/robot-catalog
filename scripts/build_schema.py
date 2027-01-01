#!/usr/bin/env python3
"""Build the published JSON Schema for a robot record (issue #272).

Writes data/schema/robot.schema.json (JSON Schema draft 2020-12) from the field registries the
catalog already keeps and scripts/validate.py already enforces:

  * record fields (data/robots.json): validation keywords from the vocabularies scripts/validate.py
    declares (read from its source with ast, never executed), labels from assets/i18n.js
    (FIELD_LABEL) and meaning text from assets/data-i18n.js (DATA_FIELDS), in English and Korean;
  * full-spec keys (data/spec_keys.json, the same 944 keys as data/api/fields/): key, group, unit,
    label_en, the Korean glossary text (data/glossary.json), the stored value types observed in
    data/specs/*.json and the categories that publish the key.

Empty stays allowed on every field: every optional field accepts null, no field but the four the
API requires (id, name, manufacturer, category) is required, and a full-spec key accepts null or an
empty string. Values and source URLs pass through as stored — nothing is derived, scored or ranked.
Unconfirmed records (verification: "unconfirmed" or null) are valid like any other.

The output is deterministic (no clock of its own: version and date come from robots.json meta), so
re-running on unchanged input produces byte-identical output, which scripts/validate.py checks.

Run after scripts/merge.py (merge.py calls write_all()), then scripts/validate.py.
"""
import ast
import glob
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_api  # noqa: E402  (BASE, API_BASE and the site's category order)
import build_usecases as uc  # noqa: E402  (load_strings: assets/i18n.js EN/KO)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = build_api.BASE
SCHEMA_REL = os.path.join("data", "schema", "robot.schema.json")
README_REL = os.path.join("data", "schema", "README.md")
CLIENT_REL = os.path.join("clients", "python", "robotcatalog.py")
SCHEMA_URL = BASE + "data/schema/robot.schema.json"
DIALECT = "https://json-schema.org/draft/2020-12/schema"

# The vocabularies scripts/validate.py declares as module-level literals. They are read from the
# source with ast.literal_eval so the schema and the validator cannot drift apart.
VALIDATE_CONSTANTS = [
    "CATS", "KINDS", "PRECISIONS", "ORDER_MODES", "AVAIL_KEYS", "DIST_KEYS", "INTEROP_KEYS",
    "INTEROP_CATS", "FLEET_PROTOCOLS", "INTERFACES", "DOWNLOAD_TYPES", "DOWNLOAD_KEYS",
    "BATTERY_KEYS", "DOCK_TYPES", "BATTERY_CERTS", "TERRAIN_NUM", "TERRAIN_STAIRS", "SDK_KEYS",
    "SDK_LANGS", "ROS_DISTROS", "API_ACCESS", "KR_KINDS", "SIM_KEYS", "DEV_ASSET_TYPES", "DEV_ASSET_KEYS",
]

# Labels (EN/KO) for record fields the site's FIELD_LABEL map does not name. Short UI labels.
LABEL_OVERRIDE = {
    "id": ("Robot ID", "로봇 ID"),
    "api_access": ("API access", "API 제공 방식"),
    "api_source": ("API source", "API 출처"),
    "ros2_support": ("ROS 2 support", "ROS 2 지원"),
    "ros2_url": ("ROS 2 URL", "ROS 2 URL"),
    "ros_distros": ("ROS distributions", "ROS 배포판"),
    "ros_source": ("ROS source", "ROS 출처"),
    "sim_models": ("Simulation models", "시뮬레이션 모델"),
    "announced_date_source": ("Announced date source", "발표일 출처"),
    "preorder_open_date_source": ("Pre-order open date source", "사전 주문 개시일 출처"),
    "first_delivery_date": ("First delivery date", "첫 인도일"),
    "first_delivery_date_source": ("First delivery date source", "첫 인도일 출처"),
    "ship_window_source": ("Ship window source", "출하 시기 출처"),
    "certifications": ("Certifications", "인증"),
    "safety_standards": ("Safety standards", "안전 기준"),
    "safety_pl": ("Safety performance level", "안전 성능 등급"),
    "safety_note": ("Safety note", "안전 비고"),
    "safety_source": ("Safety source", "안전 출처"),
    "compute_soc": ("Compute SoC", "컴퓨팅 SoC"),
    "compute_tops": ("Compute AI performance (TOPS)", "컴퓨팅 AI 성능(TOPS)"),
    "compute_tops_precision": ("Compute TOPS precision", "컴퓨팅 TOPS 정밀도"),
    "compute_memory_gb": ("Compute memory (GB)", "컴퓨팅 메모리(GB)"),
    "compute_source": ("Compute source", "컴퓨팅 출처"),
    "sdk": ("SDK facts", "SDK 정보"),
    "dev_assets": ("Developer assets", "개발용 자산"),
    "open_source_repos": ("Open-source repositories", "오픈소스 저장소"),
    "kr_distributors": ("Korean sales channels", "국내 구매·유통"),
    "kr_note": ("Korean market note", "국내 시장 메모"),
    "name_ko": ("Korean product name", "한국어 제품명"),
    "manufacturer_ko": ("Korean maker name", "제조사 한국어명"),
    "price_observations": ("Price observations", "가격 관측"),
    "wikidata_qid": ("Wikidata item", "위키데이터 항목"),
    "notes": ("Notes", "메모"),
    "note": ("Note", "비고"),
    "availability": ("Availability and where to buy", "판매 국가와 구매처"),
    "interop": ("Fleet interoperability", "플릿 상호운용"),
    "variants": ("Variants", "파생 모델"),
    "original_category": ("Original category", "원래 카테고리"),
    "misc_reason": ("Why Misc", "기타 분류 사유"),
    "image_url": ("Image", "이미지"),
    "image_source": ("Image source", "이미지 출처"),
    "seen_on": ("Also listed on", "경쟁 카탈로그 게재"),
    "videos": ("Videos", "영상"),
}

# Meaning text (EN/KO) for record fields that assets/data-i18n.js DATA_FIELDS does not describe, or
# where the record's JSON shape differs from the CSV column DATA_FIELDS describes.
DESC_OVERRIDE = {
    "id": ("Stable record id: lowercase maker-model slug. Never reused.",
           "고유 레코드 ID. 제조사-모델 슬러그이며 다시 쓰지 않습니다."),
    "first_delivery_date": ("The day the maker states first customer deliveries (YYYY-MM-DD, issue #259); "
                            "absent when the maker states no date. Its source URL is first_delivery_date_source.",
                            "제조사가 밝힌 첫 고객 인도일(YYYY-MM-DD). 제조사가 날짜를 밝히지 않으면 비어 있으며 출처는 first_delivery_date_source입니다."),
    "first_delivery_date_source": ("Maker page or press release that states first_delivery_date; also listed in the record's sources.",
                                   "first_delivery_date를 밝힌 제조사 페이지·보도자료. 항상 레코드의 sources에도 들어 있습니다."),
    "announced_date_source": ("Maker page or press release that states announced_date; also listed in the record's sources.",
                              "announced_date를 밝힌 제조사 페이지·보도자료. 항상 레코드의 sources에도 들어 있습니다."),
    "preorder_open_date_source": ("Maker page or press release that states preorder_open_date; also listed in the record's sources.",
                                  "preorder_open_date를 밝힌 제조사 페이지·보도자료. 항상 레코드의 sources에도 들어 있습니다."),
    "ship_window_source": ("Maker page or press release that states ship_window; also listed in the record's sources.",
                           "ship_window를 밝힌 제조사 페이지·보도자료. 항상 레코드의 sources에도 들어 있습니다."),
    "certifications": ("Marks or certificates the maker states, in the maker's wording: CE, UL 3100, KC and so on.",
                       "제조사가 밝힌 인증·마크(제조사 표기 그대로: CE, UL 3100, KC 등)."),
    "safety_standards": ("Standards the maker states the robot is designed or certified to, in the maker's wording.",
                         "제조사가 밝힌 설계·인증 안전 기준(제조사 표기 그대로)."),
    "safety_pl": ("Stated performance level or safety integrity, e.g. PL d or SIL 2.",
                  "제조사가 밝힌 성능 등급·안전 무결성(예: PL d, SIL 2)."),
    "safety_note": ("Qualifier on the safety values: exclusions, scope, an explicit absence of certification, or a conflict between maker documents.",
                    "안전 값에 대한 조건·범위, 인증 없음의 명시, 또는 제조사 문서 간 불일치 메모."),
    "safety_source": ("Maker URL that states the safety values; also listed in the record's sources.",
                      "안전 값을 밝힌 제조사 URL. 항상 레코드의 sources에도 들어 있습니다."),
    "compute_soc": ("Chip or SoC as the maker states it, e.g. NVIDIA Jetson AGX Orin 32GB.",
                    "제조사가 밝힌 칩·SoC(예: NVIDIA Jetson AGX Orin 32GB)."),
    "compute_tops": ("AI performance in TOPS as the maker states it (number); null when not stated.",
                     "제조사가 밝힌 AI 성능(TOPS, 숫자). 밝히지 않으면 null."),
    "compute_tops_precision": ("Precision the maker states with the TOPS figure (e.g. INT8, FP4); absent when none.",
                               "제조사가 TOPS 수치와 함께 밝힌 정밀도(예: INT8, FP4). 없으면 비어 있습니다."),
    "compute_memory_gb": ("Memory of the onboard computer the maker states, in GB.",
                          "제조사가 밝힌 온보드 컴퓨터 메모리(GB)."),
    "compute_source": ("Maker page or datasheet that states the compute values; also listed in the record's sources.",
                       "컴퓨팅 값을 밝힌 제조사 페이지·데이터시트. 항상 레코드의 sources에도 들어 있습니다."),
    "sdk": ("Structured SDK facts: languages, open_source, license and url of the maker's official SDK.",
            "구조화된 SDK 정보: 제조사 공식 SDK의 languages, open_source, license, url."),
    "open_source_repos": ("Repositories the maker publishes: name, url and license of each.",
                          "제조사가 공개한 저장소: 각 항목의 name, url, license."),
    "kr_distributors": ("Korean sales channels: name, kind (direct, distributor or reseller) and url of each.",
                        "국내 구매·유통 채널: 각 항목의 name, kind(direct·distributor·reseller), url."),
    "kr_note": ("One short Korean-market note (sales model, availability, Korean naming).",
                "국내 시장에 대한 짧은 메모(판매 방식, 구매 가능 여부, 한국어 명칭)."),
    "name_ko": ("Official Korean product name from the maker's Korean page; null when the maker has none.",
                "제조사 한국어 페이지의 공식 한국어 제품명. 없으면 null."),
    "manufacturer_ko": ("Korean name of the maker, as the maker writes it.",
                        "제조사가 표기하는 한국어 제조사명."),
    "price_observations": ("Dated maker price observations: date, amount, currency, kind, source and an optional note. "
                           "maker or maker's own store only; price_usd is null on such a record.",
                           "날짜가 있는 제조사 가격 관측: date, amount, currency, kind, source와 선택 note. 제조사 또는 제조사 자체 상점만. 이 값이 있으면 price_usd는 null입니다."),
    "wikidata_qid": ("Wikidata item QID (^Q[0-9]+$) that verifiably matches this robot; an identifier only — no spec value comes from Wikidata.",
                     "이 로봇과 검증 가능하게 일치하는 위키데이터 QID(^Q[0-9]+$). 식별자만 담으며 사양 값은 위키데이터에서 가져오지 않습니다."),
    "notes": ("Additional catalog notes on the record (issue log, conflict between maker documents).",
              "레코드에 덧붙인 추가 메모(이슈 기록, 제조사 문서 간 불일치 등)."),
    "note": ("Verification note or conversion note written with the values (e.g. a value derived as V x Ah).",
             "값과 함께 적은 확인·환산 메모(예: V x Ah로 계산한 값)."),
    "availability": ("Where a buyer can get the robot: sold_in, ordering, distributors, support_regions and the maker source. "
                     "No ranking or recommendation.",
                     "구매자가 로봇을 구할 수 있는 곳: sold_in, ordering, distributors, support_regions와 제조사 출처. 순위·추천은 없습니다."),
    "interop": ("Fleet interoperability the maker states: fleet_protocols, integration_interfaces, note and the maker source. "
                "Only for AMR, AGV, delivery and mobile-platform records.",
                "제조사가 밝힌 플릿 상호운용: fleet_protocols, integration_interfaces, note, 제조사 출처. AMR·AGV·배송·모바일 플랫폼 레코드에만 기록합니다."),
    "downloads": ("Maker-official documents the record links: type, lang, label and url of each.",
                  "레코드가 연결한 제조사 공식 문서: 각 항목의 type, lang, label, url."),
    "dev_assets": ("Maker-official simulation models and developer assets the record links: type (urdf, mjcf, usd, ros2, sdk or docs), url and the maker source_url behind it; both URLs are also in the record's sources.",
                   "레코드가 연결한 제조사 공식 시뮬레이션 모델·개발용 자산: 각 항목의 type(urdf, mjcf, usd, ros2, sdk, docs), url, 그리고 이를 밝힌 제조사 source_url. 두 URL 모두 레코드의 sources에 들어 있습니다."),
    "sim_models": ("Official simulation model formats the record carries (urdf, mjcf, usd, isaac, mujoco, gazebo): url and license of each.",
                   "레코드가 담은 공식 시뮬레이션 모델 형식(urdf, mjcf, usd, isaac, mujoco, gazebo): 각 항목의 url과 license."),
    "api_access": ("How a developer obtains the SDK or API: open, gated or none; null when the maker states nothing.",
                   "개발자가 SDK·API를 얻는 방식: open(공개), gated(등록·승인·라이선스 뒤), none(제조사가 없다고 밝힘). 밝히지 않으면 null."),
    "api_source": ("The maker URL that shows how the SDK is obtained; also listed in the record's sources.",
                   "SDK를 얻는 방식을 보여 주는 제조사 URL. 항상 레코드의 sources에도 들어 있습니다."),
    "ros2_support": ("true when the maker publishes official ROS 2 packages or a ROS 2 driver; null when not stated.",
                     "제조사가 공식 ROS 2 패키지나 드라이버를 공개하면 true. 밝히지 않으면 null."),
    "ros2_url": ("The maker's ROS 2 packages or documentation; also listed in the record's sources.",
                 "제조사 ROS 2 패키지·문서 URL. 항상 레코드의 sources에도 들어 있습니다."),
    "ros_distros": ("ROS distributions the maker names, lowercase (humble, jazzy, ...).",
                    "제조사가 밝힌 ROS 배포판 이름(소문자, 예: humble, jazzy)."),
    "ros_source": ("The maker URL that states the ROS support and its distributions; also listed in the record's sources.",
                   "ROS 지원과 배포판을 밝힌 제조사 URL. 항상 레코드의 sources에도 들어 있습니다."),
    "product_family": ("Maker's own product family name (issue #235); absent when the maker's page gives none.",
                       "제조사가 붙인 제품군 이름. 제조사 페이지에 없으면 비어 있습니다."),
    "predecessor_ids": ("Catalog ids the maker states as the previous model(s), sorted; reciprocal with that record's successor_ids.",
                        "제조사가 이전 모델이라고 밝힌 카탈로그 id(정렬). 그 레코드의 successor_ids와 서로 맞물립니다."),
    "successor_ids": ("Catalog ids the maker states as the next model(s), sorted; reciprocal with that record's predecessor_ids.",
                      "제조사가 다음 모델이라고 밝힌 카탈로그 id(정렬). 그 레코드의 predecessor_ids와 서로 맞물립니다."),
    "lineage_source": ("Maker page behind the lineage values; also listed in the record's sources.",
                       "제품 계보 값을 밝힌 제조사 페이지. 항상 레코드의 sources에도 들어 있습니다."),
    "announced_date": ("The day the maker announced or unveiled the robot (YYYY-MM-DD, issue #259); absent when the maker states no date. Its source URL is announced_date_source.",
                       "제조사가 로봇을 발표·공개한 날(YYYY-MM-DD). 제조사가 날짜를 밝히지 않으면 비어 있으며 출처는 announced_date_source입니다."),
    "preorder_open_date": ("The day the maker opened orders or reservations (YYYY-MM-DD, issue #259); absent when the maker states no date. Its source URL is preorder_open_date_source.",
                           "제조사가 주문·예약을 연 날(YYYY-MM-DD). 제조사가 날짜를 밝히지 않으면 비어 있으며 출처는 preorder_open_date_source입니다."),
    "ship_window": ("The maker's own words for the shipping period when only a window is stated (e.g. Q1 2027, issue #259); absent otherwise. Its source URL is ship_window_source.",
                    "제조사가 출하 시기를 기간으로만 밝힌 경우 그 표현(예: Q1 2027). 그 외에는 비어 있으며 출처는 ship_window_source입니다."),
    "variants": ("Alternate names and merged duplicates of the same robot: id, name, note, note_ko and url of each. "
                 "Not separate models.",
                 "같은 로봇의 다른 이름과 합친 중복 레코드: 각 항목의 id, name, note, note_ko, url. 별도 모델이 아닙니다."),
    "original_category": ("Category the record had before it was moved to Misc.",
                          "기타(Misc)로 옮기기 전의 카테고리."),
    "misc_reason": ("Why the record sits in Misc: a target a competitor lists that is not a standalone mobile robot.",
                    "기타(Misc)로 분류한 사유: 경쟁사가 게재한 대상 중 독립형 이동 로봇이 아닌 것."),
    "image_url": ("URL of a photo of the robot from the maker's own site or press page.",
                  "제조사 자체 사이트·보도 페이지의 로봇 사진 URL."),
    "image_source": ("Maker page that carries the image.", "사진을 게재한 제조사 페이지."),
    "seen_on": ("Competitor catalogs or aggregators that list this robot (discovery only; never a source of specs).",
                "이 로봇을 게재한 경쟁 카탈로그·애그리게이터(발굴용이며 사양 출처가 아닙니다)."),
    "videos": ("Maker or press videos of the robot: url, title and channel of each.",
               "제조사·언론의 로봇 영상: 각 항목의 url, title, channel."),
    "sensors": ("Short sensor names, e.g. 3D LiDAR, Depth camera.", "센서를 짧게 적은 목록(예: 3D LiDAR, Depth camera)."),
    "sources": ("URLs actually opened to support the record's values.", "레코드 값을 확인하려 실제로 연 URL."),
    "official_url": ("The maker's own page for this model.", "이 모델에 대한 제조사 자체 페이지."),
    "summary": ("One plain sentence on what the robot is for.", "이 로봇이 무엇에 쓰이는지 한 문장."),
    "data_source": ("Set when the whole record comes from a third-party open dataset, with that dataset's attribution.",
                    "레코드 전체가 제3자 오픈 데이터에서 온 경우 그 출처 표기."),
}


# ---------------------------------------------------------------- registry readers
def _js_str(raw):
    return json.loads('"%s"' % raw)


def load_data_fields(root):
    """assets/data-i18n.js DATA_FIELDS: one entry per CSV column (k, t, u, g, en, ko)."""
    src = open(os.path.join(root, "assets", "data-i18n.js"), encoding="utf-8").read()
    rx = re.compile(r'\{k:"([a-z0-9_]+)",t:"(\w+)",u:"((?:[^"\\]|\\.)*)",g:"(\w+)",'
                    r'en:"((?:[^"\\]|\\.)*)",ko:"((?:[^"\\]|\\.)*)"\}')
    out = {}
    for m in rx.finditer(src):
        out[m.group(1)] = {"t": m.group(2), "u": _js_str(m.group(3)), "g": m.group(4),
                           "en": _js_str(m.group(5)), "ko": _js_str(m.group(6))}
    return out


def load_field_label(root):
    """assets/i18n.js FIELD_LABEL: record field -> i18n key of its label."""
    src = open(os.path.join(root, "assets", "i18n.js"), encoding="utf-8").read()
    m = re.search(r"const FIELD_LABEL=\{(.*?)\};", src, re.S)
    return dict(re.findall(r'([a-z0-9_]+):"([a-z0-9_]+)"', m.group(1))) if m else {}


def load_validate_vocab(root):
    """Module-level literal vocabularies of scripts/validate.py, read with ast (not executed)."""
    tree = ast.parse(open(os.path.join(root, "scripts", "validate.py"), encoding="utf-8").read())
    out = {}
    for node in tree.body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
            if node.targets[0].id in VALIDATE_CONSTANTS:
                out[node.targets[0].id] = ast.literal_eval(node.value)
    missing = [n for n in VALIDATE_CONSTANTS if n not in out]
    if missing:
        raise ValueError("scripts/validate.py: vocabularies not found: %s" % ", ".join(missing))
    return out


def _vals(v):
    """A validate.py vocabulary as a deterministic list: list order kept, a set sorted."""
    return list(v) if isinstance(v, (list, tuple)) else sorted(v)


def _enum(v):
    """An enum list from a validate.py vocabulary: list order kept, a set sorted, plus null."""
    return _vals(v) + [None]


# ---------------------------------------------------------------- record fields
def _t(*types):
    order = ["string", "number", "integer", "boolean", "array", "object", "null"]
    return sorted(set(types), key=order.index)


def record_fields(v):
    """The record's field registry: (key, JSON Schema keywords, unit, group, categories).

    Types and vocabularies follow scripts/validate.py and data/SCHEMA.md. Every optional field
    accepts null (empty stays allowed); only id, name, manufacturer and category are required.
    """
    uri = {"type": _t("string"), "pattern": "^https?://"}
    uri_n = {"type": _t("string", "null"), "pattern": "^https?://"}
    date_n = {"type": _t("string", "null"), "pattern": "^\\d{4}-\\d{2}-\\d{2}$"}
    str_n = {"type": _t("string", "null")}
    num_n = {"type": _t("number", "null")}
    int_n = {"type": _t("integer", "null")}
    bool_n = {"type": _t("boolean", "null")}
    str_list = {"type": _t("array", "null"), "items": {"type": "string"}}
    uri_list = {"type": _t("array", "null"), "items": {"type": "string", "pattern": "^https?://"}}

    fields = []

    def add(key, kw, unit="", group="", categories=None):
        fields.append((key, kw, unit, group, categories))

    # Identity
    add("id", {"type": "string", "pattern": "^[a-z0-9][a-z0-9-]*$"}, group="identity")
    add("name", {"type": "string", "minLength": 1}, group="identity")
    add("manufacturer", {"type": "string", "minLength": 1}, group="identity")
    add("country", str_n, group="identity")
    add("category", {"type": "string", "enum": list(build_api.CATS)}, group="identity")
    add("locomotion", {"type": _t("string", "null"),
                       "enum": ["Wheeled", "Tracked", "Legged", "Wheel-legged", None]}, group="identity")
    add("release_year", int_n, unit="year", group="identity")
    add("status", str_n, group="identity")
    # Size and mass
    add("length_mm", num_n, unit="mm", group="size")
    add("width_mm", num_n, unit="mm", group="size")
    add("height_mm", num_n, unit="mm", group="size")
    add("weight_kg", num_n, unit="kg", group="size")
    add("payload_kg", num_n, unit="kg", group="size")
    # Motion and power
    add("max_speed_mps", num_n, unit="m/s", group="motion")
    add("min_speed_mps", num_n, unit="m/s", group="motion")
    add("wheel_diameter_mm", num_n, unit="mm", group="motion")
    add("wheel_count", int_n, unit="count", group="motion")
    add("dof", int_n, unit="count", group="motion")
    add("runtime_h", num_n, unit="h", group="motion")
    add("battery_wh", num_n, unit="Wh", group="motion")
    add("ip_rating", str_n, group="motion")
    # Battery and charging
    add("battery_capacity_wh", num_n, unit="Wh", group="battery")
    add("battery_chemistry", str_n, group="battery")
    add("battery_swappable", bool_n, group="battery")
    add("charge_time_full_min", num_n, unit="min", group="battery")
    add("auto_dock", bool_n, group="battery")
    add("dock_type", {"type": _t("string", "null"), "enum": _enum(v["DOCK_TYPES"])}, group="battery")
    add("opportunity_charging", bool_n, group="battery")
    add("battery_certs", {"type": _t("array", "null"), "items": {"type": "string", "enum": _vals(v["BATTERY_CERTS"])}},
        group="battery")
    # Terrain and mobility
    add("max_slope_deg", num_n, unit="°", group="motion")
    add("max_step_height_mm", num_n, unit="mm", group="motion")
    add("stairs", {"type": _t("string", "null"), "enum": _enum(v["TERRAIN_STAIRS"])}, group="motion")
    add("stairs_max_riser_mm", num_n, unit="mm", group="motion")
    add("min_turning_radius_mm", num_n, unit="mm", group="motion")
    add("ground_clearance_mm", num_n, unit="mm", group="motion")
    add("min_door_width_mm", num_n, unit="mm", group="motion")
    add("terrain_source", uri_n, group="provenance")
    # Safety and certification
    add("safety_standards", str_list, group="provenance")
    add("certifications", str_list, group="provenance")
    add("safety_pl", str_n, group="provenance")
    add("safety_note", str_n, group="provenance")
    add("safety_source", uri_n, group="provenance")
    # Availability and where to buy
    add("availability", {
        "type": _t("object", "null"), "additionalProperties": False,
        "properties": {
            "sold_in": {"type": _t("array", "null"), "items": {"type": "string", "pattern": "^[A-Z]{2}$"},
                        "minItems": 1, "uniqueItems": True,
                        "description": "ISO 3166-1 alpha-2 country codes, sorted."},
            "ordering": {"type": _t("string", "null"), "enum": _enum(v["ORDER_MODES"])},
            "distributors": {"type": _t("array", "null"), "minItems": 1,
                             "items": {"type": "object", "additionalProperties": False,
                                       "required": ["name", "country", "url", "source"],
                                       "properties": {"name": {"type": "string", "minLength": 1},
                                                      "country": {"type": "string", "pattern": "^[A-Z]{2}$"},
                                                      "url": {"type": "string", "pattern": "^https?://"},
                                                      "source": {"type": "string", "pattern": "^https?://"}}}},
            "support_regions": {"type": _t("array", "null"), "items": {"type": "string", "pattern": "^[A-Z]{2}$"},
                                "minItems": 1, "uniqueItems": True},
            "source": {"type": _t("string", "null"), "pattern": "^https?://"},
            "sources": {"type": _t("array", "null"), "minItems": 1,
                        "items": {"type": "string", "pattern": "^https?://"}},
        }}, group="avail")
    # Fleet interoperability
    add("interop", {
        "type": _t("object", "null"), "additionalProperties": False,
        "properties": {
            "fleet_protocols": {"type": _t("array", "null"), "minItems": 1, "uniqueItems": True,
                                "items": {"type": "string", "enum": _vals(v["FLEET_PROTOCOLS"])}},
            "integration_interfaces": {"type": _t("array", "null"), "minItems": 1, "uniqueItems": True,
                                       "items": {"type": "string", "enum": _vals(v["INTERFACES"])}},
            "source": {"type": _t("string", "null"), "pattern": "^https?://"},
            "sources": {"type": _t("array", "null"), "minItems": 1,
                        "items": {"type": "string", "pattern": "^https?://"}},
            "note": str_n,
        }}, group="interop", categories=[c for c in build_api.CATS if c in v["INTEROP_CATS"]])
    # Software and compute
    add("api_support", bool_n, group="software")
    add("sdk_available", bool_n, group="software")
    add("sdk_name", str_n, group="software")
    add("sdk", {
        "type": _t("object", "null"), "additionalProperties": False, "required": ["url"],
        "properties": {
            "languages": {"type": _t("array", "null"), "items": {"type": "string", "enum": _vals(v["SDK_LANGS"])}},
            "open_source": bool_n,
            "license": str_n,
            "url": {"type": "string", "pattern": "^https?://"},
        }}, group="software")
    add("onboard_compute", {"type": _t("boolean", "string", "null")}, group="software")
    add("compute_detail", str_n, group="software")
    add("compute_soc", str_n, group="software")
    add("compute_tops", num_n, unit="TOPS", group="software")
    add("compute_tops_precision", {"type": _t("string", "null"), "enum": _enum(v["PRECISIONS"])}, group="software")
    add("compute_memory_gb", int_n, unit="GB", group="software")
    add("compute_source", uri_n, group="software")
    add("ros_support", {"type": _t("boolean", "string", "null")}, group="software")
    add("ros2_support", bool_n, group="software")
    add("ros2_url", uri_n, group="software")
    add("ros_distros", {"type": _t("array", "null"), "items": {"type": "string", "enum": _vals(v["ROS_DISTROS"])}},
        group="software")
    add("ros_source", uri_n, group="software")
    add("api_access", {"type": _t("string", "null"), "enum": _enum(v["API_ACCESS"])}, group="software")
    add("api_source", uri_n, group="software")
    add("sim_models", {
        "type": _t("object", "null"), "propertyNames": {"enum": sorted(v["SIM_KEYS"])},
        "additionalProperties": {"type": "object", "additionalProperties": False, "required": ["url"],
                                "properties": {"url": {"type": "string", "pattern": "^https?://"},
                                               "license": str_n}}}, group="software")
    add("open_source_repos", {
        "type": _t("array", "null"),
        "items": {"type": "object", "additionalProperties": False, "required": ["name", "url"],
                  "properties": {"name": {"type": "string", "minLength": 1},
                                 "url": {"type": "string", "pattern": "^https?://"},
                                 "license": str_n}}}, group="software")
    add("downloads", {
        "type": _t("array", "null"), "minItems": 1,
        "items": {"type": "object", "additionalProperties": False, "required": ["type", "url", "label"],
                  "properties": {"type": {"type": "string", "enum": _vals(v["DOWNLOAD_TYPES"])},
                                 "url": {"type": "string", "pattern": "^https?://"},
                                 "label": {"type": "string", "minLength": 1, "maxLength": 160},
                                 "lang": {"type": _t("string", "null"), "pattern": "^[a-z]{2,3}$"}}}},
        group="software")
    add("dev_assets", {
        "type": _t("array", "null"), "minItems": 1,
        "items": {"type": "object", "additionalProperties": False,
                  "required": ["type", "url", "source_url"],
                  "properties": {"type": {"type": "string", "enum": _vals(v["DEV_ASSET_TYPES"])},
                                 "url": {"type": "string", "pattern": "^https?://"},
                                 "source_url": {"type": "string", "pattern": "^https?://"}}}},
        group="software")
    add("sensors", str_list, group="software")
    # Price
    add("price_usd", num_n, unit="USD", group="price")
    add("price_note", str_n, group="price")
    add("price_observations", {
        "type": _t("array", "null"), "minItems": 1,
        "items": {"type": "object", "additionalProperties": False,
                  "required": ["date", "amount", "currency", "kind", "source"],
                  "properties": {"date": {"type": "string", "pattern": "^\\d{4}-\\d{2}-\\d{2}$"},
                                 "amount": {"type": "number", "exclusiveMinimum": 0},
                                 "currency": {"type": "string", "pattern": "^[A-Z]{3}$"},
                                 "kind": {"type": "string", "enum": _vals(v["KINDS"])},
                                 "source": {"type": "string", "pattern": "^https?://"},
                                 "note": str_n}}}, group="price")
    # Links and provenance
    add("official_url", uri_n, group="provenance")
    add("sources", uri_list, group="provenance")
    add("summary", str_n, group="provenance")
    add("verification", {"type": _t("string", "null"), "enum": _enum(["official", "unconfirmed"])},
        group="provenance")
    add("last_verified", date_n, group="provenance")
    add("data_source", str_n, group="provenance")
    add("note", str_n, group="provenance")
    add("notes", str_n, group="provenance")
    add("image_url", uri_n, group="provenance")
    add("image_source", uri_n, group="provenance")
    add("videos", {
        "type": _t("array", "null"),
        "items": {"type": "object", "additionalProperties": True,
                  "properties": {"url": {"type": "string", "pattern": "^https?://"},
                                 "title": str_n, "channel": str_n}}}, group="provenance")
    add("seen_on", uri_list, group="provenance")
    add("kr_distributors", {
        "type": _t("array", "null"), "maxItems": 6,
        "items": {"type": "object", "additionalProperties": False, "required": ["name", "kind", "url"],
                  "properties": {"name": {"type": "string", "minLength": 1},
                                 "kind": {"type": "string", "enum": _vals(v["KR_KINDS"])},
                                 "url": {"type": "string", "pattern": "^https?://"}}}}, group="provenance")
    add("kr_note", str_n, group="provenance")
    add("name_ko", str_n, group="provenance")
    add("manufacturer_ko", str_n, group="provenance")
    # Lineage, launch and Misc
    add("product_family", str_n, group="provenance")
    add("predecessor_ids", str_list, group="provenance")
    add("successor_ids", str_list, group="provenance")
    add("lineage_source", uri_n, group="provenance")
    add("wikidata_qid", {"type": _t("string", "null"), "pattern": "^Q[0-9]+$"}, group="provenance")
    add("announced_date", date_n, group="provenance")
    add("announced_date_source", uri_n, group="provenance")
    add("preorder_open_date", date_n, group="provenance")
    add("preorder_open_date_source", uri_n, group="provenance")
    add("first_delivery_date", date_n, group="provenance")
    add("first_delivery_date_source", uri_n, group="provenance")
    add("ship_window", str_n, group="provenance")
    add("ship_window_source", uri_n, group="provenance")
    add("variants", {
        "type": _t("array", "null"), "minItems": 1,
        "items": {"type": "object", "additionalProperties": True, "required": ["id"],
                  "properties": {"id": {"type": "string"}, "name": str_n, "note": str_n,
                                 "note_ko": str_n, "url": uri_n}}}, group="provenance")
    add("original_category", {"type": _t("string", "null"), "enum": list(build_api.CATS) + [None]},
        group="provenance")
    add("misc_reason", str_n, group="provenance")
    return fields


def build_record_properties(v, strings, data_fields, field_label):
    props = {}
    all_cats = list(build_api.CATS)
    for key, kw, unit, group, categories in record_fields(v):
        ik = field_label.get(key)
        label_en = label_ko = None
        if ik and strings["en"].get(ik) and strings["ko"].get(ik):
            label_en, label_ko = strings["en"][ik], strings["ko"][ik]
        if key in LABEL_OVERRIDE:
            label_en, label_ko = LABEL_OVERRIDE[key]
        df = data_fields.get(key) or {}
        if key in DESC_OVERRIDE:
            desc_en, desc_ko = DESC_OVERRIDE[key]
        else:
            desc_en, desc_ko = df.get("en") or "", df.get("ko") or ""
        if not (label_en and label_ko and desc_en and desc_ko):
            raise ValueError("record field %r has no EN/KO label or description" % key)
        entry = dict(kw)
        entry["unit"] = unit or df.get("u") or ""
        entry["label_en"] = label_en
        entry["label_ko"] = label_ko
        entry["description_en"] = desc_en
        entry["description_ko"] = desc_ko
        entry["group"] = group or df.get("g") or ""
        entry["categories"] = list(categories) if categories else all_cats
        entry["empty_allowed"] = key not in REQUIRED_FIELDS
        props[key] = entry
    return props


REQUIRED_FIELDS = ["id", "name", "manufacturer", "category"]


# ---------------------------------------------------------------- full-spec fields
def build_spec_fields(root, spec_keys, glossary, robots):
    """One entry per full-spec key (data/spec_keys.json = data/api/fields, 944 keys)."""
    cat_by_id = {r["id"]: r.get("category") for r in robots}
    path = os.path.join(root, "data", "spec_key_aliases.json")
    alias = json.load(open(path, encoding="utf-8")) if os.path.exists(path) else {}
    types, cats = {}, {}
    for sp in sorted(glob.glob(os.path.join(root, "data", "specs", "*.json"))):
        doc = json.load(open(sp, encoding="utf-8"))
        rid = doc.get("id")
        if rid not in cat_by_id:
            continue
        for row in doc.get("specs") or []:
            key = alias.get(row.get("key"), row.get("key"))
            val = row.get("value")
            if val is None:
                t = "null"
            elif isinstance(val, bool):
                t = "boolean"
            elif isinstance(val, (int, float)):
                t = "number"
            else:
                t = "string"
            types.setdefault(key, set()).add(t)
            cats.setdefault(key, set()).add(cat_by_id[rid])
    order = {c: i for i, c in enumerate(build_api.CATS)}
    out = {}
    for km in spec_keys.get("keys") or []:
        key = km["key"]
        ts = types.get(key) or {"string", "number", "boolean"}
        gko = (((glossary.get("keys") or {}).get(key) or {}).get("ko") or {}).get("definition") or ""
        if not gko:
            raise ValueError("data/glossary.json: no Korean glossary text for spec key %r" % key)
        out[key] = {
            "group": km.get("group", ""),
            "type": _t(*ts, "null"),
            "unit": km.get("unit", ""),
            "categories": sorted(cats.get(key, set()), key=lambda c: order.get(c, len(order))),
            "label_en": km.get("label") or key,
            "label_ko": gko,
            "empty_allowed": True,
        }
    return out


# ---------------------------------------------------------------- schema document
SCHEMA_DESCRIPTION = (
    "JSON Schema (draft 2020-12) for one record of the Robot Catalog (data/robots.json). Generated by "
    "scripts/build_schema.py from the catalog's field registry: record fields (validation keywords from "
    "scripts/validate.py, labels from assets/i18n.js, meaning text from assets/data-i18n.js) and the "
    "full-spec keys of data/spec_keys.json / data/api/fields/. Nothing is derived, scored or ranked. "
    "Empty stays allowed on every field: every optional record field accepts null and a full-spec key "
    "accepts null or text; a record whose verification is 'unconfirmed' or null is valid like any other. "
    "label_ko for a full-spec key is the Korean glossary text the catalog publishes for that key "
    "(glossary.ko.html#k-<key>); the catalog shows full-spec keys with their English label. "
    "categories lists the categories a field applies to (record fields: allowed categories, e.g. interop "
    "only for AMR/AGV/delivery/mobile platform; full-spec keys: the categories whose records carry the key).")


def build(root=ROOT):
    """Return the schema document as a dict."""
    robots_doc = json.load(open(os.path.join(root, "data", "robots.json"), encoding="utf-8"))
    meta = robots_doc.get("meta") or {}
    robots = robots_doc.get("robots") or []
    spec_keys = json.load(open(os.path.join(root, "data", "spec_keys.json"), encoding="utf-8"))
    glossary = json.load(open(os.path.join(root, "data", "glossary.json"), encoding="utf-8"))
    strings, _value_ko = uc.load_strings()
    data_fields = load_data_fields(root)
    field_label = load_field_label(root)
    vocab = load_validate_vocab(root)
    props = build_record_properties(vocab, strings, data_fields, field_label)
    spec_fields = build_spec_fields(root, spec_keys, glossary, robots)

    spec_row = {
        "type": "object", "additionalProperties": False,
        "required": ["group", "key", "value", "unit", "source"],
        "properties": {
            "group": {"type": "string", "description": "One of the full-spec groups (data/SPECS.md GROUPS)."},
            "key": {"type": "string", "description": "Spec key; one of x-spec-fields."},
            "label": {"type": "string", "description": "English label as stored on the row."},
            "value": {"type": ["string", "number", "boolean", "null"],
                      "description": "The value exactly as stored: number, string, boolean, or empty."},
            "unit": {"type": ["string", "null"], "description": "The unit stored on the row; empty string or null when the maker states none."},
            "note": {"type": ["string", "null"], "description": "Condition or qualifier the maker states."},
            "source": {"type": ["string", "null"], "pattern": "^https?://",
                       "description": "The maker source URL the value came from."},
            "ref": {"type": ["string", "null"], "description": "Section or page in the document (optional)."},
        },
    }
    spec_sheet = {
        "type": "object", "additionalProperties": False, "required": ["id", "specs"],
        "properties": {
            "id": {"type": "string", "description": "Robot id, as in data/robots.json."},
            "checked": {"type": ["string", "null"], "pattern": "^\\d{4}-\\d{2}-\\d{2}$"},
            "documents": {"type": "array", "items": {"type": "object", "additionalProperties": True,
                                                      "required": ["url"],
                                                      "properties": {"title": {"type": "string"},
                                                                     "url": {"type": "string", "pattern": "^https?://"}}}},
            "specs": {"type": "array", "items": spec_row},
        },
    }
    doc = {
        "$schema": DIALECT,
        "$id": SCHEMA_URL,
        "title": "Robot Catalog — robot record",
        "description": SCHEMA_DESCRIPTION,
        "x-catalog-version": meta.get("version", ""),
        "x-catalog-updated": meta.get("updated", ""),
        "x-robot-count": len(robots),
        "x-field-counts": {"record_fields": len(props), "spec_fields": len(spec_fields),
                           "fields_total": len(props) + len(spec_fields)},
        "type": "object",
        "required": list(REQUIRED_FIELDS),
        "additionalProperties": True,
        "properties": props,
        "x-spec-fields": spec_fields,
        "x-spec-sheet": spec_sheet,
    }
    return doc


def dump(doc):
    """Deterministic JSON: the top-level keys and record properties one per line, every field entry
    on one line of its own so a diff names the field that changed."""
    out = ["{"]
    head = [k for k in doc if k not in ("properties", "x-spec-fields", "x-spec-sheet")]
    for k in head:
        out.append(' %s: %s,' % (json.dumps(k), json.dumps(doc[k], ensure_ascii=False, separators=(",", ":"))))
    out.append(' "properties": {')
    items = list(doc["properties"].items())
    for n, (k, val) in enumerate(items):
        out.append('  %s: %s%s' % (json.dumps(k), json.dumps(val, ensure_ascii=False, separators=(",", ":")),
                                   "," if n < len(items) - 1 else ""))
    out.append(" },")
    out.append(' "x-spec-fields": {')
    items = list(doc["x-spec-fields"].items())
    for n, (k, val) in enumerate(items):
        out.append('  %s: %s%s' % (json.dumps(k), json.dumps(val, ensure_ascii=False, separators=(",", ":")),
                                   "," if n < len(items) - 1 else ""))
    out.append(" },")
    out.append(' "x-spec-sheet": %s' % json.dumps(doc["x-spec-sheet"], ensure_ascii=False, separators=(",", ":")))
    out.append("}")
    return "\n".join(out) + "\n"


def write_all(root=ROOT):
    doc = build(root)
    path = os.path.join(root, SCHEMA_REL)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    text = dump(doc)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)
    return {"path": SCHEMA_REL.replace(os.sep, "/"), "bytes": len(text.encode("utf-8")),
            "record_fields": doc["x-field-counts"]["record_fields"],
            "spec_fields": doc["x-field-counts"]["spec_fields"]}


def main():
    st = write_all()
    print("%s: %d record fields, %d full-spec keys, %d bytes"
          % (st["path"], st["record_fields"], st["spec_fields"], st["bytes"]))


if __name__ == "__main__":
    main()
