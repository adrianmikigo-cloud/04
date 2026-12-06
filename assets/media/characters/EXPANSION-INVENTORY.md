# Rozbudowa biblioteki postaci 2D — inwentarz i plan produkcji

Data: 2026-12-06 · Gałąź: `arena/ac0bbd9a-04`
Jedyne dozwolone źródło: `assets/media/characters/` (wraz z podkatalogiem `ink3d/`).
Nie użyto internetu ani innych katalogów projektu (m.in. `assets/img/characters/` celowo pominięto).
Nie utworzono żadnej nowej postaci. Żaden istniejący plik nie został nadpisany.

> **Limit techniczny tej tury:** narzędzie generowania obrazów pozwoliło wygenerować
> **10 grafik w jednej turze** (limit został osiągnięty). Poniżej: 10 nowych grafik
> wykonanych i sprawdzonych w tej turze + kompletna, gotowa do wykonania lista
> pozostałych 720 plików w partiach po 10 (`expansion-backlog.json`).
> Wystarczy napisać „kontynuuj" — kolejna tura wykona Batch 1 (dokładnie brakujące widoki).

---

## ETAP 1 — Skan katalogu `assets/media/characters/` (stan przed rozbudową)

Łącznie: **40 plików, ok. 56 MB** — 38 grafik + 2 pliki `captions.json`.

### Odnalezione postacie (5 — nie tylko „V01–V04")

`V01–V04` to **style**, nie postacie. Każda z 5 postaci występuje w 4 stylach:

| ID postaci | Postać | v01 Painterly Ink 2D ★ | v02 Cinema 3D | v03 Arcane | v04 Anime/Europa | Ink-3D (`ink3d/`) |
|---|---|---|---|---|---|---|
| `char-01-zosia` | Zosia Wiśniewska (15) | ✔ | ✔ | ✔ | ✔ | fullbody, profil, tył 3/4, śmiech |
| `char-02-kuba` | Kuba Nowak (16) | ✔ | ✔ | ✔ | ✔ | portret |
| `char-03-mila` | Mila Kowalczyk (15) | ✔ | ✔ | ✔ | ✔ | portret |
| `char-04-antek` | Antek Zieliński (13) | ✔ | ✔ | ✔ | ✔ | portret |
| `char-05-nina` | Nina Sokołowska (16) | ✔ | ✔ | ✔ | ✔ | portret |

Pliki indywidualne: `char-0N-<imię>-v01…v04-*.png` (896×1200) w głównym katalogu.
Pliki grupowe (plansze castingowe, nie są postaciami): `board-char-01…07-*.jpg` (7 szt.)
oraz w `ink3d/`: `board-ink3d-01…03-*.jpg` (3 szt.).

### Pokrycie istniejące przed rozbudową (tylko materiały z dozwolonego katalogu)

- **Zosia (Ink-3D):** pełna sylwetka przód/3-4, profil prawy (kadrowany do kolan),
  tył 3/4 (kadrowany do kolan), zbliżenie „śmiech". Brak: profil lewy pełnego ciała, tył pełnego ciała.
- **Kuba, Mila, Antek, Nina (v01 i Ink-3D):** wyłącznie portrety kadrowane ok. do ud/kolan.
  Brak jakichkolwiek widoków pełnego ciała, póz, ruchu, emocji i gestów.
- **Wszyscy:** brak pozy, ruchu, emocji pełnego ciała, gestów i sekwencji animacyjnych
  (jedyny wyjątek: zbliżenie śmiechu Zosi w Ink-3D).

### Kanoniczne źródło nowych grafik

Styl **v01 Painterly Ink 2D/2.5D** — jedyny styl 2D obecny dla wszystkich pięciorga,
zgodny z wymogiem „biblioteki postaci 2D". Warianty v02 (Cinema 3D) celowo **nie** są
używane jako referencja nowych ujęć. Dla Zosi dodatkowo użyto `ink3d-01-zosia-view-fullbody.jpg`
(te same detale + potwierdzone brązowe buty).

### Locki tożsamości (niezmienne we wszystkich nowych ujęciach)

- **Zosia (char-01-zosia):** rude długie loki; musztardowa dziana czapka + ołówek za uchem;
  piegi i plamki farby na policzkach/dłoniach; bursztynowe oczy; srebrny półksiężyc;
  turkusowa katana z przypinkami (paleta, gwiazdka) na pasiastej koszulce granatowo-kremowej;
  jeansy z farbą, podwinięte mankiety; brązowe buty sznurowane; torba na ramię + szkicownik spiralny.
