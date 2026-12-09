# WARSAW MAP — interaktywny atlas Warszawy

Mapa Warszawy jako fundament produkcji multimedialnej: miejsca, sceny, postacie, trasy
i kadry w jednej bazie danych. Aplikacja statyczna — działa na GitHub Pages bez build stepu.

**Na żywo:** <https://adrianmikigo-cloud.github.io/04/warsaw-map/>

---

## Co jest w środku

- **Mapa bez klucza API** — domyślny podkład to zdjęcia lotnicze **Esri World Imagery**
  (Maxar / Earthstar Geographics): publiczne kafelki, zero kluczy. Na zdjęciach leżą
  kontury 18 dzielnic z repo (`data/warszawa-dzielnice.geojson`, 79 KB) i etykiety.
  Gdy zdjęcia nie odpowiadają, podkład sam przechodzi na CARTO → OSM → **wektor**
  (granice dzielnic + Wisła), który działa całkowicie bez sieci.
  Przełącznik **Satelita / Wektor / Noc / Relief / Arcane / Oil / Retro** jest w rogu mapy.
  Osobny **Oil Toon** to kreskówkowa kolorystyka zdjęć Oil: filtr bez rozmywania
  detali, nie automatyczna zamiana mapy w rysunek.
  Dostępne są też osobne warianty Relief: **Arcane, Oil, Noir, Miedź, Ocean i Pastel**.
  To filtry kolorów na tym samym cieniowanym podkładzie Esri; nie zastępują oryginalnych widoków.
  Relief to cieniowana mapa topograficzna Esri. Noc i Arcane używają tej samej
  stylizacji Arcane na ciemnych kafelkach CARTO, Oil to filtr na zdjęciach Esri,
  a Retro stylizuje współczesną mapę CARTO na stary papier — nie jest mapą historyczną.
  Wszystkie są płaskie: nie ma tu budynków 3D ani
  możliwości pochylenia kamery. Przycisk ◐ wyłącza standardowy kolor kinowy;
  stylizacje Noc, Arcane, Oil, Oil Toon, Retro i warianty Relief pozostają aktywne do zmiany podkładu.
- **Oznaczenia** — przycisk na głównej mapie ukrywa lub przywraca granice i nazwy
  dzielnic, lokalizacje, znaczniki przystanków i linie tras. Wybór jest zapamiętany
  w przeglądarce, a dane tras nie są usuwane. Napisy i elementy wbudowane w kafelki
  zewnętrznego podkładu pozostają widoczne. Bez oznaczeń podkład Wektor będzie pusty,
  ponieważ jego geometria pochodzi z nakładek atlasu. Cinematic Tour ma osobną mapę.
- **Powolny zjazd** — na karcie miejsca przycisk uruchamia 16-sekundowe zbliżenie
  od szerokiego ujęcia do maksymalnego dostępnego zoomu. Przycisk ■, Escape lub
  interakcja z mapą zatrzymuje ruch; ustawienie ograniczenia ruchu pomija animację.
  To zoom mapy 2D, nie lot kamery 3D ani ujęcie z poziomu ulicy.
- **Karty miejsc** — adres, współrzędne GPS, dzielnica, opis, historia, architektura,
  powiązane miejsca, sceny produkcyjne. Przycisk **Pełny ekran** otwiera prezentację.
- **Trasy** — 5 tras (Trakt królewski, Praga i Wisła, Śladami mapy, Nad Wisłą, Praga: świat bohaterów) z przystankami,
  czasem postoju i opisem ruchu kamery. Selektor trasy w narzędziach mapy działa
  w każdym układzie, nie tylko w panelu sterowania.
- **Świat gry i księga** (`world.html`) — GAME WORLD: 5 misji FIVE VOICES i 6 miejsc gry
  podpiętych do atlasu (link `?place=<id>`), plus 42 rozkładówki interaktywnej księgi.
- **Panel produkcji** (`production.html`) — 112 kadrów KEYFRAME, 29 scen i 5 postaci
  powiązanych z miejscami; filtry (z miejscem / bez miejsca / bez mastera), wyszukiwarka
  i przypisywanie kadru do miejsca zapisywane w nakładce.
