# Waga repozytorium

`.git` waży **1,5 GB**, a drzewo plików w `HEAD` ~1,9 GB. To za dużo na portfolio:
klonowanie boli, GitHub ostrzega powyżej 1 GB, a każdy nowy render mnoży problem.

## Pomiar (nie szacunek)

Policzone na `git ls-tree -r -l HEAD` i przez `git filter-repo` na kopii w `/tmp`:

| Katalog / pliki | Rozmiar w HEAD | Czy strona tego używa |
| --- | --- | --- |
| `assets/img/` — masters PNG | 606 MB | **tak** — `assets/js/site.js`, `catalog.html`, `assets/data/shots.json` |
| `assets/media/` — klipy aktu I + montaż | 534 MB | tak — `cinematic/js/data.js`, `video.html` |
| `ANIMATION_TEST/**/05_RENDER/` | ~330 MB | tak — podstrony `ANIMATION_TEST/*/index.html` i `assets/data/video-manifest.json` |
| `wallpapers_arcane_oil/` — PNG | ~120 MB | tak — `index.html`, `podglad-galezi.html`, `wallpapers_arcane_oil/index.html` |
| `assets/studio/` | 52 MB | tak — `studio/js/app.js`, `flow/index.html` |
| `*_silent.mp4` (5 plików) | 105 MB | tak — `assets/data/video-manifest.json` (`silentSrc`) |

Wniosek, który trzeba powiedzieć wprost: **prawie nic nie jest martwe.** To nie śmieci z
buildów, tylko materiał, na który linkują podstrony. Dlatego „po prostu usunąć" nie jest
opcją — każdy cięcie oznacza albo wystawienie plików jako Release, albo przegenerowanie
manifestów (`tools/build_media.py`) i przepisanie odnośników.

## 4b: masters → webp (zrobione)

Strona nie ładuje już ani jednego PNG-a z `assets/img/` (606 MB). Wszystkie odnośniki
wskazują na `assets/img-webp/` (31 MB):

| Miara | Przed | Po |
| --- | --- | --- |
| Pliki w indeksie | 3337 | **3094** |
| Drzewo w indeksie | 1828,8 MB | **1222,5 MB** |
| Referencje do masters w kodzie strony | 1152 | **0** |
| Test `tests/site-assets.mjs` | — | 10 asercji |

Co podmieniono: 1122 statyczne ścieżki w 14 plikach (`image-manifest.json`, `shots.json`,
`index.html`, `catalog.html`, `book*/`, `story-studio/`, `keyframes/`, `podglad-galezi.html`,
`assets/data/*.json`, `assets/studio/studio-index.json`) oraz **cztery dynamiczne bazy**:

- `assets/js/site.js` — `const IMG` wskazuje `assets/img-webp/`, fallback `src` buduje `.webp`
- `assets/js/catalog.js` — `imgPaths()` zwraca webp jako `src` i `display`
- `story-studio/js/data/seed.js` — helper `img()` przepisuje `.png` → `.webp`
- `anim/demo/index.html` — baza `P` i wszystkie PLATE'y

Masters zniknęły z indeksu (`git rm -r --cached assets/img`), zostały w historii i **na dysku**
— narzędzia (`tools/fit_frame.py`) dalej piszą do tego folderu. `.gitignore` trzyma je poza repo.

### Masters: Release `masters-v1`

Tag **`masters-v1`** istnieje z opisem i instrukcją. **Plik trzeba wgrać ręcznie** —
środowisko, w którym powstał ten commit, nie ma dostępu do `uploads.github.com` (upload
zrywa się na EOF), więc `gh release upload` z sandboxa nie zadziała:

```bash
cd assets && zip -qr ../img-masters.zip img && cd ..
gh release upload masters-v1 ../img-masters.zip
# albo: GitHub → Releases → masters-v1 → Attach binaries → przeciągnij plik
```

Nic nie przepada, dopóki Release nie ma pliku: masters są w historii git, w commitach
sprzed `git rm --cached`.

Test `tests/site-assets.mjs` (w CI) pilnuje, że **żadna** strona, skrypt ani manifest nie
poprosi o masters, że każdy wskazany webp istnieje, oraz że masters nie są w indeksie.

## 4c: wallpaper masters (zrobione) i rendery (zablokowane)

**Wallpapery.** Galeria pokazuje i oferuje do pobrania JPG 1920×1080 z
`assets/media/wallpapers/` (53 MB, 124 pliki). PNG masters 3840×2160 (114 MB, 12 plików) nie
były ładowane przez żadną stronę — tylko opisane w tekście. Wyszły z drzewa:

| Miara | Przed 4c | Po 4c |
| --- | --- | --- |
| Pliki w indeksie | 3094 | **3081** |
| Drzewo w indeksie | 1222,5 MB | **1109,0 MB** |
| Tracked PNG masters | 12 | **0** |

Tekst strony i chip mówią teraz „w Release `wallpapers-v1`”, a nie „w repozytorium”.
`tests/site-assets.mjs` dostał trzy asercje: żadna strona nie ładuje PNG masters, żaden PNG
nie jest w indeksie, podglądy JPG nadal leżą na miejscu.

**Rendery `ANIMATION_TEST` (330 MB) — nie w tej sesji.** Dwie przeszkody, obie twarde:

1. **Nie ma czym transkodować.** `ffmpeg`/`ffprobe` nie są w środowisku, więc nie zrobimy
   mniejszych wersji H.264/H.265 ani plakatów z klatek.
2. **Nie ma jak wgrać archiwum.** `uploads.github.com` jest poza listą dozwolonych hostów —
   `gh release upload` zrywa się na EOF (sprawdzone na `masters-v1`). Repozytorium nie może
   oddać 330 MB bez miejsca, w którym mogłoby je położyć.

