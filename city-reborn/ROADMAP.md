# CITY REBORN — ścieżka rozwoju

Ten plik jest **planem**, nie dokumentacją stanu obecnego. Stan opisuje
[`README.md`](README.md), a dane — `data/plates.json` (źródło prawdy) i
`data/catalog.json` (pochodne).

Zasada nadrzędna, wspólna z resztą repo: **system nigdy nie udaje**. Brak modelu →
brak generowania; brak potwierdzonej lokalizacji → `do potwierdzenia`; brak rekordu
archiwalnego → puste pole `sourceUrl`, a nie wymyślony link.

---

## 1. Gdzie jesteśmy (2026-12-09, po Etapie 3)

| Obszar | Stan |
|---|---|
| Rdzeń | `plates.json` → `catalog.json`, CLI (`doctor/ingest/assign/list/prompts/generate/publish/dossier`), mostek lokalny, test e2e (38 asercji) |
| Archiwum | 1 płyta (`warsaw-1945-street-01`), 3/3 warianty, 1 miasto z 3 zdefiniowanych |
| Proweniencja | dossier `data/provenance/<id>.json` + zamrożone prompty `data/prompts/<id>/<wariant>.json`; pobieranie z UI |
| UI | karta = źródło + mikro-podgląd 3 wariantów; detail = slider ORIGINAL/RESTORED, źródło, dossier, prompt |
| Waga | podglądy WebP 320/640/1280 (~200 KB zamiast ~2,7 MB na kafelek) |
| Cache | ten sam hash + wariant + prompt → poprzedni wynik zamiast nowego wywołania modelu |
| Porównania | tryb „oryginał ↔ wariant” **i** „wariant ↔ wariant” (klawisz `C`, dwa selektory stron) |
| Produkty | eksport paczki ZIP (3 warianty + dossier + README) w przeglądarce, bez zależności; strona miasta `miasto/<slug>/` generowana z katalogu; filtr „tylko potwierdzone źródła” |

To, co **blokuje** projekt najbardziej: **jedna płyta**. System jest gotowy, brakuje
kolekcji i potwierdzonych źródeł.

---

## 2. Zasady, których nie łamiemy

1. **Zdjęcie archiwalne jest referencją i podmiotem**, nie materiałem do podmiany.
2. **Lokalizacja bez dokumentu = `inne` / „do potwierdzenia”** — nigdy zgadywanie.
3. **Każdy wynik ma proweniencję**: prompt (zamrożony), model, data, hashe.
4. **Wynik to hipoteza odbudowy**, nie dokumentacja konserwatorska — komunikat w UI,
   w dossier i w API.
5. **Klucze API tylko w zmiennych środowiskowych**, nigdy w repo i nigdy w Pages.
6. **Brak sieci w runtime strony** — obrazy i dane leżą w repo, bez CDN.

---

## 3. Etapy

### Etap 1 — domknięcie pojedynczej płyty ✅ (zrobione 2026-12-09)

- [x] Dossier proweniencji per płyta (`data/provenance/<id>.json`) + `dossier` w katalogu
- [x] Zamrożone prompty per wariant (`data/prompts/<id>/<key>.json`) + pobieranie z UI
- [x] Pola źródła archiwalnego: `sourceUrl`, `sourceArchive`, `sourceCredit`, `sourceLicense` (CLI + API + UI)
- [x] Sekcja „Zdjęcie źródłowe” w panelu meta z uczciwym komunikatem przy braku rekordu
- [x] Podglądy WebP (320/640/1280) + mikro-kafle 3 wariantów na karcie
- [x] `generate --city` / `--all` (batch) z raportem i odpornością na błąd jednego wariantu
- [x] Cache generowania (hash + wariant + prompt), `--force` pomija cache
- [x] Cache-busting podglądów (`?v=` z timestampem katalogu)
- [x] Test e2e rozszerzony do 38 asercji (dossier, thumbs, źródło, cache tag)

### Etap 2 — kolekcja i źródła (następne; bez nowego kodu)

Cel: **6–12 płyt w 3 miastach**, każda z potwierdzonym rekordem archiwalnym.

- [ ] Wybrać źródła o wolnej licencji (NAC, szukajwarchiwach, Wikimedia Commons / Polona)
      i dla każdej płyty zapisać `--source-url`, `--source-archive`, `--source-credit`, `--source-license`
- [ ] Warszawa: Stare Miasto, Śródmieście, Wola (3 płyty)
- [ ] Wrocław: Śródmieście / Ostrów Tumski (2 płyty; `districts` trzeba dopisać)
- [ ] Gdańsk: Główne Miasto / Długie Ogrody (2 płyty)
- [ ] Dla każdej płyty: `ingest` → `generate --variant all` → weryfikacja dossier → PR
- [ ] Zdjęcie z niepewną lokalizacją zostaje `inne` — to też jest wynik

Weryfikacja jednej płyty:

```bash
python3 tools/city_reborn.py ingest ~/zdjecia/pl.jpg \
  --city warsaw --district stare-miasto --date 1945 \
  --title-pl "Warszawa — Plac Zamkowy po 1945" --title-en "Warsaw — Castle Square after 1945" \
  --source-url "https://..." --source-archive NAC --source-credit "NAC, sygn. ..." --source-license PD
python3 tools/city_reborn.py generate warsaw-plac-zamkowy-1945 --variant all
python3 tools/city_reborn.py dossier warsaw-plac-zamkowy-1945
```

### Etap 3 — kolekcja jako produkt ✅ (zrobione 2026-12-09)

- [x] Tryb „wariant ↔ wariant” w detail: przyciski trybu, dwa selektory (lewa/prawa strona), klawisz `C`,
      etykiety pokazują nazwy porównywanych wariantów; brak dwóch gotowych wariantów = tryb niedostępny