- **Panel administracyjny** (`admin.html`) — edycja 56 miejsc bez backendu: nakładka w
  `localStorage` (`warsaw-map.edits.v1`) stosowana od razu przez atlas, walidacja tym samym
  kontraktem, cofnięcie zmian, eksport/import JSON i zmiana kolejności miejsc.
- **CINEMATIC TOUR** — pełnoekranowy przejazd po trasie: kamera leci do kolejnych
  przystanków, napisy zmieniają się automatycznie, można pauzować i ręcznie przechodzić.
- **8 układów i 8 motywów** — przełączniki w pasku górnym, zapamiętywane w przeglądarce.
- **Zwijana lista miejsc** — na małych ekranach lista nie zasłania mapy; przycisk ✕ zwija,
  ☰ w narzędziach mapy przywraca.
- **Centrum multimediów** (`gallery.html`) — **218 plików** w 8 kategoriach: zdjęcia Warszawy,
  kadry, ujęcia, postacie, filmy, zwiastuny, loga i rekonstrukcje. Osiem trybów prezentacji
  (masonry, siatka, 4 i 5 kolumn, taśma filmowa, suwak, magazyn edytorialny, portfolio filmowe),
  lightbox ze zdjęciami i wideo, filtry, wyszukiwarka i linki „otwórz miejsce na mapie".

### Co jest celowo poza zakresem tej wersji

Edytor scen (Faza 3) i pełna galeria multimedialna (Faza 8). Panel administracyjny
(`admin.html`) jest gotowy — patrz niżej.
Karty pokazują prawdziwy stan danych — jeśli miejsce nie ma zdjęcia, widać glif kategorii,
a nie atrapę.

---

## Struktura

```
warsaw-map/
├─ index.html              aplikacja (jeden DOM, 8 układów)
├─ css/tokens.css          8 motywów kolorystycznych (zmienne CSS)
├─ css/app.css             komponenty + 8 układów
├─ js/store.js             dane, walidacja, wyszukiwanie, preferencje
├─ js/map.js               Leaflet: kafelki, fallback, markery, trasy
├─ js/app.js               UI: filtry, karta, prezentacja, tour, przełączniki
├─ data/locations.json     56 miejsc + 12 kategorii
├─ data/districts.json     18 dzielnic
├─ data/routes.json        5 tras
├─ data/schema.json        kontrakt danych (JSON Schema)
├─ data/media.json         218 multimediów (generowany: tools/build_warsaw_media.py)
├─ gallery.html            centrum multimediów (8 trybów prezentacji)
├─ css/gallery.css         tryby prezentacji + lightbox
└─ assets/vendor/leaflet/  Leaflet 1.9.4 (lokalnie)
```

Szczegóły architektury: [`ARCHITECTURE.md`](ARCHITECTURE.md).

---

## Uruchomienie

Nie wymaga instalacji ani builda:

```bash
python3 -m http.server 8080
# otwórz http://localhost:8080/warsaw-map/
# galeria: http://localhost:8080/warsaw-map/gallery.html
```

(Można też otworzyć plik bezpośrednio, ale przeglądarki blokują wtedy `fetch` dla JSON —
dlatego lokalnie lepszy jest serwer.)

---

## Publikacja

Aplikacja publikuje się razem z całym repozytorium przez `.github/workflows/pages.yml`
(push na `main` → deploy). Nowy katalog jest serwowany jako `warsaw-map/`, więc link
to `https://adrianmikigo-cloud.github.io/04/warsaw-map/`.

Kontrola przed publikacją:

```bash
python3 tools/build_warsaw_media.py   # indeks multimediów (po dodaniu plików)
python3 tools/check_warsaw_map.py     # kontrakt danych, media, 8×8 stylów
python3 tools/check_site.py           # spójność całej strony
```

Oba są uruchamiane w CI. `check_warsaw_map.py` zwraca exit 1 przy błędach i zatrzymuje deploy.

---

## Edycja danych

Wszystko edytuje się w `data/*.json`; kontrakt opisuje `data/schema.json`.

```bash
# dodaj miejsce → sprawdź
python3 tools/check_warsaw_map.py
```

Zasady, których pilnuje skrypt:

