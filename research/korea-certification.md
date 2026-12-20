# Korean certification and public-procurement fields — research report

**Issue:** [#198](https://github.com/htcrefactor/robot-catalog/issues/198) — *Research: Korean certification and public-procurement fields (KC, robot safety certificate, 나라장터 listing)*
**Checked:** 2026-12-20 (KST), against the live official pages listed below.
**Scope:** official Korean public sources only (government databases and maker pages). No competitor catalog, reseller, marketplace or news figure was used as a value. No scoring, no ranking, no recommendation is proposed anywhere in this report.
**Status:** research only — this PR adds this document; no record in `data/parts/*.json` is changed (robot count 1,015 → 1,015).

---

## 1. Summary

- **Three separate Korean certification systems** exist, and a robot can hold none, some or all of them. They are not one field:
  1. **KC safety certification** (국가기술표준원 제품안전정보센터, `safetykorea.kr`) — under 「전기용품 및 생활용품 안전관리법」. It covers **전기용품·생활용품·어린이제품** by enumerated item (안전인증 / 안전확인 / 공급자적합성확인). A **mobile robot is not a KC safety item itself**; what can be KC-certified are parts such as a charger (전기충전기), a battery (리튬이차단전지) or a power supply (직류전원장치). The whole-product KC safety lookup returned **empty for all 51 Korean-maker records** in the catalog.
  2. **KC radio conformity** (국립전파연구원 적합성평가, `rra.go.kr`) — a **different** KC mark branch for wireless equipment (`R-…` numbers). It has its own lookup and is outside this pilot (it requires a date range and a CAPTCHA).
  3. **Korean robot certificates issued by KIRIA** (한국로봇산업진흥원):
     - **실외이동로봇 운행안전인증** — the statutory outdoor mobile-robot operation safety certificate under 「지능형 로봇 개발 및 보급 촉진법」 제40조의2. This is the one Korea-specific robot certificate with a **public product register** (28 certificate rows / 9 companies as of 2026-12-20). **4 of the 51 Korean-maker records match it** (ROBOTIS GAEMI, Neubility NEUBIE, Woowa Brothers dilly X3, Hyundai MobED Pro), covering 21 of the 28 register rows.
     - **KS 인증 (지능형로봇 분야)** — product certification to KS B 7302/7303/7304/7316/7318/7322; the KIRIA register shows **2 certificates** (Intops X-ble Shoulder, a wearable robot outside the catalog scope). **0 of the 51 records match.**
     - 로봇적합성인증 (ISO 13482 etc.) and 로봇안전성평가 (regulatory sandbox) have **no public product register**; the former's operating rules were still "마련 중" on its page.
- **조달청 나라장터 종합쇼핑몰** (`shop.g2b.go.kr`) has a documented public data API on 공공데이터포털 (조달청_나라장터쇼핑몰 품목정보 서비스, data.go.kr #15129471; needs a free `serviceKey`) and CSV file datasets (e.g. 종합쇼핑몰 품목 등록 내역, #15142663). Its web search is an undocumented JSON POST (`shopUntySrchApi.do`). **None of the 51 records has a model-level product listing.** One maker has a **rental-service** contract item (Neubility — "순찰(경비)로봇 임대서비스, 뉴빌리티", contract R26TA01975511), which is not the robot product.
- **Recommended schema:** three optional keys — `kc_certified`, `kr_robot_cert`, `kr_procurement_listed` — each carrying its own **source URL** and **checked date**; omitted (empty) when no official source states it, never `false`. EN+KO labels are proposed in §6.
- **Follow-up implementation issue:** [#200](https://github.com/htcrefactor/robot-catalog/issues/200) — *Implement Korean certification and procurement fields: kc_certified, kr_robot_cert, kr_procurement_listed (from #198 research)*, opened with the exact steps, schema rules and EN+KO labels.

### What is reliably machine-readable

| Source | Data | Access | Verdict |
|---|---|---|---|
| KIRIA 실외이동로봇 운행안전인증 register | 28 rows, structured table | Public HTML (server-rendered, no login) | **Machine-readable** by HTML table parsing; no API. Good enough for a periodic curated snapshot. |
| KIRIA KS register | 2 rows | Public HTML | **Machine-readable** HTML table; almost empty. |
| 제품안전정보센터 (KC safety) | Cert per model | HTML form POST (session cookie); Open API by e-mailed application; 공공데이터포털 API #15116894 / CSV #15040703 | **Machine-readable only with a key/application**; public HTML search works for single lookups. Whole-robot KC safety is out of legal scope. |
| 국립전파연구원 (KC radio) | Cert per model | HTML search (date range required + CAPTCHA); legacy Open API at emsit.go.kr | **Not practically machine-readable** without manual work. Out of this pilot. |
| 조달청 종합쇼핑몰 | Product / contract rows | Undocumented JSON POST on `shop.g2b.go.kr`; documented API #15129471 (serviceKey), CSV #15142663 | **Machine-readable with a data.go.kr key**; the web JSON is undocumented and should not be a production dependency. |
| Maker Korean pages | Product text, occasional certification mention | HTML | **Not a data source for certification values** (no structure, inconsistent); corroboration only. |

---

## 2. Official sources — exact URLs and what each shows

### 2.1 KC safety certification — 국가기술표준원 제품안전정보센터 (Safety Korea)

Operator: 산업통상부 국가기술표준원 (KATS), 제품안전정보센터 · `https://www.safetykorea.kr`.

| Page / endpoint | URL | What it shows |
|---|---|---|
| 제품안전정보센터 main | `https://www.safetykorea.kr/` | Recalls, notices, quick search links. `robots.txt` allows all (`User-Agent: * / Allow: /`). |
| 인증정보 검색 (조건검색) | `https://www.safetykorea.kr/release/certificationsearch` | POST form (JSESSIONID cookie). Fields: `certNum`, `categoryCode1` (1 전기용품 / 2 생활용품 / 3 어린이제품), `categoryCode2` (1 안전인증 / 2 안전확인), `categoryCode3`, `productName`, `modelName`, `makerName`, `importerName`, `pageNo`. Returns an HTML result table: 번호 · 모델명 · 제품명 · 인증현황 · 인증번호. |
| 품목검색 | `https://www.safetykorea.kr/release/itemSearch` | POST (`categoryCode3`, `pageNo`); ~106,550 result pages across all items; AJAX category list `/release/ajax/itemSearch`. |
| 인증 상세 | `https://www.safetykorea.kr/release/certDetail` | POST `certNum` + `certUid`. Shows 인증기관, 인증구분, 인증번호, 인증상태 (예: 적합 / 기간만료 / 반납), 인증일자, 인증변경일자, 인증변경사유, 품목명, 모델명, 제품분류코드, 파생모델, 제조사, 제조국, 수입업체, 제조공장, 연관 인증번호, 제품사진. |
| Open API (안내) | `https://www.safetykorea.kr/release/openapi`, `…/openapi2` | KC 인증정보·국내/국외 리콜 Open API. **Requires an application**: download the Open API 사용신청서, e-mail it to `safetykorea@korea.kr`; a key is issued by e-mail. Interface design PDF provided. |
| 제품안전 대상품목 | `https://www.safetykorea.kr/policy/targetsSafetyCert` | Explains 안전인증 / 안전확인 / 공급자적합성확인 and that the regime applies to 전기용품·생활용품 (「전기용품 및 생활용품 안전관리법」). |
| 공공데이터포털 OpenAPI #15116894 | `https://www.data.go.kr/data/15116894/openapi.do` | **산업통상부 국가기술표준원_제품 안전인증 및 리콜 정보** (JSON+XML, free, 실시간, 개발 자동승인 / 운영 심의승인, 활용신청 needed). Description: 안전인증·안전확인 제품 정보 + 국내외 리콜 정보. |
| 공공데이터포털 파일데이터 #15040703 | `https://www.data.go.kr/data/15040703/fileData.do` | **산업통상부_국가기술표준원_제품안전_인증제품 정보_20220801** — CSV, 62,546 rows, snapshot 2022-08-01 (updated 2025-09-05). Columns: 인증번호, 인증구분명, 인증상태, 인증일자, 인증변경일자, 인증사유, 제품명, 모델명, 제품분류코드명, 수입제조, 제조사명, 제조사국가명, 수입사명. A one-off file, not live. |

**Legal scope (why almost no robot appears).** 「전기용품 및 생활용품 안전관리법 시행규칙」 제3조 (별표 3 안전인증대상, 별표 4 안전확인대상, 별표 5 공급자적합성확인대상) enumerates products. Examples from the current lists: 전기충전기 (안전인증), 직류전원장치 (안전인증), 리튬이차단전지 (전기저장장치 구성품, 안전인증), 전기청소기 (안전확인). **There is no mobile-robot item** — a robot body is generally not a KC safety item. Its charger / battery / power supply can be, and those certificates carry the component maker's name, not necessarily the robot maker's. Therefore:

- an empty KC safety result means **"no KC safety record exists in this database for the robot model"**, not "the robot is uncertified" or "unsafe";
- a KC certificate of a component (charger, battery cell) must **not** be written to the robot record as `kc_certified: true`.

**KC radio (방송통신기자재 적합성평가) is a separate branch.** `https://www.rra.go.kr/ko/license/A_c_search.do` (국립전파연구원). The page requires 인증/등록 연월일 as a mandatory field (and another field for spans > 5 years), carries a CAPTCHA field (`g-recaptcha`), offers an Excel download of the current page only, and has a legacy Open API described at `https://www.rra.go.kr/ko/notice/go_7_2.do` (`emsit.go.kr/openapi/service/AuthenticationInfoService/getAuthStatus.do`, `getAuthInfo.do`). A robot with Wi-Fi/BLE/LTE radio is typically certified here (number begins with `R-`), not in Safety Korea. This branch was **not** piloted — it needs a CAPTCHA and a date range.

### 2.2 KIRIA — 실외이동로봇 운행안전인증 (outdoor mobile robot operation safety certification)

Operator: 한국로봇산업진흥원 (KIRIA), designated as the certification body on 2023-11-27 by 산업통상자원부 공고 제2023-852호 (「지능형 로봇 개발 및 보급 촉진법 시행규칙」 제7조의2).

| Page | URL | What it shows |
|---|---|---|
| 제도 안내 | `https://www.kiria.org/portal/cert/portalCertEstiSafe.do` | Statutory mandatory certification for outdoor mobile robots to walk on sidewalks and crosswalks (「지능형 로봇 개발 및 보급 촉진법」 제40조의2). Target: outdoor mobile robot + its control device (관제장치) as one combination; max speed ≤ 15 km/h, max mass ≤ 500 kg. 8 test areas (규격 및 운행속도, 겉모양, 동적 특성, 주변 인식, 비상정지, 방수 성능, 횡단보도 통행, 관제장치). 30-day processing; 2-year periodic inspection; 변경인증 required for changes. |
| 인증제품현황 (register) | `https://www.kiria.org/portal/cert/portalCertEstiStats.do` | Server-rendered HTML table, one row per certificate: No · 인증일 [최초/변경] · 인증번호 · 회사명 · 로봇 제품명/모델명 · 관제장치 제품명/모델명 · 주요 사양 (폭, 최대 질량, 최대 속도, 최대 등판각) · 운행 특이 사항 · 제품 이미지. **Snapshot 2026-12-20: 28 rows, 9 companies.** No API, no JSON, no login. |
| 제품 공표 공지 | `https://www.kiria.org/portal/info/portalInfoNotiDetail.do?notiCode=NOTI_000000000001090` (MobED Pro) etc. | Individual public notices with full details (address, robot L×W×H, mass, payload, speed, grade, special operating conditions). Examples found: `…NOTI_000000000001089` (GAEMI50-SD), `…NOTI_000000000001118` (NEUBI SHIELD+), `…NOTI_000000000001119` (GAEMI50-OD), `…NOTI_000000000001123` (dilly X3-R1.4). |
| 인증서 반납 공표 | e.g. `portalInfoNotiDetail.do?notiCode=NOTI_000000000001111` links the preceding notice "인증서 반납 공표 (KIRIA-01-24-005-01, 에이브이라이드코리아(유) - R)" | Certificates can be **returned (반납)**. The register table alone does not carry a status column, so a notice must be checked when status matters. |

**Register snapshot (2026-12-20)** — 28 certificate rows by company:

| Company | Rows | Models (certificate number) |
|---|---|---|
| ㈜로보티즈AI | 9 | GAEMI-1-G40 (`KIRIA-01-24-001-04`, changed 2026-08-11) · GAEMI-1-G40-O (`-008-02`) · GAEMI-1-G40-SD (`-011-02`) · GAEMI-1-G41-SA (`-01-25-001-03`) · GAEMI50-SD (`-01-26-002-01`) · GAEMI50-OD (`-01-26-009-01`) · GAEMI50-SD-FLED (`-01-26-010-01`) · GAEMI50-SD-LCD (`-01-26-011-01`) · GAEMI45-SA (`-01-26-013-01`) |
| ㈜뉴빌리티 | 9 | 뉴비 NEUBIE NB015 (`KIRIA-01-24-002-04`, changed 2026-06-15) · NEUBIE PATROL NB015-P (`-006-04`) · NEUBIE NB015R2 (`-009-03`) · NEUBIE PATROL NB015R2-P (`-010-03`) · 두루아이 DOOROOEYE NB015R2-S (`-012-05`) · NEUBIE PATROL NB015R2-NP (`-01-25-006-02`) · 뉴비 플로우 NEUBI FLOW NB015R3-F (`-01-26-006-02`) · 뉴비 쉴드 NEUBI SHIELD NB015R3-S / NB015R3-SG (`-01-26-007-01`) · 뉴비 쉴드+ NEUBI SHIELD+ NB015R2-SP (`-01-26-008-01`) |
| ㈜도구 로보틱스 | 2 | 패트로버 Patrover PA2S (`KIRIA-01-24-004-02`) · Patrover R PA-R2 (`KIRIA-01-26-012-01`) |
| ㈜우아한 형제들 | 2 | dilly X3 (`KIRIA-01-25-003-01`, 2025-06-17) · dilly X3-R1.4 (`KIRIA-01-26-004-02`, changed 2026-11-16) |
| 모빈㈜ | 2 | M M3.5 (`KIRIA-01-25-004-01`) · P P2 (`KIRIA-01-26-005-01`) |
| 에이치엘 로보틱스㈜ | 1 | 골리 GOALIE GL_N (`KIRIA-01-25-002-01`) |
| 네이버랩스㈜ | 1 | Lungo LABS-OR0100KR (`KIRIA-01-25-005-01`) |
| 에이알247㈜ | 1 | 자율주행 순찰로봇 순로미 (`KIRIA-01-26-001-01`) |
| 현대자동차㈜ | 1 | 자율 이송로봇 MobED Pro (`KIRIA-01-26-003-01`, first issued 2026-06-22) |

Full row-by-row list in Appendix C. Note the certificate holder names differ from catalog manufacturer names in one case: the GAEMI certificates are held by **㈜로보티즈AI** (a ROBOTIS affiliate), whereas the catalog record's manufacturer is `ROBOTIS`. That is recorded as the certificate holder, not silently mapped.

### 2.3 KIRIA — KS 인증 (지능형로봇 분야) and the other KIRIA schemes

| Scheme | URL | What it shows |
|---|---|---|
| KS인증 (안내) | `https://www.kiria.org/portal/cert/portalCertEstiKS.do` | Legal basis: 「산업표준화법」 제13조·제15조, 「지능형 로봇 개발 및 보급 촉진법」 제41조. KS target items: 건식 가정용 청소 로봇 (KS B 7303), 교구용 로봇 (KS B 7302), 교육 보조 로봇 (KS B 7304), 실내 안내 로봇 (KS B 7316), 실내 배송 로봇 (KS B 7318), 착용 로봇 (KS B 7322). Benefits include priority purchase by public bodies (산업표준화법 제25조) and bid-contract preferences. |
| KS인증 인증제품현황 (register) | `https://www.kiria.org/portal/cert/portalCertEstiState.do` | Server-rendered HTML: 인증번호, 제조자명, 공장소재지, 대표자성명, 표준명, 모델. **Snapshot 2026-12-20: 2 certificates** — `KIRIA-2026-0001` and `-0002`, 인탑스주식회사, X-ble Shoulder XS-0-AV / XS-0-BV, KS B 7322 (착용 로봇). Both are wearable robots (excluded catalog scope). |
| e-나라표준인증 (KS ledger) | `https://www.standard.go.kr/KSCI/ksLedger/getKsCrtfcInsttPrdlst.do?menuId=60393&topMenuId=60387` | 국가기술표준원's KS certification lookup; can search by 표준번호/표준명/업체. HTML search. |
| 로봇적합성인증 | `https://kiria.org/rp/kiria/cca/inr/page.dn` | International-standards conformity assessment (ISO 13482 incl. ISO 12100, ISO 13849-1) for Korean robot products. **No public product register**; the page notes the operating rules are "마련 중". |
| 로봇안전성평가 | `https://kiria.org/rp/kiria/cva/inr/page.dn` | Safety evaluation only for regulatory-sandbox applicants (elevator-riding robots). **No public register.** |

Historical note: the old **로봇 품질인증** was abolished by the 2016-01-06 amendment of 「지능형 로봇 개발 및 보급 촉진법」 and merged into the KS certification under 「산업표준화법」 (국가법령정보센터 제정·개정이유). There is no live "로봇 품질인증" register to query.

### 2.4 조달청 — 나라장터 / 종합쇼핑몰

| Page / dataset | URL | What it shows |
|---|---|---|
| 나라장터 종합쇼핑몰 | `https://shop.g2b.go.kr/` | 조달청's public-procurement shopping mall (MAS / 단가계약 / 우수조달물품 etc.). Landing page shows an "HTML5 browser only" notice; the search runs via AJAX. |
| 나라장터 | `https://www.g2b.go.kr` | Bid notices, contracts. |
| 공공혁신조달플랫폼 (혁신장터) | `https://ppi.g2b.go.kr:8914/` | 혁신제품 shop; individual product pages have a stable URL parameter `invGdsIdntNo` (e.g. `…/sm/searchGoodsDetailView.do?invGdsIdntNo=00000363`). Not surveyed in this pilot. |
| 공공데이터포털 OpenAPI #15129471 | `https://www.data.go.kr/data/15129471/openapi.do` | **조달청_나라장터쇼핑몰 품목정보 서비스** — REST, JSON+XML, free, 실시간, 자동승인 (개발/운영), 활용신청 → `serviceKey`. Operations include `getMASCntrctPrdctInfoList`, `getUcntrctPrdctInfoList`, `getThptyUcntrctPrdctInfoList`, `getShoppingMallPrdctInfoList`, `getDlvrReqInfoList`, `getDlvrReqDtlInfoList`. Returns contract, supplier, item identification number, spec, and **certification fields** (`prodctCertYn`, `prodctCertList`). |
| 공공데이터포털 파일데이터 #15142663 | `https://www.data.go.kr/data/15142663/fileData.do` | **조달청_종합쇼핑몰 품목 등록 내역** — CSV, 12,864 rows (updated 2026-07-22), report ID `UI-ADOXFA-183R`; items include MAS 여부, 계약기간, 계약단가, 계약번호, 물품분류명, 물품식별명, **물품인증유형목록**, 세부품명, 업체, 우수제품여부, 인도조건. Download URL shown on the portal: `https://data.g2b.go.kr/link/AISC001_01/?reptNm=UI-ADOXFA-183R`. |
| Web search (observed, undocumented) | `POST https://shop.g2b.go.kr/gm/gms/gmsd/shopUntySrchApi.do` with a JSON `searchVO` body | The mall's own search call returns JSON (`rsltList`, `totalSize`): `itemIdnfNm`, `dtlsPrnm`, `mnftrEtpsNm`, `rprsCtentUntyGrpNm`, `ctrtUprc`, `ctrtUntVal`, `ctrtNo`, `ctrtBgngYmd`/`ctrtEndYmd`, `itemIdnfNo`, `dtlsPrnmNo`, `allItemCert`, `masCtrtYn`, etc. **Not documented and not guaranteed**; used here only to survey. Do not build a production dependency on it. No stable per-product permalink exists. |

**Survey (2026-12-20)** — keyword `로봇` returned `totalSize: 291`; the rows are mostly **services and non-mobile robots**, not the robots of this catalog:

- Categories seen: `융복합경비및감시용로봇` (14), `로봇페인팅서비스` (13), `안내용로봇` (6), `감성교감로봇` (3), `감성교감로봇 임대서비스` (2), `순찰(경비)로봇 임대서비스` (2), `경비및감시용로봇` (1), and others in the 291 total.
- Makers seen: 세오로보틱스 (ARVO-P series), 로보프린트 (로봇페인팅), 앤로보틱스 (EZ-…), 이음에이아이 (EAGBOT-B), 레디메이드, 제이엠로보틱스, 효돌, 토룩, 매크로액트, 뉴빌리티 — none is one of the catalog's 51 Korean-maker records except Neubility, and that row is a **rental service**, not a product.
- Keyword searches for the catalog makers (`로보티즈`, `레인보우로보틱스`, `뉴빌리티`, `우아한형제들`, `에이로봇`, `뉴로메카`, `위로보틱스`, `디덴로보틱스`; English `Rainbow Robotics`, `Robotis`, `Neubility`, `AeiRobot`, `Hyundai`) and models (`GAEMI`, `RB-Y1`, `Dilly`, `MobED`, `Neubie`, `ALICE`) returned **0** relevant rows except the Neubility rental service below.

**The one hit — a service, not a robot product (Neubility):**

| Field (as returned) | Value |
|---|---|
| item name | `순찰(경비)로봇 임대서비스, 뉴빌리티` |
| detail item name | `순찰(경비)로봇 임대서비스` |
| supplier / maker | `주식회사 뉴빌리티` |
| item identification no | `26257496` (세부품명번호 `9898489902`) |
| contract no | `R26TA01975511` (MAS `Y`) |
| contract period | `20260622` – `20290621` |
| unit / amount | `식` / `2000000000` |

Because this is a **rental service (임대서비스)** and not a robot product listing, it does not establish that the NEUBIE model is listed as a good on the 종합쇼핑몰. If recorded at all it belongs in a note, not in `kr_procurement_listed`.

### 2.5 Korean maker official pages

Most makers in the 51 records already have Korean-market fields in the catalog (`name_ko` 20/51, `manufacturer_ko` 49/51, `kr_distributors` 38/51; issue #35/#154). Their Korean pages exist and are official, but they are **not a structured certification source**:

- ROBOTIS — Korean product page `https://www.robotis.com/ko/product/ecosystem-outgaemi` (개미: autonomous outdoor robot); newsroom `https://www.robotis.com/ko/newsroom/67` (2024-04-05: "실외이동로봇 안전인증 국내 최초 획득", first certificate in Korea).
- Neubility — `https://www.neubility.ai/ko/product`, sales site `https://sales.neubility.co.kr/` ("운행안전인증 국내 1호 통과").
- Woowa Brothers — `https://robot.baemin.com` (service descriptions; no specification or certificate table).
- Hyundai — `https://robotics.hyundai.com/` (MobED pages, e.g. `robotics.hyundai.com/story/log/view.do?seq=181`).
- Others (Rainbow Robotics, AeiROBOT, Robotis, etc.) publish Korean product pages and PDFs, but none of the 51 maker pages checked exposes a certificate number in a structured/JSON form; certification statements appear only in newsroom/press text (if at all).

**Use:** these pages remain the source for `name_ko`, `manufacturer_ko`, `kr_distributors`, and as corroboration of a certificate (e.g. a maker newsroom announcement). They do **not** replace the official registries for `kc_certified` / `kr_robot_cert`.

---

## 3. Machine-readability assessment

| Source | Format & access | Login / key | Stability | What can be automated | Verdict |
|---|---|---|---|---|---|
| KIRIA 실외이동로봇 운행안전인증 register | HTML table (`portalCertEstiStats.do`), server-rendered | None | Medium (page layout changes; certificate status changes via notice) | Parse table rows → cert no, company, product, model, date, specs, operating notes | **Feasible** (HTML parse; verify against 공표 notices; monthly) |
| KIRIA KS register | HTML (`portalCertEstiState.do`) | None | Medium | Parse rows (2 today) | **Feasible**, low volume |
| KATS Safety Korea 인증정보 검색 | HTML form POST (`/release/certificationsearch`, `/release/certDetail`), needs JSESSIONID cookie; no JSON | None for HTML search | Medium | Per-model lookup script possible; not a bulk API | **Feasible for spot checks**; bulk needs Open API approval |
| KATS Open API | Application form → e-mail `safetykorea@korea.kr` → key | Key by application | Official | Bulk KC safety / recall data | **Blocked on application** (owner action) |
| 공공데이터포털 #15116894 (KC safety + recall API) | REST JSON+XML via data.go.kr | `serviceKey` (활용신청; 운영 심의승인) | Official | Bulk search by model/maker | **Blocked on data.go.kr key** |
| 공공데이터포털 #15040703 (KC safety CSV) | CSV file, one-off 2022 snapshot | None (file download) | Static | Historical list only | **Low value** (stale snapshot) |
| 국립전파연구원 적합성평가 검색 (RRA) | HTML POST, date range required, CAPTCHA | None but CAPTCHA | Medium | Manual only | **Not automated** in this round; separate key (e.g. `kc_radio_certified`) would need its own design |
| 조달청 종합쇼핑몰 web search JSON | Undocumented POST `shopUntySrchApi.do` | None | Low (undocumented) | Survey only | **Do not depend on it** |
| 공공데이터포털 #15129471 (조달청 쇼핑몰 품목정보 API) | REST JSON+XML | `serviceKey` (자동승인) | Official | Search MAS / 일반단가 / 제3자단가 / 쇼핑몰 등록 품목, with 인증정보 fields | **Recommended route** once a key exists |
| 공공데이터포털 #15142663 (쇼핑몰 품목 등록 내역 CSV) | CSV 12,864 rows | None (file) | Periodic (자동 갱신) | Filter by maker / item name | **Good stop-gap** (no key), but no model-level history |
| Maker Korean pages | Free HTML | None | — | Not structured | Corroboration only |

---

## 4. Coverage estimate

Snapshot basis: `data/robots.json` on 2026-12-20 — **1,015 records**, of which **51 records carry `country: "South Korea"`** (the issue said "~30"; the actual count is 51 records / 23 manufacturer strings → **20 makers** after case/spelling normalisation: ROBOTIS/Robotis, ROBROS/Robros, Hyundai Motor Group/(Robotics LAB), etc.). Category split: Humanoid 27, Quadruped 6, AMR 5, Indoor delivery 5, Outdoor delivery 3, Wheel-legged 3, Misc 1, Mobile platform 1.

| Field | Records with an official value (of 51) | Makers (of 20) | Note |
|---|---|---|---|
| KC safety certification (complete robot) | **0** | 0 | Not a KC safety item; components only (see §2.1). Expected near-zero for the whole catalog. |
| KIRIA 실외이동로봇 운행안전인증 | **4** (7.8%) | 4 (20%) | 21 of the 28 register rows match catalog records (GAEMI 9, NEUBIE 9, dilly 2, MobED Pro 1). The remaining 7 rows are makers not in the catalog (도구 로보틱스 2 — one catalog record `dogu-patrover` exists but has no `country`; HL Robotics 1; Mobin 2; Naver Labs 1; AR247 1). The certificate only covers outdoor mobile robots ≤15 km/h / ≤500 kg, so the realistic ceiling among the 51 is the outdoor-capable subset (3 Outdoor delivery + a few wheel-legged/indoor-outdoor robots), not all 51. |
| KIRIA KS 인증 (intelligent robots) | **0** | 0 | Register holds only 2 wearable-robot certificates (out of scope). |
| 조달청 종합쇼핑몰 product listing | **0** | 0 | One rental-service item for Neubility (not a product). No catalog maker has an item in the `로봇` keyword categories (`융복합경비및감시용로봇`, `안내용로봇`, …). |
| Maker Korean page (existing fields) | `name_ko` 20 · `manufacturer_ko` 49 · `kr_distributors` 38 | — | Already in the catalog from issues #35/#154; no new value from this pilot. |

**Estimate for the full catalog (not measured):** KC safety certification would remain effectively 0 for robots (component certificates should not be attached to robots). KIRIA outdoor certification applies only to outdoor mobile robots (roughly the Outdoor delivery category and a handful of outdoor-capable platforms). A few individual lookups could still be missing for non-Korean makers sold in Korea — out of scope of this pilot.

---

## 5. Pilot results — 51 Korean-maker records

**Method.**
1. KC safety DB (Safety Korea 인증정보 검색): maker-name queries for all 20 normalised makers (`레인보우로보틱스`, `로보티즈`, `로보티즈AI`, `뉴빌리티`, `우아한형제들`, `에이로봇`, `뉴로메카`, `위로보틱스`, `디덴로보틱스`, `현대자동차`, `삼현`, `홀리데이로보틱스`, `롭로스`, `로보빌더`, `티로보틱스`, `엑스와이지`, `퓨처로봇`, `마음에이아이`, `라이온로보틱스`, `한국과학기술원`) and model-name queries (`GAEMI`, `RB-Y1`, `ALICE`, `Dilly`, `MobED`, `Neubie`, `CLOi`, `HUBO`, `NAMI`). All returned **no whole-robot certificate**; hits were unrelated consumer goods/toys or components (below).
2. KIRIA registers: parsed all rows of `portalCertEstiStats.do` (28) and `portalCertEstiState.do` (2) on 2026-12-20.
3. 조달청 종합쇼핑몰: maker + model keyword survey (undocumented search endpoint), checked against the 51 records.
4. Values written below are **only** what the official source states. Everything else is left empty ("—").

**KC safety lookup notes (no value recorded):**
- `makerName=로보티즈` → 15 rows, all **완구** (OLLO, 알봇, 로보티즈 키즈랩, 바이올로이드, OLLO-T1/T2/H1 등; many 기간만료) — toys, not the GAEMI / humanoid robots.
- `makerName=로보빌더` → 1 row, 완구 `RQ` (기간만료).
- `makerName=현대자동차` → 1 row, 리튬이차전지시스템 `OSR102180` (반납) — not MobED.
- `modelName=MobED` → 1 row, **전기충전기 `MobED_Station`** (`JL07052-25001`, 적합, 2025-12-18, 인증기관 한국화학융합시험연구원; **제조사 주식회사 성지전자**, not Hyundai). A charger named after MobED exists, but the maker is a different company and the certified item is a charger — **not** recorded on `hyundai-mobed-pro`.
- `makerName=삼현` → rows are unrelated (조명, 유아용 캐리어, 학용품 등); `ALICE`, `Dilly`, `HUBO`, `NAMI`, `CLOi` → unrelated products (완구, 유모차, 유아용 섬유, 마사지기, 게임기구 등).
- `레인보우로보틱스`, `로보티즈AI`, `뉴빌리티`, `우아한형제들`, `에이로봇`, `뉴로메카`, `위로보틱스`, `디덴로보틱스`, `홀리데이로보틱스`, `롭로스`, `티로보틱스`, `엑스와이지`, `퓨처로봇`, `마음에이아이`, `라이온로보틱스`, `한국과학기술원`, `RB-Y1`, `GAEMI`, `Neubie` → 검색 결과 없음.
- Not checked: 국립전파연구원 (RRA) 전파 적합성평가 — see §2.1.

**KIRIA 실외이동로봇 운행안전인증 — the 4 matched records (official values):**

| Record | Certificate holder (as published) | Certificates (as published 2026-12-20) |
|---|---|---|
| `robotis-gaemi-outdoor` (GAEMI Outdoor Delivery Robot; note: "also called GAEMI-1") | ㈜로보티즈AI | `KIRIA-01-24-001-04` GAEMI-1-G40 (변경 2026-08-11) · `KIRIA-01-24-008-02` GAEMI-1-G40-O (2025-07-04) · `KIRIA-01-24-011-02` GAEMI-1-G40-SD (2025-07-04) · `KIRIA-01-25-001-03` GAEMI-1-G41-SA (2025-11-14) · `KIRIA-01-26-002-01` GAEMI50-SD (2026-06-22) · `KIRIA-01-26-009-01` GAEMI50-OD (2026-11-16) · `KIRIA-01-26-010-01` GAEMI50-SD-FLED (2026-11-16) · `KIRIA-01-26-011-01` GAEMI50-SD-LCD (2026-11-16) · `KIRIA-01-26-013-01` GAEMI45-SA (2026-11-30) |
| `neubility-neubie` (Neubie) | ㈜뉴빌리티 | `KIRIA-01-24-002-04` NB015 (변경 2026-06-15) · `KIRIA-01-24-006-04` NB015-P (2026-06-15) · `KIRIA-01-24-009-03` NB015R2 (2026-06-15) · `KIRIA-01-24-010-03` NB015R2-P (2026-06-15) · `KIRIA-01-24-012-05` NB015R2-S (2026-09-09) · `KIRIA-01-25-006-02` NB015R2-NP (2026-06-15) · `KIRIA-01-26-006-02` NB015R3-F (2026-11-16) · `KIRIA-01-26-007-01` NB015R3-S, NB015R3-SG (2026-10-07) · `KIRIA-01-26-008-01` NB015R2-SP (2026-11-16) |
| `woowa-dilly-x3` (Dilly X3) | ㈜우아한 형제들 | `KIRIA-01-25-003-01` dilly X3 (최초 2025-06-17) · `KIRIA-01-26-004-02` dilly X3-R1.4 (변경 2026-11-16) |
| `hyundai-mobed-pro` (MobED Pro) | 현대자동차㈜ | `KIRIA-01-26-003-01` MobED Pro (최초 2026-06-22) |

**Already in the catalog:** `neubility-neubie` and `woowa-dilly-x3` already carry `certifications: ["KIRIA outdoor mobile robot operation safety certification"]` with `safety_source: https://www.kiria.org/portal/cert/portalCertEstiStats.do` and a `safety_note` with the certificate number (`KIRIA-01-24-002-04` and `KIRIA-01-25-003-01`). The register adds the **other 8 Neubility certificates** and the **X3-R1.4** certificate, and confirms the two existing ones. `robotis-gaemi-outdoor` and `hyundai-mobed-pro` have no certification value today — both are new verified values. The records are family-level (GAEMI, NEUBIE, Dilly X3) while the register is per model code; the schema must therefore carry the covered **models** list with each certificate, and the certificate holder where it differs from the catalog manufacturer (㈜로보티즈AI vs `ROBOTIS`).

**Adjacent finding outside the 51:** `dogu-patrover` (DOGU, `country` is null) matches the register — 패트로버 Patrover PA2S (`KIRIA-01-24-004-02`) and Patrover R PA-R2 (`KIRIA-01-26-012-01`). It is not in the 51 because `country` is not set; flagged for a country check before any certification value is added.

**All 51 Korean-maker records — pilot table** (— = empty: no official source states it; not "no"):

| # | id | Name | Manufacturer | Category | name_ko | KC safety (complete robot) | KIRIA 실외이동로봇 운행안전인증 | 조달청 종합쇼핑몰 |
|---|---|---|---|---|---|---|---|---|
| 1 | `aeirobot-aimy` | AIMY | AeiROBOT | Humanoid | 에이미 | — | — | — |
| 2 | `aeirobot-alice-3` | ALICE 3 | AeiROBOT | Humanoid | — | — | — | — |
| 3 | `aeirobot-alice-4` | ALICE 4 | AeiROBOT | Humanoid | 앨리스4 | — | — | — |
| 4 | `aeirobot-alice-5` | ALICE 5 | AeiROBOT | Humanoid | 앨리스5 | — | — | — |
| 5 | `aeirobot-alice-m1` | ALICE M1 | AeiROBOT | Humanoid | — | — | — | — |
| 6 | `aeirobot-alice-m2` | ALICE M2 | AeiROBOT | Humanoid | 앨리스 M2 | — | — | — |
| 7 | `diden-robotics-diden-spider` | Diden Spider (Spider 30) | Diden Robotics | Quadruped | 디든 스파이더 30 | — | — | — |
| 8 | `diden-robotics-walker` | Diden Walker | Diden Robotics | Mobile platform | — | — | — | — |
| 9 | `future-robot-furo-s` | FURo-S | Future Robot | Indoor delivery | — | — | — | — |
| 10 | `holiday-robotics-friday` | FRIDAY | Holiday Robotics | Humanoid | — | — | — | — |
| 11 | `hyundai-tiger-x-1` | TIGER X-1 | Hyundai Motor Group | Wheel-legged | — | — | — | — |
| 12 | `hyundai-mobed-basic` | MobED Basic | Hyundai Motor Group (Robotics LAB) | Wheel-legged | 모베드 베이직 | — | — | — |
| 13 | `hyundai-mobed-pro` | MobED Pro | Hyundai Motor Group (Robotics LAB) | Wheel-legged | 모베드 프로 | — | 1 certificate (KIRIA-01-26-003-01) | — |
| 14 | `kaist-hound` | HOUND | KAIST | Quadruped | — | — | — | — |
| 15 | `kaist-hubo` | HUBO (KHR-3) | KAIST | Humanoid | 휴보 | — | — | — |
| 16 | `kaist-hubo-2` | HUBO 2 (KHR-4) | KAIST | Humanoid | 휴보 2 | — | — | — |
| 17 | `kaist-raibo` | RAIBO | KAIST | Quadruped | — | — | — | — |
| 18 | `lg-cloi-servebot` | CLOi ServeBot (Shelf type, LDLTR30) | LG Electronics | Indoor delivery | LG 클로이 서브봇 | — | — | — |
| 19 | `lg-cloid` | CLOiD | LG Electronics | Humanoid | LG 클로이드 | — | — | — |
| 20 | `maum-ai-jindo-bot` | JINDO BOT | Maum AI | Quadruped | 진도봇 | — | — | — |
| 21 | `neubility-billi` | Billi | Neubility | Humanoid | — | — | — | — |
| 22 | `neubility-neubie` | Neubie | Neubility | Outdoor delivery | 뉴비 | — | 9 certificates (NB015 … NB015R2-SP) | service listing only (rental) |
| 23 | `neuromeka-nami` | NAMI | Neuromeka | Humanoid | 나미 | — | — | — |
| 24 | `rainbow-robotics-drc-hubo-plus` | DRC-HUBO+ | Rainbow Robotics | Humanoid | — | — | — | — |
| 25 | `rainbow-robotics-mixx` | MIXX | Rainbow Robotics | Indoor delivery | — | — | — | — |
| 26 | `rainbow-rby1` | RB-Y1 | Rainbow Robotics | Humanoid | — | — | — | — |
| 27 | `rainbow-robotics-rb-y2` | RB-Y2 | Rainbow Robotics | Humanoid | — | — | — | — |
| 28 | `rainbow-robotics-rbm-d1000` | RBM-D1000 | Rainbow Robotics | AMR | — | — | — | — |
| 29 | `rainbow-robotics-rbm-d400` | RBM-D400 | Rainbow Robotics | AMR | — | — | — | — |
| 30 | `rainbow-robotics-rbm-s100a` | RBM-S100a | Rainbow Robotics | AMR | — | — | — | — |
| 31 | `rainbow-robotics-rbm-s100b` | RBM-S100b | Rainbow Robotics | AMR | — | — | — | — |
| 32 | `rainbow-robotics-rbq-10` | RBQ-10 | Rainbow Robotics | Quadruped | — | — | — | — |
| 33 | `raion-robotics-raibo2` | RAIBO2 | Raion Robotics | Quadruped | 라이보2 | — | — | — |
| 34 | `robobuilder-uxa-90` | UXA-90 | Robobuilder | Humanoid | — | — | — | — |
| 35 | `robotis-ai-sapiens-k1` | AI Sapiens K1 | ROBOTIS | Humanoid | — | — | — | — |
| 36 | `robotis-ai-worker` | AI Worker | ROBOTIS | Humanoid | — | — | — | — |
| 37 | `robotis-darwin-op` | DARwIn-OP | ROBOTIS | Humanoid | — | — | — | — |
| 38 | `robotis-gaemi-indoor` | GAEMI Indoor Service Robot | ROBOTIS | Indoor delivery | 개미 (실내) | — | — | — |
| 39 | `robotis-gaemi-outdoor` | GAEMI Outdoor Delivery Robot | ROBOTIS | Outdoor delivery | 개미 (실외) | — | 9 certificates (GAEMI-1-G40 … GAEMI45-SA) | — |
| 40 | `robotis-k0` | K0 | ROBOTIS | Humanoid | — | — | — | — |
| 41 | `robotis-op3` | OP3 | Robotis | Humanoid | — | — | — | — |
| 42 | `robotis-darwin-op2` | ROBOTIS OP2 (DARwIn-OP2) | ROBOTIS | Humanoid | — | — | — | — |
| 43 | `robros-igris-c` | IGRIS-C | Robros | Humanoid | — | — | — | — |
| 44 | `robros-igris-max` | IGRIS-MAX | ROBROS | Humanoid | — | — | — | — |
| 45 | `samhyun-boldum` | BOLDUM (HAMR 3-ton) | Samhyun | AMR | — | — | — | — |
| 46 | `t-robotics-tr-works` | TR-WORKS | T-Robotics | Humanoid | — | — | — | — |
| 47 | `wirobotics-allex` | ALLEX | WIRobotics | Misc | 알렉스 | — | — | — |
| 48 | `wirobotics-allex-02` | ALLEX-02 | WIRobotics | Humanoid | 알렉스-02 | — | — | — |
| 49 | `woowa-dilly-tower` | Dilly Tower | Woowa Brothers | Indoor delivery | 딜리타워 | — | — | — |
| 50 | `woowa-dilly-x3` | Dilly X3 | Woowa Brothers | Outdoor delivery | — | — | 2 certificates (dilly X3, dilly X3-R1.4) | — |
| 51 | `xyz-deux` | DEUX | XYZ | Humanoid | — | — | — | — |

All 51: KIRIA KS 인증 — no match (not shown as a column). No score, no ranking, no ordering by "most certified": the table is sorted by manufacturer then name, as in the catalog.

---

## 6. Recommended schema (proposal)

**Design rules (consistent with `AGENTS.md` §3 and the #178/#186/#187/#192 blocks):**

- Optional keys. **Omitted when no official source states the value — never `false`** in the data (empty is not "no").
- Every value carries its **own source URL**, which must also be in the record's `sources`.
- Value = what the registry publishes, verbatim enough to audit (certificate number, model codes, status, dates). No inference from components, no scoring, no ranking.
- A `checked` date records when the register was read (the registry changes; KIRIA adds/updates certificates and publishes 반납 notices).
- Production collection must use official routes only. The undocumented 종합쇼핑몰 web JSON is not a source for a recorded value; until a data.go.kr key exists, values come from a manual lookup with the official search URL recorded.

**Proposed keys:**

```
kc_certified           object | omitted   — whole-robot KC safety certificate (Safety Korea).
  cert_no              string             — 인증번호, e.g. "JL07052-25001"
  item                 string             — 품목명 / 인증구분 as published (e.g. "전기용품 안전인증 · 전기충전기")
  status               string             — 인증상태 as published (적합 / 안전확인 신고 / 기간만료 …)
  issued               string | null      — 인증일자 YYYY-MM-DD
  source               string (https URL) — the certDetail / 검색 URL used
kc_checked             string (YYYY-MM-DD) — the date the safety DB was checked for this record
kr_robot_cert          array of objects | omitted — KIRIA / Korean robot certificates.
  scheme               enum               — "outdoor_robot_safety" | "ks_robot" | "robot_conformity"
  cert_no              string             — e.g. "KIRIA-01-24-002-04"
  product_name         string | null      — 로봇 제품명 as published (e.g. "뉴비(NEUBIE)")
  holder               string | null      — certificate holder as published, where it differs from the record manufacturer (e.g. "㈜로보티즈AI")
  models               array of strings   — certified model codes as published (e.g. ["NB015"])
  changed              string | null      — 인증일 [최초/변경] as published, YYYY-MM-DD
  status               string | null      — "active" / "returned" only where a KIRIA notice states it (반납 공표); null when not stated
  source               string (https URL) — KIRIA register / 공표 notice URL
kr_robot_cert_checked  string (YYYY-MM-DD) — the date the KIRIA register was read
kr_procurement_listed  object | omitted — a product-level public-procurement listing of the model.
  channel              enum               — "g2b_shopping_mall" | "g2b_innovation_market" | "mas"
  item_no              string             — 물품식별번호 (e.g. itemIdnfNo)
  contract_no          string | null      — 계약번호
  item_name            string             — 물품식별명 / 세부품명
  supplier             string             — 계약업체 / 제조사 as listed
  checked              string (YYYY-MM-DD)
  source               string (https URL) — official listing / dataset URL
kr_procurement_note    string | null      — optional: service-only listings, exclusions
kr_cert_note           string | null      — scope note (components excluded, holder differs, …)
```

**Why objects/arrays instead of bare booleans:** a record can hold **several** certificates (GAEMI 9, NEUBIE 9, dilly X3 2), a certificate is per **model code** while catalog records are per family, and the certificate **holder** can differ from the catalog manufacturer (㈜로보티즈AI vs ROBOTIS). A bare boolean would lose the certificate number, the covered models and the source URL. If a simple UI filter is wanted, derive it from key presence (like `hasChallenge` in the existing code) and never store a derived boolean.

**Example (what the pilot data would look like, for the follow-up implementation):**

```json
"kr_robot_cert": [
  {
    "scheme": "outdoor_robot_safety",
    "cert_no": "KIRIA-01-26-003-01",
    "product_name": "자율 이송로봇",
    "models": ["MobED Pro"],
    "changed": "2026-06-22",
    "status": null,
    "source": "https://www.kiria.org/portal/cert/portalCertEstiStats.do"
  }
],
"kr_robot_cert_checked": "2026-12-20"
```

**Proposed EN+KO labels (for `assets/i18n.js` in both languages, per `AGENTS.md`):**

| key | EN | KO |
|---|---|---|
| `kc_certified` | KC safety certified | KC 안전인증 |
| `kc_cert_no` | KC certificate no. | KC 인증번호 |
| `kc_cert_status` | KC status | KC 인증상태 |
| `kc_cert_source` | KC source | KC 출처 |
| `kc_checked` | KC checked | KC 확인일 |
| `kr_robot_cert` | Korean robot certification | 국내 로봇 인증 |
| `kr_robot_cert_outdoor` | Outdoor mobile robot operation safety certification (KIRIA) | 실외이동로봇 운행안전인증 (KIRIA) |
| `kr_robot_cert_ks` | KS certification — intelligent robots (KIRIA) | KS 인증 — 지능형로봇 (KIRIA) |
| `kr_robot_cert_conformity` | Robot conformity certification (KIRIA) | 로봇적합성인증 (KIRIA) |
| `kr_robot_cert_holder` | Certificate holder | 인증 보유사 |
| `kr_robot_cert_models` | Certified models | 인증 모델 |
| `kr_robot_cert_source` | Certification source | 인증 출처 |
| `kr_robot_cert_checked` | Certification checked | 인증 확인일 |
| `kr_procurement_listed` | Listed on Nara Marketplace | 나라장터 종합쇼핑몰 등재 |
| `kr_procurement_item_no` | Procurement item no. | 물품식별번호 |
| `kr_procurement_contract_no` | Contract no. | 계약번호 |
| `kr_procurement_source` | Procurement source | 조달 출처 |
| `kr_procurement_checked` | Procurement checked | 조달 확인일 |
| `kr_procurement_note` | Procurement note | 조달 비고 |
| `kr_cert_note` | "Only what the public registry states; empty means no record was found — not 'not certified'. No score or ranking." | "공개 인증 명부에 기재된 내용만 담습니다. 비어 있다는 것은 '인증 없음'이 아니라 '명부에서 확인되지 않음'을 뜻합니다. 점수·순위는 없습니다." |

**Validation rules for `scripts/validate.py` (for the follow-up):**
- `kc_certified` object requires `cert_no`, `status`, `source` (https), `source` ∈ record `sources`, plus `kc_checked`; `kc_certified` must not be a boolean.
- `kr_robot_cert` is a non-empty array; each entry has `scheme` ∈ the enum, `cert_no` (KIRIA-… / KS format), non-empty `models`, `source` (https, also in `sources`); `kr_robot_cert_checked` required.
- `kr_procurement_listed` object requires `channel` ∈ enum, `item_no`, `item_name`, `supplier`, `checked`, `source`; `source` also in `sources`.
- Reject any key on a record whose `country` is not `South Korea`? **No** — foreign makers can hold Korean certificates/licenses (and Korean makers can be sold elsewhere); allow any record, require the source.
- No `false` values are accepted; absence means "no official record found".
- Scraping script (if added) must not write directly: it produces a review list; only curated values are merged.

---

## 7. Limitations and what unlocks automation

1. **KC safety API needs a key.** The Safety Korea Open API requires an e-mailed application (`safetykorea@korea.kr`, form at `/release/openapi`); 공공데이터포털 #15116894 requires a `serviceKey` and a use application (운영 심의승인). Until either exists, KC safety lookups stay manual spot checks (HTML form) and are expected to be empty for complete robots anyway.
2. **KC radio (RRA) was not piloted.** It has a CAPTCHA and a mandatory date range; its legacy Open API (emsit.go.kr) only returns a small set of fields. A separate field design (e.g. `kc_radio_certified` / `kc_radio_cert_no` with a source URL) should be a separate issue if Korean buyers need the `R-…` KC mark.
3. **KIRIA register has no API.** It is a server-rendered HTML table; a monthly parse script is feasible (with the public 공표 notices for per-certificate detail, and 반납 notices for status). The register's date column is the **latest change date**, not the first-issue date (e.g. MobED Pro is "최초 2026-06-22" in the notice, while the table shows only the latest date). Keep both dates only where the notice states them.
4. **조달청 needs a data.go.kr key for the documented API** (#15129471, 자동승인). The CSV file dataset (#15142663) needs no key but is a flat list, not model-level history; the shopping mall's own search JSON is undocumented. Until a key exists, `kr_procurement_listed` stays empty for all 51 records.
5. **Not checked in this round:** non-Korean makers sold in Korea (their Korean distributors and any KC/KS/certificates), 혁신장터 (ppi.g2b.go.kr) listings, and 우수조달물품 lists. None is part of the 51 Korean-maker pilot.
6. **Catalog records are families, registry rows are model codes.** Product-line mapping (e.g. GAEMI family ↔ GAEMI-1-G40 … GAEMI45-SA) must be human-reviewed; the pilot records the mapping above and the certificate holder (㈜로보티즈AI).

---

## Appendix A — sources opened (2026-12-20)

- https://www.safetykorea.kr/ · `robots.txt` Allow all
- https://www.safetykorea.kr/release/certificationsearch (POST form) · https://www.safetykorea.kr/release/certDetail · https://www.safetykorea.kr/release/itemSearch
- https://www.safetykorea.kr/release/openapi · https://www.safetykorea.kr/release/openapi2
- https://www.safetykorea.kr/policy/targetsSafetyCert
- https://www.data.go.kr/data/15116894/openapi.do · https://www.data.go.kr/data/15040703/fileData.do
- https://www.kiria.org/portal/cert/portalCertEstiSafe.do · https://www.kiria.org/portal/cert/portalCertEstiStats.do
- https://www.kiria.org/portal/cert/portalCertEstiKS.do · https://www.kiria.org/portal/cert/portalCertEstiState.do
- https://kiria.org/rp/kiria/cca/inr/page.dn · https://kiria.org/rp/kiria/cva/inr/page.dn
- https://www.kiria.org/portal/info/portalInfoNotiDetail.do?notiCode=NOTI_000000000001090 (MobED Pro) and …NOTI_000000000001089 / …119 / …118 / …123 / …111
- https://www.rra.go.kr/ko/license/A_c_search.do · https://www.rra.go.kr/ko/notice/go_7_2.do
- https://shop.g2b.go.kr/ (HTML5 browser gate) · POST https://shop.g2b.go.kr/gm/gms/gmsd/shopUntySrchApi.do (undocumented JSON, survey only)
- https://www.data.go.kr/data/15129471/openapi.do · https://www.data.go.kr/data/15142663/fileData.do
- https://www.standard.go.kr/KSCI/ksLedger/getKsCrtfcInsttPrdlst.do?menuId=60393&topMenuId=60387
- Maker pages: https://www.robotis.com/ko/product/ecosystem-outgaemi · https://www.robotis.com/ko/newsroom/67 · https://www.neubility.ai/ko/product · https://sales.neubility.co.kr/ · https://robot.baemin.com · https://robotics.hyundai.com/story/log/view.do?seq=181
- 법령: 국가법령정보센터 「전기용품 및 생활용품 안전관리법 시행규칙」 제3조 (별표 3·4·5) · 「지능형 로봇 개발 및 보급 촉진법」 제40조의2·제41조 및 2016-01-06 개정이유 · 산업통상자원부 공고 제2023-852호 (KIRIA 실외이동로봇 운행안전인증기관 지정, 2023-11-27)

## Appendix B — lookups executed (2026-12-20)

Safety Korea 인증정보 검색 (POST `/release/certificationsearch`):
`makerName` = 레인보우로보틱스 (0) · 로보티즈 (15: 완구) · 로보티즈AI (0) · 뉴빌리티 (0) · 우아한형제들 (0) · 에이로봇 (0) · 뉴로메카 (0) · 위로보틱스 (0) · 디덴로보틱스 (0) · 현대자동차 (1: 리튬이차전지시스템, 반납) · 삼현 (30 total: 비로봇) · 홀리데이로보틱스 (0) · 롭로스 (0) · 로보빌더 (1: 완구) · 티로보틱스 (0) · 엑스와이지 (0) · 퓨처로봇 (0) · 마음에이아이 (0) · 라이온로보틱스 (0) · 한국과학기술원 (0).
`modelName` = GAEMI (0) · RB-Y1 (0) · ALICE (unrelated) · Dilly (unrelated) · MobED (1: 전기충전기 MobED_Station, 제조사 성지전자) · Neubie (0) · CLOi (0) · HUBO (unrelated) · NAMI (unrelated).

KIRIA registers: 28 rows in `portalCertEstiStats.do`; 2 rows in `portalCertEstiState.do` (both Intops X-ble Shoulder, KS B 7322).

조달청 종합쇼핑몰 (undocumented search): `로봇` totalSize 291; `로보티즈` 0; `레인보우로보틱스` 0; `뉴빌리티` 1 (순찰(경비)로봇 임대서비스); `우아한형제들` 0; `에이로봇` 0; `뉴로메카` 0; `위로보틱스` 0; `디덴로보틱스` 0; `GAEMI` 0; `RB-Y1` 0; `Dilly` 0; `MobED` 0 (unrelated lighting); `Neubie` 0; `ALICE` 4 (unrelated).

## Appendix C — KIRIA 실외이동로봇 운행안전인증 register snapshot (2026-12-20)

| No | 인증일 [최초/변경] | 인증번호 | 회사명 | 로봇 제품명 | 모델명 |
|---|---|---|---|---|---|
| 1 | 2026.08.11 (변경) | KIRIA-01-24-001-04 | ㈜로보티즈AI | 자율주행 실외 이동로봇 개미 (GAEMI) | GAEMI-1-G40 |
| 2 | 2026.06.15 (변경) | KIRIA-01-24-002-04 | ㈜뉴빌리티 | 뉴비(NEUBIE) | NB015 |
| 3 | 2026.04.25 (변경) | KIRIA-01-24-004-02 | ㈜도구 로보틱스 | 패트로버 (Patrover) | PA2S |
| 4 | 2026.06.15 (변경) | KIRIA-01-24-006-04 | ㈜뉴빌리티 | 뉴비 패트롤 (NEUBIE PATROL) | NB015-P |
| 5 | 2025.07.04 (변경) | KIRIA-01-24-008-02 | ㈜로보티즈AI | 자율주행 실외 이동로봇 개미 (GAEMI) | GAEMI-1-G40-O |
| 6 | 2026.06.15 (변경) | KIRIA-01-24-009-03 | ㈜뉴빌리티 | 뉴비 (NEUBIE) | NB015R2 |
| 7 | 2026.06.15 (변경) | KIRIA-01-24-010-03 | ㈜뉴빌리티 | 뉴비 패트롤 (NEUBIE PATROL) | NB015R2-P |
| 8 | 2025.07.04 (변경) | KIRIA-01-24-011-02 | ㈜로보티즈AI | 자율주행 실외이동 로봇개미 (GAEMI) | GAEMI-1-G40-SD |
| 9 | 2026.09.09 (변경) | KIRIA-01-24-012-05 | ㈜뉴빌리티 | 두루아이 (DOOROOEYE) | NB015R2-S |
| 10 | 2025.11.14 (변경) | KIRIA-01-25-001-03 | ㈜로보티즈AI | 자율주행 실외이동 로봇 개미 (GAEMI) | GAEMI-1-G41-SA |
| 11 | 2025.06.17 (최초) | KIRIA-01-25-002-01 | 에이치엘 로보틱스㈜ | 골리 (GOALIE) | GL_N |
| 12 | 2025.06.17 (최초) | KIRIA-01-25-003-01 | ㈜우아한 형제들 | 실내·외 자율주행 배달 로봇 | dilly X3 |
| 13 | 2025.08.20 (최초) | KIRIA-01-25-004-01 | 모빈㈜ | M | M3.5 |
| 14 | 2025.12.26 (최초) | KIRIA-01-25-005-01 | 네이버랩스㈜ | Lungo | LABS-OR0100KR |
| 15 | 2026.06.15 (변경) | KIRIA-01-25-006-02 | ㈜뉴빌리티 | 뉴비패트롤(NEUBIE PATROL) | NB015R2-NP |
| 16 | 2026.04.30 (최초) | KIRIA-01-26-001-01 | 에이알247㈜ | 자율주행 순찰로봇 | 순로미 |
| 17 | 2026.06.22 (최초) | KIRIA-01-26-002-01 | ㈜로보티즈AI | 자율주행 실외이동로봇 개미(GAEMI) 순찰로봇 | GAEMI50-SD |
| 18 | 2026.06.22 (최초) | KIRIA-01-26-003-01 | 현대자동차㈜ | 자율 이송로봇 | MobED Pro |
| 19 | 2026.11.16 (변경) | KIRIA-01-26-004-02 | ㈜우아한 형제들 | 실내·외 자율주행 배달 로봇 | dilly X3-R1.4 |
| 20 | 2026.08.11 (최초) | KIRIA-01-26-005-01 | 모빈㈜ | P | P2 |
| 21 | 2026.11.16 (변경) | KIRIA-01-26-006-02 | ㈜뉴빌리티 | 뉴비 플로우 (NEUBI FLOW) | NB015R3-F |
| 22 | 2026.10.07 (최초) | KIRIA-01-26-007-01 | ㈜뉴빌리티 | 뉴비 쉴드 (NEUBI SHIELD) | NB015R3-S, NB015R3-SG |
| 23 | 2026.11.16 (최초) | KIRIA-01-26-008-01 | ㈜뉴빌리티 | 뉴비 쉴드+ (NEUBI SHIELD+) | NB015R2-SP |
| 24 | 2026.11.16 (최초) | KIRIA-01-26-009-01 | ㈜로보티즈AI | 자율주행 실외이동로봇 개미(GAEMI) | GAEMI50-OD |
| 25 | 2026.11.16 (최초) | KIRIA-01-26-010-01 | ㈜로보티즈AI | 자율주행 실외이동로봇 개미(GAEMI) | GAEMI50-SD-FLED |
| 26 | 2026.11.16 (최초) | KIRIA-01-26-011-01 | ㈜로보티즈AI | 자율주행 실외이동로봇 개미(GAEMI) | GAEMI50-SD-LCD |
| 27 | 2026.11.30 (최초) | KIRIA-01-26-012-01 | ㈜도구 로보틱스 | Patrover R | PA-R2 |
| 28 | 2026.11.30 (최초) | KIRIA-01-26-013-01 | ㈜로보티즈AI | 자율주행 실외이동로봇 개미(GAEMI) | GAEMI45-SA |

---

*Follow-up implementation issue:* [#200](https://github.com/htcrefactor/robot-catalog/issues/200) (opened from #198, `status:ready`, `type:feature`).
