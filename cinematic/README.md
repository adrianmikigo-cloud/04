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
| Silniki | `js/engines/*.js` | story, slider (crossfade + parallax + swipe), misje, sceny, dialogi, dowody, relacje, wybory, stan, zapis, audio, **sytuacja** (pasek + atlas), **reveal** (animacja tekstu), **kontrola** (arkusz skrótów + progi gestów) |
| UI | `js/app.js` | wyłącznie okablowanie widoku — stan zmieniają silniki |
| Styl | `cinematic.css` | HUD, intro, ekran gry, panel misji, ustawienia |
| Architektura | [`ARCHITECTURE.md`](ARCHITECTURE.md) | opis modułów, kształt stanu, jak dodawać treść |

**Zapis gry:** `localStorage`, wersjonowany stan z migracją (`save-engine.js`), migawki przy
cofaniu. **Dostępność:** napisy do narracji, pauza, pełny ekran, sterowanie klawiaturą,
`prefers-reduced-motion`.

## Ekran: sytuacja, atlas, tekst

Sześć warstw, które sprawiają, że ekran opisuje dokładnie tę scenę, którą widzi gracz:

1. **Pasek sytuacji** (w karcie narracji) — sześć małych chipów: `⌖` miejsce, `◷` godzina,
   `☾/◐/☀/◑` pora nocy, `▮▮▮▯▯` napięcie (1–5), `◈` dowody, `✓` cele. Miejsce i godzina
   otwierają atlas, napięcie i cele — dziennik, dowody — tablicę dowodów. Wszystkie wartości
   liczy `situation-engine.js` ze stanu gry, więc pasek nie może rozjechać się z fabułą.
2. **Atlas** (`#atlasDrawer`, skrót `A`) — stylizowana mapa SVG z sześcioma miejscami sezonu,
   bieżące miejsce podświetlone, odwiedzone oznaczone `✓`, miejsca z nieosiągniętych aktów
   zablokowane `○`. Pod mapą: karta „teraz na ekranie", lista miejsc i **kadry bieżącej misji**
   (aktywny / zapamiętany / jeszcze przed tobą) z podglądem grafiki i tekstem sceny.
   Atlas tylko pokazuje — wybór miejsca ani kadru nie zmienia stanu opowieści.
   Każde miejsce ma **kotwicę w prawdziwym mieście**: link `../warsaw-map/?place=<id>`
   otwiera tę samą lokalizację w module WARSAW MAP (karta miejsca, współrzędne, historia),
   a precyzja jest podana wprost: `dokładne` / `rejon` / `fikcja`.
3. **Dźwięk sceny** — tło zależy od aktu (`city-night`, `lamp-buzz`, `rain`), a sygnał od sytuacji:
   wzrost napięcia = dzwonek tramwaju, scena z niezbadanym śladem = stukanie w drzwi. Włącznik
   w *Ustawieniach*, tło zmiksowane na 0,16, więc narracja zawsze jest na wierzchu.
4. **Muzyka** — dwie warstwy (spokój `music-the-map`, napięcie `music-tension-pulse`) miksowane
   z napięcia: 1–2 tylko spokój, 3 pół na pół, 4–5 prawie tylko puls. Karta końcowa wycisza
   muzykę do zera. Miks główny 0,12, a gdy mówi lektor — 55 % tej wartości (narracja ma priorytet,
   ale muzyka nie znika na całą misję).