- **Kuba (char-02-kuba):** buzzcut; blizna na **prawej** brwi; mosiężne gogle lotnicze na czole;
  oliwkowy bomber z brązowym kożuszkiem na grafitowej bluzie; słuchawki na szyi;
  smar na dłoniach; stalowy klucz płaski; ciemnoszare bojówki; brązowy pasek.
- **Mila (char-03-mila):** dwa warkocze bokserskie z czerwonymi wiązaniami; piegi;
  kremowo-karmazynowy dres z czerwonymi panelami i podwójnym paskiem na rękawach;
  wysoki czerwony kołnierz; srebrny gwizdek na czarnym sznurku; czarne rękawiczki bez palców;
  vintage stoper; kremowe spodnie dresowe z czerwonym paskiem.
- **Antek (char-04-antek):** najmłodszy/najniższy (13 lat); rozczochrane jasnoblond włosy;
  żółty ołówek za uchem; okrągłe okulary w cienkich oprawkach; piegi;
  za duża granatowa parka z kremowym kożuszkiem na zielonym swetrze; beżowe spodnie;
  oliwkowy plecak z dwiema tubami map; antyczny plan miasta.
- **Nina (char-05-nina):** naturalne afro z loków + 2 srebrne spinki; złote kolczyki-koła;
  ciepłobrązowa skóra; długi płaszcz w panterkę z futrzanym kołnierzem na czarnym golfie;
  ochrowe sztruksowe spodnie; pomarańczowe słuchawki na szyi; srebrny magnetofon kasetowy
  na czarnym pasku; pierścionki.

**Uwaga o obuwiu:** źródła v01/Ink-3D kadrują poniżej kolan (poza Zosią Ink-3D).
Dla Kuby (ciemne buty robocze), Mili (biało-czerwone sportowe), Antka i Niny
(przewidziano: brązowe buty / ciemne botki) obuwie zostało — i musi pozostać —
**zachowawczo uzupełnione i stałe** we wszystkich kolejnych ujęciach. Nie zmieniać go
w późniejszych partiach; nie udawać, że pochodzi z oryginału.

---

## ETAP 2 — Cztery podstawowe widoki całego ciała (ta tura: 10 grafik)

Konwencja profili: **lewy profil = lewa strona postaci do kamery, twarz do lewej
krawędzi kadru**; prawy profil odwrotnie. Nigdy nie wolno tworzyć profilu przez
odbicie lustrzane przeciwnego (asymetrie: blizna Kuby, ołówek Zosi/Antka, strony toreb/plecaka).

Każdy plik: 896×1200 JPG, pełna sylwetka od czubka głowy do podeszew w kadrze,
tło ciemnomorski-teal jak w źródle, styl v01 Painterly Ink.

| # | Plik | QC |
|---|---|---|
| 1 | `char-01-zosia/full_body/char-01-zosia_view-front_fullbody.jpg` | ✅ PASS — tożsamość 1:1, buty zgodne z Ink-3D |
| 2 | `char-01-zosia/full_body/char-01-zosia_view-back_fullbody.jpg` | ✅ PASS — czapka od tyłu, loki, szwy katany, torba na skos |
| 3 | `char-01-zosia/full_body/char-01-zosia_view-left-profile_fullbody.jpg` | ✅ PASS — ścisły profil, pełne ciało |
| 4 | `char-01-zosia/full_body/char-01-zosia_view-right-profile_fullbody.jpg` | ✅ PASS — ścisły profil, pełne ciało |
| 5 | `char-02-kuba/full_body/char-02-kuba_view-front_fullbody.jpg` | ✅ PASS — gogle, blizna, klucz w prawej dłoni |
| 6 | `char-02-kuba/full_body/char-02-kuba_view-back_fullbody.jpg` | ✅ PASS — kożuszek/kaptur od tyłu, kieszenie bojówek |
| 7 | `char-02-kuba/full_body/char-02-kuba_view-left-profile_fullbody.jpg` | ✅ PASS |
| 8 | `char-02-kuba/full_body/char-02-kuba_view-right-profile_fullbody.jpg` | ✅ PASS — blizna prawej brwi widoczna |
| 9 | `char-03-mila/full_body/char-03-mila_view-front_fullbody.jpg` | ⚠️ PASS Z UWAGĄ — ręka na biodrze jak w źródle zamiast pozy w pełni neutralnej; obuwie uzupełnione. Kandydat do regeneracji neutralnej w wolnej partii |
| 10 | `char-03-mila/full_body/char-03-mila_view-back_fullbody.jpg` | ✅ PASS — warkocze na plecach, paski dresu |

Arkusze złożone z powyższych (montaż, bez nowej grafiki — z podpisami FRONT/BACK/PROFILE):

