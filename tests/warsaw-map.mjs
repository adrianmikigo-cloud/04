/**
 * Test aplikacji WARSAW MAP (warsaw-map/index.html) w jsdom.
 *
 * jsdom nie ma silnika layoutu, więc Leaflet jest zaślepiony — test sprawdza
 * dane, renderowanie paneli, filtry, wyszukiwarkę, przełączniki układów
 * i motywów, kartę miejsca oraz CINEMATIC TOUR. Renderowania kafelków mapy
 * nie sprawdza (to robi przeglądarka).
 *
 *     node tests/warsaw-map.mjs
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

/* ── zaślepka Leaflet ─────────────────────────────────────────────────── */
function group() {
  return {
    addTo() { return this; },
    clearLayers() { return this; },
    eachLayer() { return this; },
    setStyle() { return this; },
  };
}
function marker() {
  const m = { on() { return m; }, bindPopup() { return m; }, addTo() { return m; }, getElement() { return null; } };
  return m;
}
function fakeMap() {
  const map = {
    _zoom: 12,
    on() { return map; },
    getZoom() { return map._zoom; },
    setView(la, z) { map._zoom = z || map._zoom; return map; },
    flyTo() { return map; },
    fitBounds() { return map; },
    invalidateSize() { return map; },
    latLngToContainerPoint(ll) { return { x: (ll[1] - 20.9) * 4000, y: (52.4 - ll[0]) * 4000 }; },
    removeLayer() { return map; },
    createPane() { return { style: {}, appendChild() {} }; },
    remove() {},
  };
  return map;
}
const L = {
  map: fakeMap,
  layerGroup: group,
  tileLayer: () => ({ on() { return this; }, addTo() { return this; } }),
  marker,
  divIcon: (o) => o,
  geoJSON: () => group(),
  polyline: group,
  latLngBounds: (a) => ({ a }),
  control: { zoom: () => ({ addTo() { return this; } }), scale: () => ({ addTo() { return this; } }) },
};

