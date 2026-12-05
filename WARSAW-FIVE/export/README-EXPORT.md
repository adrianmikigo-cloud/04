# Warsaw Five — samodzielna paczka do nowego repo

Ten folder zawiera **kompletny projekt w oryginalnej jakości**, gotowy do wrzucenia
jako osobne repozytorium. Nic nie zostało przekompresowane ani pomniejszone.

## Co jest w środku

Archiwum `warsaw-five-standalone.tar.gz` (**236 MB**) jest pocięte na 6 części
po 45 MB, bo pojedynczy plik tej wielkości jest niewygodny do pobrania:

| Plik | Rozmiar |
|---|---|
| `warsaw-five-standalone.tar.gz.part-aa` | 45 MB |
| `warsaw-five-standalone.tar.gz.part-ab` | 45 MB |
| `warsaw-five-standalone.tar.gz.part-ac` | 45 MB |
| `warsaw-five-standalone.tar.gz.part-ad` | 45 MB |
| `warsaw-five-standalone.tar.gz.part-ae` | 45 MB |
| `warsaw-five-standalone.tar.gz.part-af` | 11 MB |

SHA-256 całości zaczyna się od `addb6dbe72fcb839` — po sklejeniu możesz to sprawdzić.

### Sklejenie (Linux / macOS)

```bash
cat warsaw-five-standalone.tar.gz.part-* > warsaw-five.tar.gz
tar xzf warsaw-five.tar.gz
```

### Wersja jednoplikowa

Jeśli wolisz jeden plik zamiast sześciu części, w repozytorium jest też
`WARSAW-FIVE/export/warsaw-five-standalone.tar.gz` — identyczne archiwum.

## Co jest w środku projektu

```
.
├── index.html
├── assets/
│   ├── img/          # 98 obrazów, 214 MB — ORYGINAŁY w pełnej jakości
│   ├── img-webp/     # 12 MB  — pochodne WebP (do serwowania)
│   ├── thumbs/       # 11 MB  — miniatury 720 / 1400 px
│   ├── js/           # site.js, image-manifest.json
│   ├── css/          # site.css
│   └── data/         # project.json — cała treść i opis obrazów
├── tools/            # build_assets.py, check_assets.mjs
├── tests/            # e2e.mjs — 80 testów
└── README.md
```

Obrazy w `assets/img/` to pliki **dokładnie takie, jakie wyszły z generatora** —
1408–1780 px, bez rekompresji. `img-webp/` i `thumbs/` są generowane z nich przez
`tools/build_assets.py` i można je w każdej chwili odbudować:

```bash
cd WARSAW-FIVE && python3 tools/build_assets.py
```

## Zanim wrzucisz do GitHuba — przeczytaj to

**Repo będzie działać, ale GitHub będzie marudził.** 72 z 98 plików w
`assets/img/` waży ponad 2 MB (razem 171 MB). GitHub ostrzega przy plikach
powyżej 2 MB i odradza więcej niż ~100 takich plików w jednym repozytorium.
Push **przejdzie** (twardy limit to 100 MB na plik, a największy ma 2,8 MB),
ale:

- klonowanie repo będzie powolne,
- GitHub może wyświetlać ostrzeżenia w ustawieniach,
- historianie rośnie szybko.

Masz trzy sensowne wyjścia:

1. **Tak jak jest** — najwyższa wierność, repo ~250 MB. Działa.
2. **Bezstratna optymalizacja PNG** — te same piksele, 20–35% mniejszy plik
   (próbka 6 największych: 16,3 MB → 11,9 MB). Zmienia się tylko kodowanie.
3. **Git LFS** na `assets/img/**` — Pliki trzymane poza historią; wymaga
   `git lfs install` u każdego, kto klonuje.

Wariantu 2 nie wykonałem bez Twojej zgody, bo prosiłeś wprost o zostawienie
grafik w takiej jakości.

## GitHub Pages w nowym repo

Projekt jest **samodzielny** — sprawdzone: serwowany z korzenia repozytorium
przechodzi wszystkie 80 testów. Po utworzeniu repo:

1. Wgraj zawartość archiwum do korzenia (nie do podfolderu).
2. Settings → Pages → Source: **Deploy from a branch**, branch `main`, folder `/ (root)`.
3. Adres będzie `https://<user>.github.io/<repo>/`.
4. W `index.html` są dwa linki wskazujące na stare repo — popraw je na nowy adres:
   - linia ~12: `<link rel="canonical" ...>`
   - linia ~148: link „Read the full project README”

   W archiwum w `export/` są już przestawione na `adrianmikigo-cloud/WARSAW-FIVE`,
   więc jeśli nowe repo nazywa się inaczej, zmień te dwa miejsca.

Plik `.nojekyll` jest potrzebny, żeby GitHub Pages nie przetwarzał niczego przez
Jekylla — jest w archiwum.

## Weryfikacja po przeniesieniu

```bash
cd /sciezka/do/repo
python3 tools/build_assets.py          # odbuduje miniatury i WebP
node tools/check_assets.mjs            # oczekiwane: 98/98
python3 -m http.server 8000
node tests/e2e.mjs http://127.0.0.1:8000/   # oczekiwane: 80/80
```
