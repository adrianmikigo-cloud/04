# CITY REBORN — AI rekonstrukcja miast z fotografii archiwalnej

Zdjęcie zrujnowanego miasta jest **referencją, nie tematem**. System bierze Twoją
fotografię archiwalną, zapisuje ją jako płytę (kadr, proporcje, hash), a następnie
generuje **trzy warianty odbudowy tego samego miejsca** — z tą samą perspektywą,
osią ulicy, bryłami budynków i punktami orientacyjnymi.

| Wariant | Co pokazuje |
|---|---|
| **A · Historical Restoration** | odbudowa w historycznym kształcie (przedwojenne kamienice, dachy, detal) |
| **B · Modern Restoration** | ten sam układ i charakter, współczesne elewacje, infrastruktura, zieleń |
| **C · Future City** | ta sama siatka ulic, miasto przyszłości: drewno+szkło, zielone tarasy, transport |

Strona: [`city-reborn/`](index.html) · CLI: [`tools/city_reborn.py`](../tools/city_reborn.py) ·
mostek lokalny: [`tools/city_reborn_server.py`](../tools/city_reborn_server.py)

> Wizualizacje AI to **hipotezy odbudowy**, nie dokumentacja konserwatorska. System
> nigdy nie podmienia zdjęcia na materiał stockowy — jeśli nie ma podłączonego modelu,
> generowanie jest **wyłączone** i wypisuje instrukcję konfiguracji.

---

## 1. Jak to działa

```
zdjęcie ──ingest──► city-reborn/source/<miasto>/<dzielnica>/<id>.png
                          │
                          │  (kadr + proporcje + sha256 → data/plates.json)
                          ▼
                   generate  ──►  model obrazu (Gemini / OpenAI / ComfyUI)
                          │        prompt = blok ZACHOWANIA + styl wariantu
                          ▼
        city-reborn/restored/<id>/{historical,modern,future}.png
                          │
                      publish ──► data/catalog.json  ──►  aplikacja (galeria,
                                  porównanie ORIGINAL/RESTORED, pobieranie)
```

`data/plates.json` jest **źródłem prawdy** (kuratorowane tytuły, miasto, dzielnica,
proweniencja). `data/catalog.json` jest plikiem pochodnym: wymiary, hashe, liczniki —
to jego ładuje strona.

## 2. Pierwsza płyta w repozytorium

`warsaw-1945-street-01` — zdjęcie dostarczone przez użytkownika. Trzy warianty
zostały wygenerowane **z tego zdjęcia jako referencji** i leżą w
`restored/warsaw-1945-street-01/`. Proweniencja (prompt, data, model) jest zapisana
przy każdym pliku, więc wynik można odtworzyć:

```bash
python3 tools/city_reborn.py prompts warsaw-1945-street-01   # dokładne prompty
python3 tools/city_reborn.py generate warsaw-1945-street-01 --variant all --force
```

Dzielnica nie jest zgadywana — płyta ma `district: inne` i notkę „do potwierdzenia”.
Przypisanie robi się jednym poleceniem albo z panelu w aplikacji:

```bash
python3 tools/city_reborn.py assign warsaw-1945-street-01 --district srodmiescie
```

## 3. Podłączenie modelu generowania (wymagane do `generate`)

Bez klucza system **nie generuje** i kończy się kodem 3 z instrukcją. Wybierz jednego
dostawcę — klucze trzymamy wyłącznie w zmiennych środowiskowych, nigdy w repo.

```bash
# A) Google Gemini — domyślnie gemini-2.5-flash-image (najlepsza wierność zdjęciom archiwalnym)
export GEMINI_API_KEY="..."                       # https://aistudio.google.com/apikey
export CITY_REBORN_GEMINI_MODEL="gemini-2.5-flash-image"    # opcjonalnie

# B) OpenAI — gpt-image-1 (image edit z input_fidelity=high)
export OPENAI_API_KEY="..."                       # https://platform.openai.com/api-keys
export CITY_REBORN_OPENAI_MODEL="gpt-image-1"

# C) lokalny ComfyUI (img2img; workflow w formacie API z placeholderami)
export CITY_REBORN_COMFY_URL="http://127.0.0.1:8188"
export CITY_REBORN_COMFY_WORKFLOW="/path/to/workflow_api.json"   # {{PROMPT}} i {{IMAGE}}
```

Opcjonalne: `CITY_REBORN_PROVIDER=gemini|openai|comfyui` (domyślnie: pierwszy
skonfigurowany), `CITY_REBORN_TIMEOUT=180` (sekundy).