- `related` i `locationId` muszą wskazywać na istniejące rekordy,
- `district` musi istnieć w `districts.json` (osiedla jak Powiśle czy Muranów to
  `neighborhood_pl`, nie dzielnica),
- `image` musi istnieć na dysku (albo być `null`),
- współrzędne muszą mieścić się w obwiedni Warszawy.

---

## Testy

Testy używają jsdom i zaślepki Leaflet (jsdom nie ma silnika layoutu), więc sprawdzają
dane, panele, filtry i nawigację — nie renderowanie kafelków mapy.

```bash
npm i jsdom                     # tylko lokalnie, nie jest w repo
node tests/warsaw-map.mjs       # mapa, karty, trasy, układy, tour (zaślepka Leaflet)
node tests/warsaw-map-real.mjs  # PRAWDZIWY Leaflet — łapie błędy inicjalizacji mapy
node tests/gallery.mjs          # 218 plików, 8 trybów, lightbox, filtry
```

Test z prawdziwym Leafletem jest ważny: zaślepka nie widzi błędów typu „warstwa dodana
przed utworzeniem mapy”, a taki błąd potrafi zostawić cały ekran pusty.

## Deep link do miejsca

`warsaw-map/?place=<id>` (albo `warsaw-map/#<id>`) otwiera od razu kartę miejsca —
na przykład [`?place=pkin`](https://adrianmikigo-cloud.github.io/04/warsaw-map/?place=pkin).
Korzysta z tego gra FIVE VOICES: każde miejsce w jej atlasie linkuje tutaj
(`id` pochodzi z `data/locations.json`). Nieznany identyfikator jest ignorowany —
mapa otwiera się normalnie.

## Rekonstrukcje CITY REBORN

Płyty CITY REBORN, które deklarują `mapPlace` (`city-reborn/data/plates.json`),
pojawiają się w karcie tego miejsca jako sekcja **„Tu było, tu jest
rekonstrukcja”**: zdjęcie źródłowe obok trzech wariantów AI, z jawnym
„hipoteza, nie dokumentacja” i linkiem do pełnego dossier. Kotwica pochodzi
z publicznego kontraktu `city-reborn/data/index.json` — nie z domysłu. Płyta bez
`mapPlace` nie pojawi się w żadnej karcie, bo nie ma dokumentu, który wiąże
fotografię z tym adresem. W galerii i pasku multimediów rekonstrukcje mają
stałą etykietę `AI`.

## Klawiatura

| Klawisz | Działanie |
|---|---|
| `/` | fokus na wyszukiwarkę |
| `↑` / `↓` | nawigacja w wynikach wyszukiwania |
| `Enter` | otwórz zaznaczone / pierwsze trafienie |
| `T` | uruchom CINEMATIC TOUR (pierwsza trasa) |
| `Esc` | zamknij kartę, prezentację lub tour |

---

## Rozwój

W karcie miejsca można przygotować i skopiować szkic promptu Flow / Veo; dla wybranej trasy używany jest opis kamery przystanku, o ile miejsce do niej należy. Generowanie klipu i załączenie obrazu odbywają się ręcznie poza atlasem. Kontekst historyczny na karcie prowadzi do CITY REBORN; obecny podkład nie jest mapą historyczną. Dalsze etapy opisano w [`ARCHITECTURE.md §8`](ARCHITECTURE.md).
Gotowe moduły: [`production.html`](production.html) (Faza 3), [`world.html`](world.html)
(Faza 6), [`admin.html`](admin.html) (Faza 7).

Licencja mapy: zdjęcia lotnicze © Esri, Maxar, Earthstar Geographics, GIS User Community;
kafelki alternatywne © OpenStreetMap contributors, © CARTO — atrybucja widoczna w rogu mapy.
Wszystkie źródła są publiczne i nie wymagają klucza API.

### Udostępnianie i GPX

Przycisk „Udostępnij” na karcie miejsca otwiera systemowy dialog lub kopiuje bezpośredni link; bez dostępu do schowka można skopiować zaznaczony adres ręcznie. Po wybraniu trasy przycisk GPX pobiera jej przystanki jako trasę GPX. Są to punkty atlasu, **nie wyznaczona droga**: część lokalizacji jest orientacyjna albo fikcyjna. Nie traktuj ich jako dokładnych celów nawigacji.

### Moja trasa

W karcie miejsca wybierz „Dodaj do mojej trasy”, a następnie otwórz „Moja trasa” w narzędziach mapy. Możesz zmieniać kolejność, usuwać przystanki, pokazać je na mapie lub wyeksportować co najmniej dwa punkty do GPX. Lista jest przechowywana lokalnie w przeglądarce, nie synchronizuje się między urządzeniami. Połączenia są liniami prostymi, nie pieszą nawigacją.

W panelu własnej trasy przycisk „Udostępnij” tworzy link do przystanków w ich kolejności (min. 2). Odbiorca widzi podgląd i może go odrzucić albo świadomie zastąpić trasę zapisaną lokalnie; nieznane i powtórzone identyfikatory są odrzucane. Link zawiera identyfikatory miejsc, a nie dane osobowe ani edycje z panelu admina.

Audyt źródeł i punktów dziewięciu nowych miejsc: [`AUDIT_MIEJSC.md`](AUDIT_MIEJSC.md). Pozostałe miejsca nie zostały w nim zweryfikowane.

### Filtry danych

W panelu listy miejsc rozwiń „Dokładność i zdjęcia”, aby zawęzić listę i mapę według oznaczenia lokalizacji oraz obecności obrazu karty. Filtry łączą się z dzielnicą, kategoriami i przełącznikiem fikcji; przycisk „Wyczyść filtry” przywraca całość. Oznaczenie dokładności jest deklaracją w danych, nie potwierdzeniem audytu, a obraz może być ilustracją. Panel listy jest dostępny w układach MAP, MIN i 3D (oraz MGZ na większym ekranie).

### Biblioteka własnych tras

W panelu „Moja trasa” rozwiń „Biblioteka tras” i zapisz bieżącą trasę pod unikalną nazwą. Można przechowywać do 30 kopii. Wczytanie po potwierdzeniu zastępuje bieżący szkic; późniejsza edycja szkicu nie zmienia kopii w bibliotece. Usunięcie kopii wymaga potwierdzenia. Biblioteka i szkic są wyłącznie w tej przeglądarce: wyczyszczenie danych przeglądarki może je usunąć; nie synchronizują się między urządzeniami.

Nazwę zapisanej kopii można zmienić. Przycisk „Aktualizuj” zastępuje jej przystanki bieżącym szkicem po potwierdzeniu; nie zmienia innych kopii.

### Cinematic Tour własnej trasy

Po dodaniu co najmniej dwóch miejsc w panelu „Moja trasa” wybierz „Cinematic Tour”. Prezentacja odtwarza kopię bieżącej kolejności, pokazuje opis i oznacza miejsca fikcyjne lub orientacyjne. Dostępne są przyciski pauzy, następnego i poprzedniego przystanku oraz Escape. To prezentacja mapy, nie nawigacja piesza ani gotowy film.

### Trasy tematyczne

„Nad Wisłą: dwa brzegi” i „Praga: świat bohaterów” to wirtualne prezentacje punktów atlasu. Ich opisy wyświetlają się po wybraniu trasy na mapie; dostępne są także w CINEMATIC TOUR. Trasa praska miesza miejsca rzeczywiste i fikcyjne, które są oznaczone na przystankach. Linie nie są wyznaczoną drogą, a czas w danych ma charakter orientacyjny.

Na karcie miejsca sekcja „Trasy z tym miejscem” pokazuje gotowe trasy atlasu, numer przystanku oraz informację, czy trasa zawiera fikcję. Można pokazać trasę na mapie albo uruchomić Cinematic Tour. Własne trasy zapisane w przeglądarce nie są tu wyliczane.

Po wybraniu gotowej trasy panel na mapie pokazuje uporządkowaną listę przystanków z oznaczeniami fikcji i lokalizacji przybliżonych. Kliknięcie otwiera kartę, gdzie można przejść do sąsiednich przystanków. Zamknięty panel da się przywrócić przyciskiem „Pokaż przystanki wybranej trasy”.

Po wyświetleniu własnej trasy na mapie ten sam panel pokazuje także jej przystanki; zmiana kolejności w konstruktorze aktualizuje listę. Przycisk Cinematic Tour na mapie odtwarza aktualnie wyświetlaną własną trasę.
