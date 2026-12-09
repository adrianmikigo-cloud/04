# FIVE VOICES — gra filmowa

**Marka:** `FIVE VOICES` · **Tytuł:** *Ulica Pięciu Głosów* · **Sezon 01** · **Adres:** [`/04/cinematic/`](https://adrianmikigo-cloud.github.io/04/cinematic/)

Interaktywny film w świecie **WARSAW FIVE**: cztery misje, wybory, dowody i dedukcje, relacje
między bohaterami i kilka zakończeń. Gracz nie „przechodzi leveli” — prowadzi śledztwo w mieście,
które pamięta ulice wymazane z mapy.

Nazwa i zasady nazewnictwa: [`PROJECTS.md`](../PROJECTS.md) (FIVE VOICES należy do rodziny
`FLOW` / `CITY REBORN`, a folder `cinematic/` pozostaje stabilnym adresem).

## Co jest w środku

| Warstwa | Plik | Odpowiada za |
|---|---|---|
| Dane | `js/data.js` | graf misji i scen, postacie, dowody, dedukcje, presety wyglądu, walidacja grafu |
| Silniki | `js/engines/*.js` | story, slider (crossfade + parallax + swipe), misje, sceny, dialogi, dowody, relacje, wybory, stan, zapis, audio |
| UI | `js/app.js` | wyłącznie okablowanie widoku — stan zmieniają silniki |
| Styl | `cinematic.css` | HUD, intro, ekran gry, panel misji, ustawienia |
| Architektura | [`ARCHITECTURE.md`](ARCHITECTURE.md) | opis modułów, kształt stanu, jak dodawać treść |

**Zapis gry:** `localStorage`, wersjonowany stan z migracją (`save-engine.js`), migawki przy
cofaniu. **Dostępność:** napisy do narracji, pauza, pełny ekran, sterowanie klawiaturą,
`prefers-reduced-motion`.

## Media, z których korzysta gra

- obrazy scen: `assets/img-webp/keyframes/*.webp` (ścieżki w `data.js` są relatywne do `assets/img-webp/`),
- narracja: `book02/audio/*.mp3` (ścieżki relatywne do `book02/audio/`),
- wideo: `assets/media/acts/**/*.mp4` — pole `video` na scenie; dziś użyte raz
  (`act1-e01-s01-05-the-unmapped-bridge.mp4`), a w repo czeka 31 kolejnych klipów,
- SFX i ambienty: `assets/audio/sfx/*.wav`, `story-studio/assets/audio/*.mp3`.

Audio jest **opt-in** (wymaga gestu użytkownika) — to świadoma decyzja: przeglądarki blokują
autoplay, a gra nie może zaczynać się od dźwięku bez zgody.

## Uruchomienie i testy

```bash
python3 -m http.server 5300            # z katalogu repo
# http://127.0.0.1:5300/cinematic/

node --test tests/cinematic.test.mjs   # graf, stan, dowody, dialogi, audio, zapis
node tests/e2e.mjs http://127.0.0.1:5300/   # reszta strony (linki, galerie)
```

Testy `cinematic.test.mjs` nie potrzebują przeglądarki — importują silniki bezpośrednio.
Zmiana nazwy marki jest pilnowana testem (patrz `tests/cinematic.test.mjs`).

## Zasady nazewnictwa w tym projekcie

- **Marka w UI:** `FIVE VOICES` (CAPS) + podtytuł `GRA FILMOWA · INTERACTIVE FILM`.
- **Tytuł dzieła:** *Ulica Pięciu Głosów* — tylko w `<h1>`, dokumentacji i materiałach.
- **Nowe silniki:** `js/engines/<rola>-engine.js` (np. `score-engine.js`, `fmv-engine.js`).
- **Nowe sceny:** wyłącznie w `js/data.js` (`world.missions`), z walidacją grafu.
- **Media:** w folderach współdzielonych (`assets/`, `book02/audio/`), nigdy w duplikacie
  `cinematic/assets/`.
- **Adres:** `/04/cinematic/` — nie zmieniamy (URL jest kontraktem).

## Roadmapa multimediów (kolejność wg stosunku efektu do pracy)

1. **Pakiet filmowy** — beaty FMV na przejściach misji (slot `video` już istnieje), karty
   rozdziałów, napisy końcowe ze statystykami przebiegu, opcjonalny tryb kinowy (letterbox + ziarno).
2. **ScoreEngine + SFX bus** — 3–4 stem'y muzyki crossfadowane wg napięcia (dowody, relacje, finał),
   stingle wyborów i dowodów, ambience per lokacja, ducking pod narracją.
3. **Trailer Twojego przebiegu** — z `history` wyborów budowany 20-sekundowy montaż (ffmpeg w `tools/`),
   gotowy do pobrania i podzielenia się.
4. **Galeria zakończeń + graf przebiegu** — co zobaczyłeś, czego nie; eksport/import zapisu.
5. **Codex z mostem do CITY REBORN** — „zobacz to miejsce po odbudowie” przy scenach sprzed odbudowy.

## Stan

| Element | Status |
|---|---|
| Graf misji (prolog → archiwum/zajezdnia → szyfr → świt) | gotowy |
| Wybory, dowody, dedukcje, relacje, zakończenia | gotowe |
| Zapis/wczytanie + migracje | gotowe |
| Narracja audio + napisy | częściowo (opt-in, per scena) |
| Wideo w scenach | 1 scena z 32 dostępnych klipów |
| Dynamiczna muzyka / SFX | brak (pojedynczy utwór w tle) |
| Trailer przebiegu, galeria zakończeń | brak |