- `char-01-zosia/full_body/char-01-zosia_turnaround-4views_board.jpg` (komplet 4/4)
- `char-02-kuba/full_body/char-02-kuba_turnaround-4views_board.jpg` (komplet 4/4)
- `char-03-mila/full_body/char-03-mila_turnaround-2views-partial_board.jpg` (2/4 — niepełny)

### Stan ETAPU 2 po tej turze

- Zosia: **4/4 ✔ komplet** · Kuba: **4/4 ✔ komplet** · Mila: **2/4**
- Antek: 0/4 · Nina: 0/4 → **dokładnie 10 brakujących widoków = Batch 1 na następną turę**

---

## ETAPY 3–6 — Co pozostało (kolejność produkcji)

Pełna lista 720 plików z dokładnymi ścieżkami i partią po 10:
**`assets/media/characters/expansion-backlog.json`** (pola `pending_batches_10`, `pending_files`).
Szablon promptu EN + locki każdej postaci są w tym samym pliku (pole `prompt_template_en`, `characters`).

| Etap | Zakres | Plików | Foldery |
|---|---|---|---|
| 2 dok. | brakujące widoki podstawowe (Mila L/P, Antek ×4, Nina ×4) | 10 | `full_body/` |
| 3 | widoki dodatkowe: 3/4 lewy, 3/4 prawy, lekko z góry, lekko z dołu (×5 postaci) | 20 | `full_body/` |
| 3 | pozy całego ciała (22 pozy × 5 postaci) | 110 | `poses/` |
| 5 | ruchy i akcje (22 ruchy × 5 postaci) | 110 | `motion/` |
| 4 | emocje pełnego ciała (26 emocji × 5 postaci) | 130 | `emotions/` |
| 5 | gesty i interakcje (19 gestów × 5 postaci) | 95 | `gestures/` |
| 6 | sekwencje animacyjne: 7 grup × 7 faz × 5 postaci (chodzenie, bieganie, skok+lądowanie, machanie, obrót, siadanie-wstawanie, reakcja emocjonalna) | 245 | `motion/sequences/<grupa>/` |
| **Razem pozostało** | | **720** | |

Pozy (22): stanie neutralne, ręce na biodrach, skrzyżowane, w kieszeniach, uniesione,
za głową, siedzenie na krześle, na podłodze, kucanie, klęczenie, schylanie, pochylanie
do przodu, odwracanie się, patrzenie przez ramię, opieranie o ścianę, leżenie,
podpieranie rękami, wyciągnięcie ręki, wskazywanie kierunku, trzymanie przedmiotu,
podnoszenie przedmiotu, poza asymetryczna.
Ruchy (22), emocje (26) i gesty (19) — pełne listy PL/EN w `expansion-backlog.json`
(`categories`). Emocje mają być czytane z całej sylwetki (postawa, ramiona, dłonie, głowa),
nie tylko z twarzy; perspektywy mieszać (przód/tył/profile/3-4/z góry/z dołu).

Każda partia po 10: generować wyłącznie z referencji v01 (+ Ink-3D dla Zosi),
sprawdzić QC (tożsamość, kompletna sylwetka, anatomia/5 palców, kolory/ubiór, brak
duplikatów i dodatkowych kończyn), odrzucać niezgodne, dopisać wpisy do
`captions.json` w danym folderze i na koniec partii zaktualizować ten inwentarz
oraz `expansion-backlog.json` (status plików).

---

## ETAP 7 — Organizacja i Pages

- Nowe pliki: `assets/media/characters/<char-id>/{full_body,poses,motion,emotions,gestures}/`
  oraz `motion/sequences/<grupa>/`. Nazwa: `<char-id>_<rodzaj>-<slug>.jpg`.
- Podpisy katalogowe dodano w `full_body/captions.json` każdego wygenerowanego bohatera
  (Zosia, Kuba, Mila) — w schemacie istniejących `captions.json`
  (title/title_pl/note/note_pl/group/variant/character), więc po scaleniu do `main`
  workflow GitHub Pages (`tools/build_media.py`) sam włączy nowe grafiki do katalogu/manifestu.
  Manifestu nie edytowano ręcznie.
- Istniejących plików nie nadpisano; duplikatów w tej partii brak (10/10 to nowe ujęcia).

## Jak kontynuować

Napisz **„kontynuuj"** — następna tura wykona **Batch 1** z `expansion-backlog.json`
(10 brakujących widoków podstawowych: Mila L/P, Antek front/tył/L/P, Nina front/tył/L/P),
a kolejne tury po 10 plików będą szły kolejno przez widoki dodatkowe → pozy → ruchy →
emocje → gesty → sekwencje, z kontrolą jakości po każdej partii.