5. **Most CITY REBORN** (w atlasie) — zdjęcie archiwalne obok rekonstrukcji AI z suwakiem
   porównania i trzema wariantami (historyczna / współczesna / przyszłość). Oba obrazy pochodzą
   z opublikowanego katalogu; przy pustym katalogu panel **znika**, żeby gra nie udawała odbudowy.
   Płyta jest wybierana **po dzielnicy wybranego miejsca** (`districtKey`), potem po mieście,
   potem jako archiwum ogólne — i panel mówi, który to przypadek („płyta dzielnicy" /
   „archiwum miasta"), więc nic nie udaje konkretnej ulicy.
6. **Animacja tekstu** — narracja i dialogi wchodzą słowo po słowie, ale wyrazy są w DOM
   od pierwszej klatki (animuje się tylko `opacity`), więc czytnik ekranu dostaje całe zdanie,
   a układ nie skacze. Pierwsze naciśnięcie *Dalej* (albo klik w tekst) dopełnia zdanie,
   drugie przewraca scenę; auto-przewijanie startuje dopiero po pełnym zdaniu.

## Media, z których korzysta gra

- obrazy scen: `assets/img-webp/keyframes/*.webp` (ścieżki w `data.js` są relatywne do `assets/img-webp/`),
- narracja: `book02/audio/*.mp3` (ścieżki relatywne do `book02/audio/`),
- wideo: `assets/media/acts/**/*.mp4` — pole `video` na scenie; dziś użyte raz
  (`act1-e01-s01-05-the-unmapped-bridge.mp4`), a w repo czeka 31 kolejnych klipów,
- SFX i ambienty: `assets/audio/sfx/*.wav` (bity sceny), `story-studio/assets/audio/*.mp3`,
- archiwum CITY REBORN: `city-reborn/data/catalog.json` + `city-reborn/source|restored/**` (tylko odczyt),
- muzyka: `story-studio/assets/audio/music-*.mp3` (dwie warstwy partytury).

Audio jest **opt-in** (wymaga gestu użytkownika) — to świadoma decyzja: przeglądarki blokują
autoplay, a gra nie może zaczynać się od dźwięku bez zgody.

## Uruchomienie i testy

```bash
python3 -m http.server 5300            # z katalogu repo
# http://127.0.0.1:5300/cinematic/

node --test tests/cinematic.test.mjs   # graf, stan, dowody, dialogi, audio, zapis, sytuacja, reveal
node tests/cinematic-ui.mjs            # jsdom: pasek sytuacji, atlas, animacja tekstu (wymaga jsdom)
node tests/cinematic-controls.mjs      # arkusz skrótów vs. prawdziwy handler klawiszy (jsdom)
node tests/cinematic-a11y.mjs          # kontrast, inert, pułapka fokusu, poster klipu
node tests/cinematic-credits.mjs       # napisy końcowe, zwiastun, karta zakończenia
node tests/e2e.mjs http://127.0.0.1:5300/   # reszta strony (linki, galerie)
```

Testy `cinematic.test.mjs` nie potrzebują przeglądarki — importują silniki bezpośrednio.
Zmiana nazwy marki jest pilnowana testem (patrz `tests/cinematic.test.mjs`).

## Zasady nazewnictwa w tym projekcie

- **Marka w UI:** `FIVE VOICES` (CAPS) + podtytuł `GRA FILMOWA · INTERACTIVE FILM`.
- **Tytuł dzieła:** *Ulica Pięciu Głosów* — tylko w `<h1>`, dokumentacji i materiałach.
- **Nowe silniki:** `js/engines/<rola>-engine.js` (np. `score-engine.js`, `fmv-engine.js`);
  silnik opisujący ekran bierze stan gry i nic nie zapisuje (wzór: `situation-engine.js`).
- **Nowe sceny:** wyłącznie w `js/data.js` (`world.missions`), z walidacją grafu.
- **Media:** w folderach współdzielonych (`assets/`, `book02/audio/`), nigdy w duplikacie
  `cinematic/assets/`.
- **Adres:** `/04/cinematic/` — nie zmieniamy (URL jest kontraktem).

## Roadmapa multimediów (kolejność wg stosunku efektu do pracy)

1. **Pakiet filmowy** — ✅ gotowy: tryb kinowy (letterbox + mocniejsze ziarno), karty rozdziałów
   przy wejściu w misję, napisy końcowe liczone z zapisu, klipy w scenach tunelu i finału.
   Świadomie poza pakietem: dwa masters (24 MB i 22 MB) oraz materiały robocze (logo sting,
   keyframe cinema) — scena nigdy nie ładuje klipu cięższego niż 8 MB.
2. **ScoreEngine + SFX bus** — 3–4 stem'y muzyki crossfadowane wg napięcia (dowody, relacje, finał),
   stingle wyborów i dowodów, ambience per lokacja, ducking pod narracją.
3. **Trailer Twojego przebiegu** — ✅ gotowy w przeglądarce: montaż z `history` (sceny, które gracz
   faktycznie widział), bez ffmpeg i bez pliku wideo; kończy się prawdziwym zakończeniem i liczbami.
4. **Galeria zakończeń + graf przebiegu** — ✅ gotowa: cztery finały czytane z własnych wyborów finału,
   graf misji z zaznaczoną przebytą drogą, eksport/wgranie zapisu jako plik JSON.
5. **Codex z mostem do CITY REBORN** — „zobacz to miejsce po odbudowie” przy scenach sprzed odbudowy.

## Stan

| Element | Status |
|---|---|
| Graf misji (prolog → archiwum/zajezdnia → szyfr → świt) | gotowy |
| Wybory, dowody, dedukcje, relacje, zakończenia | gotowe |
| Zapis/wczytanie + migracje | gotowe |
| Narracja audio + napisy | częściowo (opt-in, per scena) |
| Pasek sytuacji (miejsce, godzina, pora, napięcie, dowody, cele) | gotowy |
| Dźwięk sceny (tło per akt + dzwonek/stukanie, przełącznik) | gotowy |
| Muzyka dynamiczna (2 warstwy, miks z napięcia, ducking pod lektora) | gotowa |
| Most CITY REBORN w atlasie (archiwum vs rekonstrukcja, 3 warianty) | gotowy |
| Deep linki do atlasu miasta (`?place=`) + kotwice miejsc | gotowe |
| Zdjęcia z archiwum miasta w scenie, karcie miejsca i wskazówce | gotowe |
| Przejście do galerii miasta (`gallery.html#loc=`) ze zdjęcia i z kotwicy | gotowe |
| Atlas: mapa 6 miejsc + karta miejsca + kadry misji | gotowy |
| Animacja tekstu (słowo po słowie, skip, reduced motion) | gotowa |
| Wideo w scenach | 3 sceny + karta końcowa (4 z 8 klipów aktu I; masters 24/22 MB poza pakietem) |
| Tryb kinowy (letterbox, ziarno, przełącznik w ustawieniach) | gotowy |
| Karty rozdziałów przy wejściu w misję | gotowe |
| Napisy końcowe ze statystykami przebiegu | gotowe (liczone z zapisu, bez wymyślonych liczb) |
| Galeria zakończeń (4 finały, archiwum w `localStorage`) | gotowa |
| Graf przebiegu w galerii (misje + przebyte krawędzie) | gotowy |
| Eksport / import zapisu (plik JSON) | gotowe |
| Zwiastun przebiegu (sceny z `history`, bez renderu wideo) | gotowy |
| Kodeks sprawy (głosy, miejsca, tropy, dedukcje + szukanie) | gotowy |
| Dostępność: `inert` tła, pułapka fokusu, powrót fokusu | gotowe |
| Kontrast tekstu ≥ 4,5:1 (test na CSS) | gotowy |
| Poster klipu z kadru + limit 8 MB na scenę | gotowe |
| Arkusz sterowania (klawiatura, dotyk, gesty) w Ustawieniach | gotowy |
| Podpowiedź sterowania na pierwszym ekranie | gotowa |
| Progi gestów wspólne z silnikiem (test na rozjazd) | gotowe |
| Dynamiczna muzyka / SFX | gotowe: tło per akt, stingle, dwuwarstwowa muzyka z miksem |
