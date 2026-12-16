// schema.org structured data (JSON-LD) for a robot page — issue #183.
//
// scripts/build_jsonld.py writes one Product block per robot to jsonld/<id>.json, built from the
// record in data/robots.json: name, brand, manufacturer, category, image, url, and one
// additionalProperty per spec value the record actually carries. A value the record does not carry
// is not in the file — the build never guesses one — and no price, offer, rating or ranking is in
// it either.
//
// This injects that file as it is. The page therefore publishes exactly what the snapshot holds, so
// the two cannot drift apart, and md/<id>.md links the same file for a crawler that runs no
// JavaScript.
function jsonLdUrl(id, siteBase) {
  const base = siteBase || (location.origin + location.pathname.replace(/[^/]*$/, ""));
  return base + "jsonld/" + encodeURIComponent(id) + ".json";
}

function injectJsonLd(o, doc) {
  const d = doc || (typeof document !== "undefined" ? document : null);
  if (!o || !d || !d.head) return false;
  let s = d.getElementById("jsonld");
  if (!s) {
    s = d.createElement("script");
    s.type = "application/ld+json";
    s.id = "jsonld";
    d.head.appendChild(s);
  }
  s.textContent = JSON.stringify(o);
  return true;
}

function loadJsonLd(id, doc) {
  const d = doc || (typeof document !== "undefined" ? document : null);
  if (!d || !d.head || !id) return Promise.resolve(false);
  const url = jsonLdUrl(id);
  // Say where the block came from, so a reader (or a crawler that does not run scripts) can fetch
  // the snapshot itself instead of parsing the rendered page.
  if (!d.head.querySelector('link[data-jsonld]')) {
    const l = d.createElement("link");
    l.rel = "alternate";
    l.type = "application/ld+json";
    l.href = url;
    l.setAttribute("data-jsonld", "");
    d.head.appendChild(l);
  }
  return fetch(url, { cache: "no-cache" })
    .then(x => (x.ok ? x.json() : null))
    .then(o => (o ? injectJsonLd(o, d) : false))
    .catch(() => false);
}