Sprawdzenie konfiguracji:

```bash
python3 tools/city_reborn.py doctor
python3 tools/city_reborn.py generate warsaw-1945-street-01 --variant future
```

## 4. Praca z własnymi zdjęciami

```bash
# 1. wrzuć zdjęcie (kopiuje się do archiwum; proporcje i hash liczone automatycznie)
python3 tools/city_reborn.py ingest ~/zdjecia/1945-ulica.jpg \
  --city warsaw --district srodmiescie --date 1945 \
  --title-pl "Warszawa — ulica przy placu" --title-en "Warsaw — street by the square" \
  --horizon 0.5 --vanishing 0.52          # opcjonalny „lock perspektywy” do promptu

# 2. zobacz, co dokładnie poleci do modelu
python3 tools/city_reborn.py prompts warsaw-1945-ulica

# 3. wygeneruj warianty (--force nadpisuje istniejące)
python3 tools/city_reborn.py generate warsaw-1945-ulica --variant all

# 4. odśwież katalog dla strony
python3 tools/city_reborn.py publish
```

Nowe miasto/dzielnicę dopisuje się do `data/plates.json` w sekcjach `cities` /
`districts` (slug → nazwa PL/EN).

## 5. Mostek lokalny (pełny system w przeglądarce)

GitHub Pages jest statyczny — nie może trzymać klucza API. Do pracy z wgrywaniem
i generowaniem w UI służy mostek:

```bash
export GEMINI_API_KEY="..."
python3 tools/city_reborn_server.py            # http://127.0.0.1:8765/city-reborn/
```

Aplikacja sama wykrywa mostek (`GET /api/health`) i przełącza się z trybu
„archiwum” na pełny: wgrywanie zdjęć, przypisywanie miasta/dzielnicy, generowanie
pojedynczych wariantów i „3 warianty od razu”. Endpointy:

| Metoda | Ścieżka | Do czego |
|---|---|---|
| GET | `/api/health` | dostawcy, liczba płyt, gotowe warianty |
| GET | `/api/catalog` | świeżo opublikowany katalog |
| POST | `/api/ingest` | multipart: `file`, `city`, `district`, `date`, `titlePl/En`, `horizon`, `vanishing` |
| POST | `/api/assign` | `{plate, city, district, districtNote}` |
| POST | `/api/generate` | `{plate, variant}` → generuje i publikuje |
| POST | `/api/publish` | przebudowa `catalog.json` |

W trybie statycznym (Pages) aplikacja pokazuje dokładne polecenie CLI dla wybranego
pliku — nic nie udaje, że wysłało plik na serwer.

## 6. Publikacja na GitHub Pages

PNG-i z tego folderu są nowe, a `tools/build_pages_artifact.py` publikuje tylko te
wymienione w `tools/pages-keep-png.txt`. Dlatego `publish` **automatycznie dopisuje**
wszystkie PNG-i CITY REBORN do oznaczonej sekcji tej listy, a workflow
`.github/workflows/pages.yml` uruchamia `publish` przed budową artefaktu. Bez tego
galeria na stronie miałaby puste obrazy.

## 7. Testy

```bash
python3 -m http.server 5300                                   # z katalogu repo
node tests/city-reborn.mjs http://127.0.0.1:5300/city-reborn/  # tryb archiwum
node tests/city-reborn.mjs http://127.0.0.1:8765/city-reborn/  # z mostkiem
```

Test sprawdza integralność katalogu (3 warianty na płytę, wymiary, sha256),
dostępność każdego pliku (HEAD), siatkę, porównanie ORIGINAL/RESTORED, przełączanie
wariantów (klik i klawisze 1–3), pobieranie, filtry, zmianę języka i to, czy tryb
pracy (archiwum / mostek / brak klucza) jest poprawnie komunikowany.

## 8. Ograniczenia — czytaj przed użyciem

- Model nie odtwarza oryginału co do piksela: utrzymuje kadr, oś, bryły i punkty
  orientacyjne, ale detale (ludzie, szyldy) interpretuje.
- „Perspektywa” jest liczona z proporcji zdjęcia; linia horyzontu i punkt zbiegu to
  **opcjonalne prowadnice**, które dopisują się do promptu — nie ma tu detekcji
  geometrii z obrazu.
- Nie przypisujemy dzielnic automatycznie: przypisanie jest jawne (CLI/UI), bo
  fałszywa lokalizacja to gorszy błąd niż „do potwierdzenia”.
- Warianty to wizje odbudowy, nie rekomendacja konserwatorska.