Dlatego rendery zostają, ale są już zamknięte dla nowych plików: `.gitignore` blokuje
`ANIMATION_TEST/**/05_RENDER/`. Gdy będziesz miał dostęp do uploadu, całość to:

```bash
cd ANIMATION_TEST && zip -qr ../animation-test-05_render.zip */05_RENDER 05_RENDER
gh release create renders-v1 ../animation-test-05_render.zip \
  --title "ANIMATION_TEST renders (330 MB)" --notes "Rendery robocze 1080p24. Strona ich nie potrzebuje."

git rm -r --cached ANIMATION_TEST/*/05_RENDER ANIMATION_TEST/05_RENDER
# potem: poprawić <video> w ANIMATION_TEST/*/index.html na linki do Release
```

Kolejność jest ważna: najpierw Release, potem usuwanie — inaczej podstrony zostają z
<video> bez pliku.

## Co już zrobione (bezpieczne, addytywne)

- `.gitignore` blokuje **nowe** rendery: `ANIMATION_TEST/**/05_RENDER/`, `**/*_silent.mp4`.
  Repozytorium przestaje puchnąć od dziś.
- `tools/check_repo_weight.mjs` — guard w CI: build pada, jeśli do repo trafi plik > 40 MB
  (dziś największy ma 33,3 MB). Próg się obniża, nigdy podnosi.
- `docs/REPO_WEIGHT.md` — ten dokument, żeby decyzja nie zależała od pamięci.

## Ile da się urwać (zmierzone na kopii)

Scenariusz „wszystko, co nie jest potrzebne do działania strony": rendery `05_RENDER`,
warianty `*_silent`, `wallpapers_arcane_oil`, masters `assets/img`, `assets/studio`.

```
1,5 GB  →  700 MB   (git filter-repo, 7 sekund, kopia w /tmp)
```

To 53% mniej, ale wymaga **przepisania historii** i wcześniejszego wystawienia tych plików
jako Release + poprawienia odnośników w `index.html`, `video.html`, `catalog.html` i
manifestach. To projekt na 1–2 sesje, nie na jedną komendę.

## Plan przepisania (wymaga zgody — jest destrukcyjny)

```bash
git tag checkpoint-before-slim          # punkt powrotu
git clone --mirror . /tmp/04-backup.git # pełna kopia poza repo
pip install git-filter-repo

git filter-repo \
  --path-glob 'ANIMATION_TEST/*/05_RENDER/*' \
  --path-glob 'ANIMATION_TEST/05_RENDER/*' \
  --path-glob '*/*_silent.mp4' \
  --path wallpapers_arcane_oil \
  --path assets/img \
  --path assets/studio \
  --invert-paths

git count-objects -vH
git push --force origin main
```

Konsekwencje, które trzeba przyjąć świadomie:

- **wszystkie hashe commitów się zmieniają** — gałęzie i PR-y trzeba odtworzyć,
- `main` wymaga `push --force`, Pages przebuduje się od zera,
- pliki usunięte z historii **przestają być publikowane** pod swoimi URL-ami —
  dlatego najpierw Release, potem przepisanie odnośników, na końcu historia,
- kopia `--mirror` w `/tmp` i tag `checkpoint-before-slim` to jedyny sensowny sposób cofnięcia.

## Czego nie ruszamy nigdy

`assets/media/acts/` (gra ich używa), `assets/img-webp/` (to ładuje strona), `book02/audio/`
(narracja misji, potrzebna offline), `cinematic/fonts/` (432 kB, wchodzi do cache).

## Opcje

| # | Wariant | Wynik | Ryzyko |
| --- | --- | --- | --- |
| A | `.gitignore` + guard | drzewo nie rośnie | zero |
| **4b** | **masters → webp + Release** (zrobione) | drzewo 1828 → **1222 MB**, checkout lżejszy o 606 MB | masters trzeba wystawić jako Release |
| **4c** | **wallpaper masters** (zrobione) + rendery `ANIMATION_TEST` (zablokowane: brak ffmpeg i uploadu) | drzewo 1222 → **1109 MB** | rendery: Release z Twojej maszyny |
| C | przepisanie historii (`git filter-repo`) | `.git` 1,5 GB → **700 MB** | force-push, nowe hashe, znikające URL-e |

## Budżet publikacji (Pages)

Artefakt Pages to nie całe repo: `tools/build_pages_artifact.py` kopiuje tylko to, co strona
serwuje, pomija nieużywane mastery PNG i warianty `_silent.mp4`, a od teraz **publikuje raz
pliki bajtowo identyczne**. Ten sam render leżał w `ANIMATION_TEST/…/05_RENDER/` i w
`assets/media/acts/`, a mostek na moście — w korzeniu i w `flow/`.

- kanoniczna zostaje kopia w `assets/`, a każde odwołanie (względne i bezwzględne) w HTML,
  JSON, JS i CSS jest przepisywane na nią; jeśli po przepisaniu zostałoby martwe odwołanie,
  build kończy się błędem, zamiast wypuścić 404
- efekt: **58 MiB mniej**, drzewo publikacji 927 MB → **920 MB z 1024 MB** (90%)
- budżet jest teraz twardy: przekroczenie 1 GiB przerywa build, 95% daje ostrzeżenie

Dedupe działa tylko na artefakcie. Repo nadal trzyma oba pliki — świadomie: dokumentacja
`ANIMATION_TEST` opisuje ścieżki w swoim katalogu, a porządkowanie repo to osobna decyzja.