- [x] Strona miasta `city-reborn/miasto/<slug>/index.html` — generowana z katalogu przez
      `tools/build_city_pages.py` (płyty, dzielnice, źródła, 3 warianty, linki do dossier i archiwum);
      `--check` w CI; miasto bez płyt nie dostaje strony
- [x] Eksport paczki ZIP w przeglądarce (store-only ZIP bez bibliotek): 3 PNG + dossier JSON + `README.txt`;
      zweryfikowany `unzip`/`zipfile`
- [x] Filtr „tylko potwierdzone źródła” + kropka proweniencji na każdej karcie (zielona = potwierdzone)
- [x] Link „Strony miast ↗” w archiwum i „Strona miasta ↗” w detail (podąża za filtrem miasta)
- [ ] „Ścieżka czasu” przy płycie: 1945 → historical → modern → future jako poziomy pasek *(zostaje w Etapie 3b)*
- [ ] Eksport paczki per miasto (dziś per płyta) *(Etap 3b)*

### Etap 4 — wiarygodność jako funkcja

- [ ] `check --strict`: płyta bez `sourceUrl`/licencji = ostrzeżenie; `sourceUrl` martwy = błąd
      (HEAD request w CI, z allowlistą domen)
- [ ] Walidacja domeny `sourceUrl` przez `tools/check_site.py` (żadnych linków do skanów z niejasną licencją)
- [ ] Historia wariantu (`history[]`): każda regeneracja z modelem i powodem, timeline w UI
- [ ] Podpis dossier: `sha256` pliku dossier w katalogu (już jest `outputSha256` wariantów — dodać dla całości)
- [ ] Porównanie z rekonstrukcją historyczną: link do planu/zdjęcia z epoki, jeśli istnieje w rekordzie

### Etap 5 — produkcyjne skalowanie (dopiero po 10+ płytach)

- [ ] Kolejka generowania (batch asynchroniczny, postęp w UI mostka) zamiast synchronicznego POST
- [ ] Drugi model jako kontrola krzyżowa: te same wejścia, dwa modele, oznaczone różnice
- [ ] `--variant modern --provider openai` + `--provider gemini` → wariant „kontrolny” w dossier
- [ ] Analiza zmian (co doszło: zieleń, tramwaj, elewacja) jako tekstowe `changes[]` w dossier,
      generowane przez model wizji; **zawsze oznaczone jako interpretacja**
- [ ] Publiczne API statyczne: `data/catalog.json` już jest kontraktem — dodać `data/index.json`
      (lista miast/dzielnic/płyt bez wariantów) dla integracji z WARSAW MAP i grą

### Etap 6 — połączenie z ekosystemem WARSAW FIVE

- [ ] Deep-link zwrotny: z płyty CITY REBORN → miejsce w kodeksie FIVE VOICES (dziś most jest jednostronny)
- [ ] `districtKey` w `plates.json` zgodny z `warsaw-map/data/districts.json` (wspólny słownik)
- [ ] Płyty jako warstwa w WARSAW MAP (marker „tu było, tu jest rekonstrukcja”)
- [ ] Sceny gry ze zdjęciem archiwalnym i rekonstrukcją obok siebie (już jest panel mostu — dodać deep-link do płyty)

---

## 4. Kolejność, którą proponuję

1. **Etap 2, cztery płyty warszawskie** — natychmiastowy efekt: archiwum przestaje być demonstracją jednego zdjęcia.
2. ✅ **Etap 3, wariant ↔ wariant, strony miast, paczka ZIP** — kolekcja zaczyna się „czytać”.
3. **Etap 3b, ścieżka czasu + paczka per miasto** — tanie, domyka produkt.
4. **Etap 4, `check --strict`** — zanim dojdzie 10 płyt, żeby jakość nie spadła.
5. **Etap 5/6** — dopiero gdy kolekcja ma ≥ 10 płyt i źródła są potwierdzone.

## 5. Czego świadomie NIE robimy

- Nie podmieniamy zdjęcia archiwalnego na wersję „ładniejszą”.
- Nie zgadujemy dzielnicy, roku ani archiwum na podstawie wyglądu.
- Nie generujemy w przeglądarce — klucz nigdy nie trafia do Pages.
- Nie nazywamy wizualizacji rekonstrukcją konserwatorską.
- Nie dodajemy zewnętrznych bibliotek ani CDN do runtime strony.

---

## 6. Skrócona ściąga developerska

```bash
python3 tools/city_reborn.py doctor            # co jest podłączone
python3 tools/city_reborn.py list              # płyty i pokrycie wariantów
python3 tools/city_reborn.py ingest plik.jpg --city warsaw --district srodmiescie \
  --date 1945 --title-pl "…" --title-en "…" --source-url "https://…" --source-archive NAC
python3 tools/city_reborn.py prompts <id>      # co dokładnie pójdzie do modelu
python3 tools/city_reborn.py generate <id> --variant all
python3 tools/city_reborn.py generate --city warsaw          # batch
python3 tools/city_reborn.py dossier <id>                    # proweniencja na żądanie
python3 tools/city_reborn.py publish                         # katalog + podglądy + dossier
python3 tools/build_city_pages.py                            # strony miast z katalogu
python3 tools/build_city_pages.py --check                    # czy strony są aktualne (CI)
python3 tools/city_reborn_server.py            # mostek: http://127.0.0.1:8765/city-reborn/
node tests/city-reborn.mjs http://127.0.0.1:8765/city-reborn/
```

Uwaga: po zmianie zdjęcia lub wariantu trzeba przebudować podglądy — robi to `publish`
(ImageMagick `convert`; bez niego aplikacja wraca do PNG i nic nie pęka).