/* ── DOM + fetch z dysku ──────────────────────────────────────────────── */
const dom = new JSDOM(read("index.html"), {
  runScripts: "outside-only",
  url: "http://localhost/warsaw-map/index.html",
  pretendToBeVisual: true,
});
const w = dom.window;
w.L = L;
w.fetch = (u) => {
  const raw = String(u);
  const up = raw.startsWith("../");
  const rel = raw.replace(/^\.\.\//, "").replace(/^\.\//, "");
  const p = up ? path.join(ROOT, rel) : path.join(APP, rel);
  if (!fs.existsSync(p)) return Promise.resolve({ ok: false, status: 404 });
  return Promise.resolve({ ok: true, status: 200, json: () => Promise.resolve(JSON.parse(fs.readFileSync(p, "utf8"))) });
};
const errors = [];
w.console.error = (...a) => errors.push(a.join(" "));
w.console.warn = () => {};

w.eval(read("js/store.js"));
w.eval(read("js/map.js"));
w.eval(read("js/app.js"));
await new Promise((r) => setTimeout(r, 1100));

const d = w.document;
const q = (s) => d.querySelector(s);
const qa = (s) => [...d.querySelectorAll(s)];

console.log("\nWARSAW MAP — app");
ok(qa("#resultsBody .result-row").length === 47, "lista miejsc", qa("#resultsBody .result-row").length + " wierszy");
ok(qa("#legend li").length === 12, "legenda kategorii", qa("#legend li").length);
ok(qa("#stripTrack a").length > 0, "pasek kadrów", qa("#stripTrack a").length);
ok(qa(".route-card").length === 3, "karty tras", qa(".route-card").length);
/* podkład mapy: satelita (bez klucza) / wektor / noc */
ok(qa("#baseSwitch [data-base]").length === 3, "przełącznik podkładu ma 3 tryby", qa("#baseSwitch [data-base]").length);
ok(q('#baseSwitch [data-base="satellite"]').getAttribute("aria-pressed") === "true", "domyślny podkład: satelita (bez klucza)");
ok(q("#map").classList.contains("base-satellite"), "mapa startuje z klasą base-satellite");
q('#baseSwitch [data-base="vector"]').click();
ok(q('#baseSwitch [data-base="vector"]').getAttribute("aria-pressed") === "true", "przełączanie na podkład wektorowy");
ok(q('#baseSwitch [data-base="satellite"]').getAttribute("aria-pressed") === "false", "poprzedni tryb jest wyłączony");
ok(q("#map").classList.contains("base-vector") && q("#map").classList.contains("is-offline"), "mapa w trybie wektorowym (offline)");
q('#baseSwitch [data-base="night"]').click();
ok(q("#map").classList.contains("base-night"), "przełączanie na podkład nocny");
q('#baseSwitch [data-base="satellite"]').click();
ok(q("#map").classList.contains("base-satellite"), "powrót na satelitę");

/* kolor kinowy podkładu */
ok(!!q("#gradeBtn"), "przycisk koloru kinowego istnieje");
if (q("#gradeBtn")) {
  q("#gradeBtn").click();
  ok(q("html").dataset.grade === "off", "wyłączanie koloru kinowego");
  q("#gradeBtn").click();
  ok(q("html").dataset.grade === "on", "włączanie koloru kinowego");
}

/* wyszukiwarka */
const input = q("#q");
input.value = "zabkowska";
input.dispatchEvent(new w.Event("input", { bubbles: true }));
await new Promise((r) => setTimeout(r, 150));
ok(qa("#searchResults .sr-item").length >= 2, "wyszukiwarka", qa("#searchResults .sr-item").length + " trafień");
input.value = "";
input.dispatchEvent(new w.Event("input", { bubbles: true }));

/* zwijanie listy */
const toggle = q("#resultsToggle");
ok(!!toggle, "przycisk zwijania listy istnieje");
if (toggle) {
  toggle.click();
  ok(q("#results").classList.contains("is-collapsed"), "lista zwija się");
  ok(toggle.getAttribute("aria-expanded") === "false", "aria-expanded po zwinięciu");
  ok(!q("#resultsOpen").hidden, "przycisk ponownego otwarcia widoczny");
  q("#resultsOpen").click();
  ok(!q("#results").classList.contains("is-collapsed"), "lista rozwija się z powrotem");
}

/* selektor trasy */
const sel = q("#routeSel");
ok(!!sel && sel.options.length === 4, "selektor trasy", sel ? sel.options.length + " opcji" : "brak");
if (sel) {
  sel.value = "praga-i-wisla";
  sel.dispatchEvent(new w.Event("change", { bubbles: true }));
  ok(sel.value === "praga-i-wisla", "wybór trasy 2 działa");
  sel.value = "";
  sel.dispatchEvent(new w.Event("change", { bubbles: true }));
}

/* karta miejsca + pasek multimediów */
const row = q("#resultsBody .result-row");
row.click();
await new Promise((r) => setTimeout(r, 250));
ok(q("#detail").classList.contains("is-open"), "karta miejsca otwarta");
ok(qa("#detail .facts div").length === 4, "fakty w karcie", qa("#detail .facts div").length);
ok(qa("#detail h3").length >= 4, "sekcje karty", qa("#detail h3").length);
ok(qa("#detail .card-strip-row a").length > 0, "pasek multimediów w karcie",
  qa("#detail .card-strip-row a").length + " miniature");

/* stała strona miejsca: link w karcie i "↗" w wierszu idą na ten sam adres */
const pageHref = row.querySelector(".row-page")?.getAttribute("href") || "";
ok(/^miejsce\/[^/]+\/$/.test(pageHref), "wiersz wyników linkuje do strony miejsca", pageHref || "brak linku");
const cardPage = q('#detail .detail-actions a[href^="miejsce/"]');
ok(cardPage !== null, "karta miejsca ma przycisk \"Strona miejsca\"",
  cardPage ? cardPage.getAttribute("href") : "brak linku");
ok(pageHref === (cardPage && cardPage.getAttribute("href")),
  "karta i wiersz wskazują tę samą stronę", pageHref);
/* klik w "↗" nie może otworzyć karty (bąbelkowanie) — sprawdzamy po zamknięciu */
q("#detail .detail-close")?.click();
await new Promise((r) => setTimeout(r, 120));
const link = row.querySelector(".row-page");
let navigated = false;
row.addEventListener("click", (e) => { if (e.target.closest(".row-page")) navigated = true; }, { once: true });
link?.click();
await new Promise((r) => setTimeout(r, 120));
ok(navigated && !q("#detail").classList.contains("is-open"),
  "klik w \"↗\" nie otwiera karty (link idzie na stronę miejsca)");

/* 8 układów i 8 motywów */
let layoutsOk = true;
for (const id of ["atlas", "explorer", "dashboard", "magazine", "portfolio", "immersive", "control", "map-full"]) {
  q(`#layoutSwitch [data-layout="${id}"]`).click();
  await new Promise((r) => setTimeout(r, 50));
  if (d.documentElement.dataset.layout !== id) layoutsOk = false;
}
ok(layoutsOk, "8 układów przełącza się");
q('#themeSwitch [data-theme="neon"]').click();
ok(d.documentElement.dataset.theme === "neon", "motyw neon włączony");
ok(JSON.parse(w.localStorage.getItem("warsaw-map.prefs.v1") || "{}").theme === "neon", "motyw zapisany");

/* tour */
q('#layoutSwitch [data-layout="map-full"]').click();
await new Promise((r) => setTimeout(r, 80));
q("#tourBtn").click();
await new Promise((r) => setTimeout(r, 250));
ok(q("#tour").classList.contains("is-open"), "CINEMATIC TOUR otwarty", q("#tourTitle").textContent);
q("#tourNext").click();
await new Promise((r) => setTimeout(r, 120));
ok(/2 \//.test(q("#tourStep").textContent), "tour przechodzi do kroku 2", q("#tourStep").textContent);
q("#tourClose").click();

/* CITY REBORN: płyty zakotwiczone w miejscu (data/index.json → karta miejsca) */
const index = JSON.parse(fs.readFileSync(path.join(ROOT, "city-reborn/data/index.json"), "utf8"));
const anchored = (index.plates || []).filter((p) => p.mapPlace);
if (anchored.length) {
  const target = anchored[0].mapPlace;
  w.WM.ui.openLocation(target);
  await new Promise((r) => setTimeout(r, 80));
  const box = q("#detail .detail-reborn");
  ok(Boolean(box), "karta miejsca pokazuje sekcję rekonstrukcji", target);
  ok(box && box.querySelectorAll(".reborn-plate").length === anchored.filter((p) => p.mapPlace === target).length,
     "każda zakotwiczona płyta ma własny wpis");
  ok(box && /hipoteza, nie dokumentacja/.test(box.textContent), "sekcja mówi, że to hipoteza");
  ok(box && box.querySelector('.reborn-link[href*="#/plate/"]') !== null, "wpis linkuje do dossier płyty");
} else {
  /* Brak zakotwiczonych płyt to poprawny stan, ale kod musi być gotowy:
     sprawdzamy stub wstrzyknięty do state i czysty stan bez płyt. */
  const fake = [{ id: "x", mapPlace: "pkin", date: "1945", title: { pl: "Test" }, sourceThumb: "x.webp",
                  variants: [{ key: "historical", status: "ready", file: "a.png", label: "A" }], sourceUrl: "" }];
  w.WM.ui.state.cityReborn = fake;
  w.WM.ui.openLocation("pkin");
  await new Promise((r) => setTimeout(r, 80));
  const box = q("#detail .detail-reborn");
  ok(Boolean(box), "sekcja rekonstrukcji gotowa (stub)");
  ok(box && /Tu było, tu jest rekonstrukcja/.test(box.textContent), "sekcja ma własny nagłówek");
  ok(box && /hipoteza, nie dokumentacja/.test(box.textContent), "sekcja mówi, że to hipoteza");
  ok(box && /Rekord archiwalny: brak potwierdzenia/.test(box.textContent), "brak linku nie jest zmyślany");
  w.WM.ui.state.cityReborn = [];
  w.WM.ui.openLocation("pkin");
  await new Promise((r) => setTimeout(r, 80));
  ok(!q("#detail .detail-reborn"), "bez płyt sekcja się nie pojawia");
}

ok(errors.length === 0, "brak błędów konsoli", errors.slice(0, 2).join(" | "));

console.log(failed ? `\n✗ ${failed} asercji nie przeszło` : "\n✓ wszystkie asercje przeszły");
process.exit(failed ? 1 : 0);
