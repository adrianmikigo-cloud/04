/**
 * Test centrum multimediów (warsaw-map/gallery.html) w jsdom.
 *
 *     node tests/gallery.mjs
 *
 * Wyjście: 0 = OK, 1 = błąd asercji, 2 = brak jsdom.
 */
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const APP = path.join(ROOT, "warsaw-map");

let JSDOM;
try {
  ({ JSDOM } = await import("jsdom"));
} catch {
  console.error("✗ brak jsdom — zainstaluj: npm i jsdom");
  process.exit(2);
}

const read = (p) => fs.readFileSync(path.join(APP, p), "utf8");
let failed = 0;
const ok = (cond, label, extra) => {
  if (cond) console.log("  ✓ " + label + (extra ? " — " + extra : ""));
  else { console.log("  ✗ " + label + (extra ? " — " + extra : "")); failed++; }
};

const dom = new JSDOM(read("gallery.html"), {
  runScripts: "outside-only",
  url: "http://localhost/warsaw-map/gallery.html",
  pretendToBeVisual: true,
});
const w = dom.window;
w.fetch = (u) => {
  const rel = String(u).replace(/^\.\.\//, "").replace(/^\.\//, "");
  const p = path.join(APP, rel);
  if (!fs.existsSync(p)) return Promise.resolve({ ok: false, status: 404 });
  return Promise.resolve({ ok: true, status: 200, json: () => Promise.resolve(JSON.parse(fs.readFileSync(p, "utf8"))) });
};
const errors = [];
w.console.error = (...a) => errors.push(a.join(" "));
w.console.warn = () => {};

w.eval(read("js/store.js"));
w.eval(read("js/gallery.js"));
await new Promise((r) => setTimeout(r, 900));

const d = w.document;
const q = (s) => d.querySelector(s);
const qa = (s) => [...d.querySelectorAll(s)];

const media = JSON.parse(read("data/media.json"));

console.log("\nWARSAW MAP — galeria");
ok(qa(".card").length === media.items.length, "wszystkie pliki wyrenderowane",
  qa(".card").length + " / " + media.items.length);
ok(qa("#chips .chip").length === media.categories.length + 1, "filtry kategorii",
  qa("#chips .chip").length + " chipów");
ok(qa("#modes button").length === 8, "8 trybów prezentacji", qa("#modes button").length);
ok(qa("#themes button").length === 8, "8 motywów", qa("#themes button").length);

/* przełączanie trybów */
let modesOk = true;
for (const m of ["grid", "grid4", "grid5", "strip", "editorial", "portfolio", "masonry"]) {
  q(`#modes [data-mode="${m}"]`).click();
  await new Promise((r) => setTimeout(r, 70));
  if (qa(".card").length < 10) modesOk = false;
}
ok(modesOk, "tryby prezentacji przełączają się");

/* suwak */
q('#modes [data-mode="slider"]').click();
await new Promise((r) => setTimeout(r, 120));
ok(!!q(".mode-slider .stage"), "suwak renderuje scenę", q(".mode-slider h3").textContent.slice(0, 32));
q("#sNext").click();
await new Promise((r) => setTimeout(r, 100));
ok(/2 \//.test(q(".mode-slider .pos").textContent), "suwak: następny slajd", q(".mode-slider .pos").textContent);

/* lightbox */
q('#modes [data-mode="masonry"]').click();
await new Promise((r) => setTimeout(r, 100));
q(".card").click();
await new Promise((r) => setTimeout(r, 120));
ok(q("#lb").classList.contains("is-open"), "lightbox otwarty", q("#lb h2").textContent.slice(0, 32));
ok(qa("#lb .arrow").length === 2, "strzałki lightboxa", qa("#lb .arrow").length);
q("#lb .next").click();
await new Promise((r) => setTimeout(r, 100));
ok(/2 \//.test(q("#lb .pos").textContent), "lightbox: następny plik", q("#lb .pos").textContent);
q("#lb .close").click();
ok(!q("#lb").classList.contains("is-open"), "lightbox zamyka się");

/* filtr + dopasowania */
const chip = qa("#chips .chip").find((b) => b.textContent.includes("Postacie"));
chip.click();
await new Promise((r) => setTimeout(r, 120));
ok(qa(".card").length === 5, "filtr Postacie", qa(".card").length + " kart");

const withPlace = media.items.filter((i) => i.locationId).length;
ok(withPlace > 0, "pliki powiązane z miejscami", withPlace);
const titleMatches = media.items.filter((i) => i.locationMatch === "title").length;
ok(titleMatches > 0, "kadry z miejscem wg tytułu", titleMatches);

ok(errors.length === 0, "brak błędów konsoli", errors.slice(0, 2).join(" | "));

console.log(failed ? `\n✗ ${failed} asercji nie przeszło` : "\n✓ wszystkie asercje przeszły");
process.exit(failed ? 1 : 0);
