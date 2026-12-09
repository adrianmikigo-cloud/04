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
| A | tylko `.gitignore` + guard (stan obecny) | 1,5 GB, ale już nie rośnie | zero |
| B | cięcie samych `*_silent.mp4` | ~1,4 GB | manifest `video-manifest.json` do regeneracji |
| C | pełne cięcie + Release + poprawa odnośników | **700 MB** | przepisanie historii, force-push, znikające URL-e |
| D | zostawić jak jest, pilnować tylko nowych plików | 1,5 GB | repo dalej ciężkie dla klonujących |
