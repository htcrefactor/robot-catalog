// Korean search (issue #255): shared query normalisation and matching for index.html and table.html.
//
// What a visitor can type:
//   - Hangul in NFC or NFD (macOS sends NFD) — searchNorm() normalises both the query and the text
//     to NFC and lower-cases Latin letters, so "유니트리" and its decomposed form match the same records;
//   - initial-consonant (초성) queries such as "ㅇㄴㅌㄹ" — a token made only of Hangul consonants
//     (U+3131–U+314E) is matched against the initial consonants (초성) of name_ko / manufacturer_ko
//     and of the record's Korean aliases, and must be at the START of one of those words (or of the
//     whole string with its spaces removed, so "ㅂㅅㅌㄷㅇ" matches "보스턴 다이내믹스");
//   - Korean transliterations of makers and robots — data/search_aliases.json (search-only: the
//     aliases are never shown as names or specs and never change a record);
//   - ordinary substrings, exactly as before (index.html: name, manufacturer, name_ko,
//     manufacturer_ko and Korean distributor names; table.html: the record's JSON text).
//
// The match never scores, ranks or re-sorts anything: the page keeps its own sort (.sort() in
// index.html; the column sort in table.html), and this file only answers "does this record match?".

// Initial consonants of a Hangul syllable, in Unicode order (가 U+AC00 has index 0 -> ㄱ).
const KO_CHOSEONG = "ㄱㄲㄴㄷㄸㄹㅁㅂㅃㅅㅆㅇㅈㅉㅊㅋㅌㅍㅎ";

// Query and text normalisation: NFC (so NFD input matches composed Hangul) + lower case.
function searchNorm(s) {
  return String(s == null ? "" : s).normalize("NFC").toLowerCase();
}

// Is this query token made only of Hangul consonants (초성)? Compatibility jamo ㄱ–ㅎ are U+3131–U+314E.
function searchIsChoseong(tok) {
  return /^[\u3131-\u314E]+$/.test(tok);
}

// Initial-consonant form of a string: every Hangul syllable becomes its initial consonant (초성);
// everything else (Latin letters, digits, spaces) stays as it is, so a mixed string keeps its shape.
function searchChoseong(s) {
  const t = searchNorm(s);
  let out = "";
  for (let i = 0; i < t.length; i++) {
    const c = t.charCodeAt(i);
    if (c >= 0xAC00 && c <= 0xD7A3) out += KO_CHOSEONG.charAt(Math.floor((c - 0xAC00) / 588));
    else out += t.charAt(i);
  }
  return out;
}

// Turn the loaded data/search_aliases.json into a lookup: maker name -> aliases, robot id -> aliases.
function searchAliasIndex(data) {
  const makers = new Map(), robots = new Map();
  ((data && data.makers) || []).forEach(e => {
    if (e && e.manufacturer && Array.isArray(e.aliases)) makers.set(e.manufacturer, e.aliases.slice());
  });
  ((data && data.robots) || []).forEach(e => {
    if (e && e.id && Array.isArray(e.aliases)) robots.set(e.id, e.aliases.slice());
  });
  return { makers, robots };
}

// Fetch data/search_aliases.json. A failure never breaks search: the index just has no aliases.
async function loadSearchAliases() {
  try {
    const res = await fetch("data/search_aliases.json", { cache: "no-cache" });
    if (!res.ok) return searchAliasIndex(null);
    return searchAliasIndex(await res.json());
  } catch (e) {
    return searchAliasIndex(null);
  }
}

// Aliases for one record: its maker's aliases plus its own robot aliases (search-only).
function searchAliasesFor(r, aliasIndex) {
  const out = [];
  if (!aliasIndex || !r) return out;
  if (aliasIndex.makers && aliasIndex.makers.has(r.manufacturer)) out.push.apply(out, aliasIndex.makers.get(r.manufacturer));
  if (aliasIndex.robots && aliasIndex.robots.has(r.id)) out.push.apply(out, aliasIndex.robots.get(r.id));
  return out;
}

// Build the per-record search index once: {r, text, cho}.
//   texts(r)     -> the strings ordinary queries are matched against (the page's existing fields)
//   choTexts(r)  -> the Korean strings initial-consonant queries match (name_ko, manufacturer_ko)
// The aliases are appended to both.
function searchBuild(rows, aliasIndex, texts, choTexts) {
  return rows.map(r => {
    const al = searchAliasesFor(r, aliasIndex);
    const text = searchNorm([].concat(texts(r), al).filter(Boolean).join(" "));
    const cho = [].concat(choTexts(r), al).filter(Boolean).map(searchChoseong).join(" ");
    return { r, text, cho };
  });
}

// Does one record's index entry match the query? Every whitespace-separated token must match:
// a 초성-only token at the start of a 초성 word, any other token as a substring of the text.
function searchEntryMatch(entry, query) {
  const q = searchNorm(query).trim();
  if (!q) return true;
  if (!entry) return false;
  const toks = q.split(/\s+/);
  for (let i = 0; i < toks.length; i++) {
    const tok = toks[i];
    if (searchIsChoseong(tok)) {
      if (!searchChoHas(entry.cho, tok)) return false;
    } else if (entry.text.indexOf(tok) < 0) {
      return false;
    }
  }
  return true;
}

// A 초성 token must start a word of the 초성 text, or the whole text with its spaces removed.
function searchChoHas(cho, tok) {
  if (!cho) return false;
  const words = cho.split(/\s+/);
  for (let i = 0; i < words.length; i++) if (words[i] && words[i].indexOf(tok) === 0) return true;
  return cho.replace(/\s+/g, "").indexOf(tok) === 0;
}
