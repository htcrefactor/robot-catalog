// Glossary search (issue #179): filters the entries on glossary.html and glossary.ko.html as you
// type. It only hides rows the page already printed — nothing is fetched, scored or reordered.
(() => {
  const box = document.getElementById("glq");
  if (!box) return;
  const count = document.getElementById("glcount");
  const rows = Array.from(document.querySelectorAll(".glrow"));
  const groups = Array.from(document.querySelectorAll(".glgroup"));
  const total = rows.length;
  let empty = document.getElementById("glempty");
  if (!empty) {
    empty = document.createElement("p");
    empty.id = "glempty";
    empty.className = "small muted";
    empty.hidden = true;
    box.closest(".panel").appendChild(empty);
  }
  const paint = () => {
    const term = box.value.trim().toLowerCase();
    let shown = 0;
    rows.forEach((row) => {
      const hit = !term || row.textContent.toLowerCase().includes(term);
      row.hidden = !hit;
      if (hit) shown++;
    });
    groups.forEach((group) => {
      const any = Array.from(group.querySelectorAll(".glrow")).some((row) => !row.hidden);
      group.hidden = !any;
      const single = group.querySelector("details.glsingle");
      if (term && single && any) single.open = single.querySelectorAll(".glrow:not([hidden])").length > 0;
    });
    if (count) count.textContent = term ? t("gl_shown", { a: shown, t: total }) : "";
    empty.textContent = term && !shown ? t("gl_nomatch") : "";
    empty.hidden = !(term && !shown);
  };
  box.addEventListener("input", paint);
})();
