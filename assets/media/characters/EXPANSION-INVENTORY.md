# Rozbudowa biblioteki postaci 2D — inwentarz i plan produkcji

Data: 2026-12-06 · Gałąź: `arena/ac0bbd9a-04`
Jedyne dozwolone źródło: `assets/media/characters/` (wraz z podkatalogiem `ink3d/`).
Nie użyto internetu ani innych katalogów projektu (m.in. `assets/img/characters/` celowo pominięto).
Nie utworzono żadnej nowej postaci. Żaden istniejący plik nie został nadpisany.

> **Limit techniczny:** narzędzie generowania obrazów pozwala na **10 grafik w jednej turze**.
> 2026-12-06 wykonano widoki 1–10, 2026-12-07 Batch 1 (widoki 11–20) — komplet 20/20
> podstawowych widoków dla całej piątki. Pozostałe 710 plików jest gotowych do wykonania
> w partiach po 10 (`expansion-backlog.json`).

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
- `char-03-mila/full_body/char-03-mila_turnaround-4views_board.jpg` (komplet 4/4, dodany 2026-12-07)
- `char-04-antek/full_body/char-04-antek_turnaround-4views_board.jpg` (komplet 4/4)
- `char-05-nina/full_body/char-05-nina_turnaround-4views_board.jpg` (komplet 4/4)

### Stan ETAPU 2

- Zosia: **4/4 ✔ komplet** · Kuba: **4/4 ✔ komplet** · Mila: **4/4 ✔ komplet** ·
  Antek: **4/4 ✔ komplet** · Nina: **4/4 ✔ komplet** (wszystkie pięć postaci)

#### Batch 1 (2026-12-07) — brakujące widoki podstawowe, QC

| # | Plik | QC |
|---|---|---|
| 11 | `char-03-mila/full_body/char-03-mila_view-left-profile_fullbody.jpg` | ✅ PASS |
| 12 | `char-03-mila/full_body/char-03-mila_view-right-profile_fullbody.jpg` | ✅ PASS po kadrowaniu — generator zwrócił format panoramiczny (1408×768) z małą postacią; wykadrowano środek do portretu 576×768 bez przerysowywania |
| 13 | `char-04-antek/full_body/char-04-antek_view-front_fullbody.jpg` | ✅ PASS — mapa złożona przy boku, buty uzupełnione zachowawczo |
| 14 | `char-04-antek/full_body/char-04-antek_view-back_fullbody.jpg` | ✅ PASS (drobiazg: mapa tu rozłożona w dłoni, we froncie złożona) |
| 15 | `char-04-antek/full_body/char-04-antek_view-left-profile_fullbody.jpg` | ✅ PASS |
| 16 | `char-04-antek/full_body/char-04-antek_view-right-profile_fullbody.jpg` | ✅ PASS |
| 17 | `char-05-nina/full_body/char-05-nina_view-front_fullbody.jpg` | ✅ PASS — obuwie uzupełnione zachowawczo (ciemne botki) |
| 18 | `char-05-nina/full_body/char-05-nina_view-back_fullbody.jpg` | ✅ PASS po kadrowaniu — generator zwrócił panoramę z **trzema kopiami** postaci; środkową postać wykadrowano do pojedynczego widoku tyłu 420×768 bez przerysowywania. Kandydat do czystej regeneracji w wolnej partii |
| 19 | `char-05-nina/full_body/char-05-nina_view-left-profile_fullbody.jpg` | ✅ PASS (drobiazg: buty bardziej brązowe niż we froncie) |
| 20 | `char-05-nina/full_body/char-05-nina_view-right-profile_fullbody.jpg` | ✅ PASS |

Nowe plansze turnaround (montaż): Mila 4/4 (zastępuje częściową 2/4), Antek 4/4, Nina 4/4.
Łącznie widoków podstawowych: **20/20** dla całej piątki. Pozostało 644 plików (po batchu 7)
(widoki dodatkowe → pozy → ruchy → emocje → gesty → sekwencje), patrz `expansion-backlog.json`.

#### Batch 2 (2026-12-07) — widoki dodatkowe, QC

| Plik | QC |
|---|---|
| Zosia 3q-left / 3q-right | ✅ PASS (kąt subtelny) |
| Zosia top-slight / bottom-slight | ✅ PASS |
| Kuba 3q-left, top-slight, bottom-slight | ✅ PASS |
| Mila 3q-left | ⚠️ PASS Z UWAGĄ — pozycja źródłowa (ręka na biodrze) zamiast neutralnej |
| Kuba 3q-right | ❌ REJECT — panorama 1408×768 z trzema postaciami → regeneracja w batchu 2b |
| Mila 3q-right | ❌ REJECT — zdeformowane proporcje → regeneracja w batchu 2b |

Plansza: `char-01-zosia_extraviews-4_board.jpg`.

#### Batch 2b (2026-12-07) — widoki dodatkowe, QC

| Plik | QC |
|---|---|
| Kuba 3q-right (regen) | ✅ PASS — pojedyncza postać |
| Mila 3q-right (regen) | ✅ PASS — naturalne proporcje |
| Mila top-slight | ⚠️ PASS Z UWAGĄ — poziom 1200×896 skadrowany do 600×896; stoper uniesiony w dłoni |
| Mila bottom-slight | ✅ PASS |
| Antek 3q-left / 3q-right | ✅ PASS (3q-right kąt subtelny) |
| Antek top-slight | ⚠️ PASS Z UWAGĄ — drewniana podłoga w tle |
| Antek bottom-slight | ✅ PASS |
| Nina 3q-left | ✅ PASS |
| Nina 3q-right | ⚠️ PASS Z UWAGĄ — brązowe, fakturowane buty zamiast ciemnych |

Plansze extraviews-4: Kuba, Mila, Antek. Nina top/bottom-slight wykonane w batchu 3 (ponizej); jej plansza extraviews-4 domyka widoki dodatkowe calej piatki.

#### Batch 3 (2026-12-07) — Nina domyka widoki dodatkowe + start poses (Zosia x8)

| Plik | QC |
|---|---|
| Nina top-slight | ⚠️ PASS Z UWAGĄ — proporcje lekko skompresowane |
| Nina bottom-slight | ⚠️ PASS Z UWAGĄ — magnetofon na pasku przez ramię; brązowe buty |
| Zosia pose-neutral-standing | ⚠️ PASS Z UWAGĄ — szkicownik przy piersi zamiast rąk wzdłuż ciała |
| Zosia pose-hands-on-hips | ✅ PASS |
| Zosia pose-arms-crossed | ✅ PASS |
| Zosia pose-hands-in-pockets | ✅ PASS |
| Zosia pose-hands-raised | ✅ PASS |
| Zosia pose-hands-behind-head | ✅ PASS |
| Zosia pose-sitting-chair | ✅ PASS |
| Zosia pose-sitting-floor | ⚠️ PASS Z UWAGĄ — rysuje w szkicowniku (dodatkowa akcja) |

Plansza `char-05-nina_extraviews-4_board.jpg` — widoki dodatkowe kompletne dla całej piątki (8 widoków/postać). Kategoria poses: 8/110.

#### Batch 4 (2026-12-07) — poses: wyrównanie (Kuba x8, Mila x2)

Decyzje użytkownika (2026-12-07): (1) **style sekwencyjnie** — najpierw tusz 2D dla wszystkich kategorii, potem kinowe 3D (v02), potem arcane/olej (v03); anime (v04) wykluczone; (2) po pozach uzupełnić też wersje 3D/arcane widoków full_body (+80 grafik); (3) **równa liczba poz dla każdego bohatera** — najpierw dogonić Zosię (8), potem rotacja po 2 pozy/postać na partię.

| Plik | QC |
|---|---|
| Kuba pose-neutral-standing | ✅ PASS (klucz przy boku) |
| Kuba pose-hands-on-hips | ✅ PASS (smar na dłoniach) |
| Kuba pose-arms-crossed | ✅ PASS |
| Kuba pose-hands-in-pockets | ✅ PASS |
| Kuba pose-hands-raised | ✅ PASS (otwarte dłonie ze smarem) |
| Kuba pose-hands-behind-head | ✅ PASS |
| Kuba pose-sitting-chair | ✅ PASS |
| Kuba pose-sitting-floor | ⚠️ PASS Z UWAGĄ — daleki but poza prawym brzegiem kadru; klucz leżący obok |
| Mila pose-neutral-standing | ✅ PASS |
| Mila pose-hands-on-hips | ✅ PASS |

Stan poz (tusz 2D): Zosia 8/22, Kuba 8/22, Mila 2/22, Antek 0/22, Nina 0/22. Kolejno: Mila +6, Antek x8, Nina x8, potem rotacja.

#### Batch 5 (2026-12-07) — poses: Mila komplet 8, Antek start (4)

| Plik | QC |
|---|---|
| Mila pose-arms-crossed | ⚠️ PASS Z UWAGĄ — proporcje chibi |
| Mila pose-hands-in-pockets | ✅ PASS |
| Mila pose-hands-raised | ✅ PASS |
| Mila pose-hands-behind-head | ⚠️ PASS Z UWAGĄ — warkocze nienaturalnie długie |
| Mila pose-sitting-chair | ⚠️ PASS Z UWAGĄ — proporcje chibi |
| Mila pose-sitting-floor | ⚠️ PASS Z UWAGĄ — bliższy kadr; stoper na podłodze |
| Antek pose-neutral-standing | ✅ PASS |
| Antek pose-hands-on-hips | ⚠️ PASS Z UWAGĄ — tuby z mapami rozłożone przesadnie |
| Antek pose-arms-crossed | ✅ PASS |
| Antek pose-hands-in-pockets | ✅ PASS |

Stan poz (tusz 2D): Zosia 8/22, Kuba 8/22, Mila 8/22, Antek 4/22, Nina 0/22. Kolejno: Antek +4 (komplet 8), Nina x8, potem rotacja po 2/postać.

#### Batch 6 (2026-12-07) — poses: Antek komplet 8, Nina 5/8

| Plik | QC |
|---|---|
| Antek pose-hands-raised | ⚠️ PASS Z UWAGĄ — zaskoczona mimika |
| Antek pose-hands-behind-head | ✅ PASS |
| Antek pose-sitting-chair | ⚠️ PASS Z UWAGĄ — plecak na podłodze obok krzesła |
| Antek pose-sitting-floor | ✅ PASS (z rozłożoną mapą) |
| Nina pose-neutral-standing | ⚠️ PASS Z UWAGĄ — młodsze proporcje, duży magnetofon |
| Nina pose-arms-crossed | ⚠️ PASS Z UWAGĄ — masywne buty |
| Nina pose-hands-in-pockets | ⚠️ PASS Z UWAGĄ — proporcje chibi, magnetofon ukryty |
| Nina pose-hands-raised | ✅ PASS |
| Nina pose-hands-behind-head | ⚠️ PASS Z UWAGĄ — magnetofon na pasku przez ramię |
| Nina pose-hands-on-hips | ⏳ odrzucona przez filtr generacji — retry na początku następnej partii |

Stan poz (tusz 2D): Zosia 8, Kuba 8, Mila 8, Antek 8, Nina 5 (z 22). Po Ninie hands-on-hips + sitting-chair + sitting-floor (wyrównanie do 8) przechodzimy na rotację po 2 pozy/postać.

#### Batch 7 (2026-12-07) — poses: Nina komplet 8 (wyrównanie ✔), rotacja start

| Plik | QC |
|---|---|
| Nina pose-hands-on-hips (retry) | ⚠️ PASS Z UWAGĄ — magnetofon na pasku przez ramię |
| Nina pose-sitting-chair | ✅ PASS |
| Nina pose-sitting-floor | ✅ PASS |
| Zosia pose-crouching | ⚠️ PASS Z UWAGĄ — szkicownik i ołówek na podłodze |
| Zosia pose-kneeling | ✅ PASS |
| Kuba pose-crouching | ⚠️ PASS Z UWAGĄ — klucz leżący na podłodze |
| Kuba pose-kneeling | ✅ PASS |
| Mila pose-crouching | ⚠️ PASS Z UWAGĄ — stoper w górze, ręka na biodrze |
| Mila pose-kneeling | ⚠️ PASS Z UWAGĄ — stoper w górze, ręka na biodrze |
| Antek pose-crouching | ⏳ błąd techniczny generatora — pierwsza w następnej partii |

Wyrównanie zakończone: cała piątka po 8 poz. Rotacja (po 2/postać): Zosia 10, Kuba 10, Mila 10, Antek 8, Nina 8. Następne pozy rotacji: bending-over, leaning-forward.

#### Batch 8 (2026-12-07) — poses: wersje ARCANE (dodatkowa wersja obok tuszu)

Decyzja użytkownika: styl **Arcane / Fortiche Oil Painted (v03)** dokładamy jako **kolejną wersję** obok tuszu 2D (tusz kontynuujemy bez zmian). Źródła: portrety `*-v03-arcane-painted.png`. Nazwy: `..._pose-<slug>_arcane.jpg`. Kolejność jak w tuszu, po 2 pozy × 5 postaci na partię.

| Plik | QC |
|---|---|
| Zosia neutral-standing arcane | ✅ PASS |
| Kuba neutral-standing arcane | ✅ PASS |
| Mila neutral-standing arcane | ⚠️ PASS Z UWAGĄ — karmazynowe spodnie, bardzo długie warkocze (cechy v03) |
| Antek neutral-standing arcane | ✅ PASS |
| Nina neutral-standing arcane | ⚠️ PASS Z UWAGĄ — kabel słuchawek, sznurowane buty (v03) |
| Zosia hands-on-hips arcane | ✅ PASS |
| Kuba hands-on-hips arcane | ✅ PASS |
| Mila hands-on-hips arcane | ✅ PASS |
| Antek hands-on-hips arcane | ✅ PASS |
| Nina hands-on-hips arcane | ⚠️ PASS Z UWAGĄ — kabel wpięty w magnetofon (v03) |

Stan arcane poz: po 2/22 dla każdej postaci. Następne: arms-crossed + hands-in-pockets (×5). Tusz bez zmian: 644 pending (Antek crouching pierwszy w kolejce tuszu).

#### Batch 9 (2026-12-07) — poses ARCANE: arms-crossed + hands-in-pockets (×5) = 4/postać

| Plik | QC |
|---|---|
| Zosia arms-crossed arcane | ✅ PASS |
| Kuba arms-crossed arcane | ✅ PASS |
| Mila arms-crossed arcane | ⚠️ PASS Z UWAGĄ — karmazynowe spodnie (v03) |
| Antek arms-crossed arcane | ✅ PASS |
| Nina arms-crossed arcane | ⚠️ PASS Z UWAGĄ — magnetofon na pasku przez ciało (v03) |
| Zosia hands-in-pockets arcane | ✅ PASS |
| Kuba hands-in-pockets arcane | ✅ PASS |
| Mila hands-in-pockets arcane | ⚠️ PASS Z UWAGĄ — kciuki w kieszeniach; karmazynowe spodnie (v03) |
| Antek hands-in-pockets arcane | ✅ PASS |
| Nina hands-in-pockets arcane | ⚠️ PASS Z UWAGĄ — kabel słuchawek wpięty (v03) |

Stan arcane poz: po 4/22 dla każdej postaci. Następne: hands-raised + hands-behind-head (×5).

#### Batch 10 (2026-12-07) — poses ARCANE: hands-raised + hands-behind-head (×5) = 6/postać

| Plik | QC |
|---|---|
| Zosia hands-raised arcane | ✅ PASS |
| Kuba hands-raised arcane | ✅ PASS |
| Mila hands-raised arcane | ⚠️ PASS Z UWAGĄ — karmazynowe spodnie (v03) |
| Antek hands-raised arcane | ✅ PASS |
| Nina hands-raised arcane | ⚠️ PASS Z UWAGĄ — magnetofon na pasku (v03) |
| Zosia hands-behind-head arcane | ✅ PASS |
| Kuba hands-behind-head arcane | ✅ PASS |
| Mila hands-behind-head arcane | ⚠️ PASS Z UWAGĄ — karmazynowe spodnie (v03) |
| Antek hands-behind-head arcane | ⚠️ PASS Z UWAGĄ — tuby z mapami szeroko po obu stronach |
| Nina hands-behind-head arcane | ⚠️ PASS Z UWAGĄ — kabel słuchawek wpięty (v03) |

Stan arcane poz: po 6/22 dla każdej postaci. Następne: sitting-chair + sitting-floor (×5).

#### Batch 11 (2026-12-07) — poses ARCANE: sitting-chair + sitting-floor (×5) = 8/postać

| Plik | QC |
|---|---|
| Zosia sitting-chair arcane | ✅ PASS |
| Zosia sitting-floor arcane | ⚠️ PASS Z UWAGĄ — kurtka jeansowa z przypinkami |
| Kuba sitting-chair arcane | ✅ PASS |
| Kuba sitting-floor arcane | ✅ PASS |
| Mila sitting-chair arcane | ⚠️ PASS Z UWAGĄ — karmazynowe spodnie (v03), stoper przy krześle |
| Mila sitting-floor arcane | ⚠️ PASS Z UWAGĄ — odwrócone kolory dresu (v03) |
| Antek sitting-chair arcane | ✅ PASS |
| Antek sitting-floor arcane | ✅ PASS |
| Nina sitting-chair arcane | ✅ PASS |
| Nina sitting-floor arcane | ⚠️ PASS Z UWAGĄ — czarne botki (tu) vs brązowe (krzesło) |

Stan arcane poz: po 8/22 dla każdej postaci. Następne: crouching + kneeling (×5).

#### Batch 12 (2026-12-07) — poses ARCANE: crouching + kneeling (×5) = 10/postać

| Plik | QC |
|---|---|
| Zosia crouching arcane | ⚠️ PASS Z UWAGĄ — kurtka jeansowa, torba na podłodze |
| Zosia kneeling arcane | ⚠️ PASS Z UWAGĄ — jedno kolano, szkicownik na podłodze |
| Kuba crouching arcane | ✅ PASS |
| Kuba kneeling arcane | ✅ PASS |
| Mila crouching arcane | ✅ PASS |
| Mila kneeling arcane | ⚠️ PASS Z UWAGĄ — karmazynowe spodnie (v03) |
| Antek crouching arcane | ✅ PASS |
| Antek kneeling arcane | ✅ PASS |
| Nina crouching arcane | ✅ PASS |
| Nina kneeling arcane | ✅ PASS |

Stan arcane poz: po 10/22 dla każdej postaci. Następne: bending-over + leaning-forward (×5).

#### Batch 13 (2026-12-07) — poses ARCANE: bending-over + leaning-forward (×5, 9/10) = 12/postać (Antek 11)

| Plik | QC |
|---|---|
| Zosia bending-over arcane | ⚠️ PASS Z UWAGĄ — kurtka jeansowa, szkicownik w dłoni |
| Zosia leaning-forward arcane | ✅ PASS |
| Kuba bending-over arcane | ✅ PASS |
| Kuba leaning-forward arcane | ⚠️ PASS Z UWAGĄ — klucz w kieszeni cargo |
| Mila bending-over arcane | ⚠️ PASS Z UWAGĄ — karmazynowe spodnie (v03) |
| Mila leaning-forward arcane | ⚠️ PASS Z UWAGĄ — karmazynowe spodnie (v03) |
| Antek bending-over arcane | ⏳ ODRZUCONY przez filtr treści — ponowienie następna tura (prompt przeformułowany) |
| Antek leaning-forward arcane | ✅ PASS |
| Nina bending-over arcane | ⚠️ PASS Z UWAGĄ — słuchawki przesunięte na głowie |
| Nina leaning-forward arcane | ✅ PASS |

Stan arcane poz: Zosia/Kuba/Mila/Nina po 12/22, Antek 11/22. Następne: retry Antek bending-over, potem turning-around + looking-over-shoulder (×5).

#### Batch 14 (2026-12-07) — poses ARCANE: retry Antek bending-over + turning-around (×5) + looking-over-shoulder (×4) = 14/postać (Nina 13)

| Plik | QC |
|---|---|
| Antek bending-over arcane (retry) | ✅ PASS |
| Zosia turning-around arcane | ⚠️ PASS Z UWAGĄ — kurtka jeansowa + torba |
| Kuba turning-around arcane | ✅ PASS |
| Mila turning-around arcane | ✅ PASS |
| Antek turning-around arcane | ✅ PASS |
| Nina turning-around arcane | ⚠️ PASS Z UWAGĄ — słuchawki prawie niewidoczne |
| Zosia looking-over-shoulder arcane | ⚠️ PASS Z UWAGĄ — sygnatura artysty w rogu |
| Kuba looking-over-shoulder arcane | ✅ PASS |
| Mila looking-over-shoulder arcane | ⚠️ PASS Z UWAGĄ — karmazynowe spodnie (v03) |
| Antek looking-over-shoulder arcane | ✅ PASS |

Stan arcane poz: Zosia/Kuba/Mila/Antek po 14/22, Nina 13/22. Następne: Nina looking-over-shoulder, potem leaning-wall + lying-down (×5).

#### Batch 15 (2026-12-07) — poses ARCANE: Nina looking-over-shoulder + leaning-wall (×5) + lying-down (×3) = 16/postać (Antek/Nina 15)

| Plik | QC |
|---|---|
| Nina looking-over-shoulder arcane | ✅ PASS |
| Zosia leaning-wall arcane | ⚠️ PASS Z UWAGĄ — długi rękaw, jasna ściana |
| Kuba leaning-wall arcane | ✅ PASS |
| Mila leaning-wall arcane | ⚠️ PASS Z UWAGĄ — karmazynowe spodnie (v03) |
| Antek leaning-wall arcane | ✅ PASS |
| Nina leaning-wall arcane | ✅ PASS |
| Zosia lying-down arcane | ⚠️ PASS Z UWAGĄ — widok z góry, kurtka jeansowa |
| Kuba lying-down arcane | ⚠️ PASS Z UWAGĄ — półleżenie na platformie |
| Mila lying-down arcane | ✅ PASS |
| Antek lying-down arcane | ⏳ ODRZUCONY przez filtr treści — retry następna tura |
| Nina lying-down arcane | ⏳ następna partia |

Stan arcane poz: Zosia/Kuba/Mila po 16/22, Antek/Nina 15/22. Następne: retry Antek lying-down + Nina lying-down, potem kolejne pozy wg backlogu.

#### Batch 16 (2026-12-07) — poses ARCANE: retry Antek lying-down + Nina lying-down + propped-on-hands (×5) + arm-extended (×3) = 18/postać (Antek/Nina 17)

| Plik | QC |
|---|---|
| Antek lying-down arcane (retry) | ⚠️ PASS Z UWAGĄ — siedzi na kocu z mapą (wariant) |
| Nina lying-down arcane | ✅ PASS |
| Zosia propped-on-hands arcane | ✅ PASS |
| Kuba propped-on-hands arcane | ⚠️ PASS Z UWAGĄ — narzędzia przy krawędziach kadru |
| Mila propped-on-hands arcane | ✅ PASS |
| Antek propped-on-hands arcane | ✅ PASS |
| Nina propped-on-hands arcane | ✅ PASS |
| Zosia arm-extended arcane | ⚠️ PASS Z UWAGĄ — szeroki kadr panoramiczny |
| Kuba arm-extended arcane | ✅ PASS |
| Mila arm-extended arcane | ⚠️ PASS Z UWAGĄ — napis w rogu obrazu |

Stan arcane poz: Zosia/Kuba/Mila po 18/22, Antek/Nina 17/22 (88/110). Następne: arm-extended Antek+Nina, pointing-direction ×5, holding-object ×3.

#### Batch 17 (2026-12-07) — poses ARCANE: arm-extended Antek+Nina + pointing-direction (×5) + holding-object (×3) = 20/postać (Antek/Nina 19)

| Plik | QC |
|---|---|
| Antek arm-extended arcane | ✅ PASS |
| Nina arm-extended arcane | ✅ PASS |
| Zosia pointing-direction arcane | ✅ PASS |
| Kuba pointing-direction arcane | ✅ PASS |
| Mila pointing-direction arcane | ⚠️ PASS Z UWAGĄ — karmazynowe spodnie (v03) |
| Antek pointing-direction arcane | ✅ PASS |
| Nina pointing-direction arcane | ✅ PASS |
| Zosia holding-object arcane | ⚠️ PASS Z UWAGĄ — kurtka jeansowa + torba |
| Kuba holding-object arcane | ✅ PASS |
| Mila holding-object arcane | ✅ PASS |

Stan arcane poz: Zosia/Kuba/Mila po 20/22, Antek/Nina 19/22 (98/110). Następne: holding-object Antek+Nina, lifting-object ×5, asymmetrical-pose ×3.

#### Batch 18 (2026-12-07) — poses ARCANE: holding-object Antek+Nina + lifting-object (×5) + asymmetrical-pose (×3) = 22/22 Zosia/Kuba/Mila, 21 Antek/Nina

| Plik | QC |
|---|---|
| Antek holding-object arcane | ✅ PASS |
| Nina holding-object arcane | ✅ PASS |
| Zosia lifting-object arcane | ⚠️ PASS Z UWAGĄ — kurtka jeansowa, napis na skrzyni |
| Kuba lifting-object arcane | ✅ PASS |
| Mila lifting-object arcane | ⚠️ PASS Z UWAGĄ — karmazynowe spodnie (v03) |
| Antek lifting-object arcane | ⚠️ PASS Z UWAGĄ — zniekształcony napis na skrzyni |
| Nina lifting-object arcane | ✅ PASS |
| Zosia asymmetrical-pose arcane | ⚠️ PASS Z UWAGĄ — kurtka jeansowa |
| Kuba asymmetrical-pose arcane | ⚠️ PASS Z UWAGĄ — klucz w dłoni |
| Mila asymmetrical-pose arcane | ⚠️ PASS Z UWAGĄ — karmazynowe spodnie (v03) |

Stan arcane poz: Zosia/Kuba/Mila KOMPLET 22/22, Antek/Nina 21/22 (108/110). Zostały 2 pliki: asymmetrical-pose Antek+Nina.

#### Batch 19 (2026-12-07) — poses ARCANE FINAL: asymmetrical-pose Antek+Nina = KOMPLET 22/22 ×5 (110/110)

| Plik | QC |
|---|---|
| Antek asymmetrical-pose arcane | ✅ PASS |
| Nina asymmetrical-pose arcane | ✅ PASS |

Audyt 2026-12-07 (wszystkie pozy ink+arcane, 164 pliki): nazewnictwo `<char-id>_pose-<slug>[_arcane].jpg` i katalogi — 0 naruszeń; pokrycie captions kompletne po dopisaniu batchy 19–20; wymiary poza standardem 896×1200: 7 plików (1 panoramiczny Zosia arm-extended arcane 1376×768; reszta 848×1264 / 768×1376).

#### Batch 20 (2026-12-07) — poses TUSZ: catchup Antek/Nina crouching+kneeling + bending-over ×4 = ink 11/11/11/11/10

| Plik | QC |
|---|---|
| Antek crouching ink | ✅ PASS |
| Antek kneeling ink | ⚠️ PASS Z UWAGĄ — paski na swetrze |
| Nina crouching ink | ✅ PASS |
| Nina kneeling ink | ✅ PASS |
| Zosia bending-over ink | ✅ PASS |
| Kuba bending-over ink | ✅ PASS |
| Mila bending-over ink | ✅ PASS |
| Antek bending-over ink | ✅ PASS |

Stan tuszu: poses 54/110 (Zosia/Kuba/Mila/Antek po 11, Nina 10); pending ink 636. Następne: Nina bending-over + leaning-forward ×5.

#### Batch 21 (2026-12-07) — poses TUSZ: Nina bending-over + leaning-forward ×5 + turning-around ×4 = ink 13/13/13/13/12

| Plik | QC |
|---|---|
| Nina bending-over ink | ✅ PASS |
| Zosia leaning-forward ink | ✅ PASS |
| Kuba leaning-forward ink | ✅ PASS |
| Mila leaning-forward ink | ✅ PASS |
| Antek leaning-forward ink | ⚠️ PASS Z UWAGĄ — paski na swetrze |
| Nina leaning-forward ink | ✅ PASS |
| Zosia turning-around ink | ⚠️ PASS Z UWAGĄ — torba na ramię |
| Kuba turning-around ink | ✅ PASS |
| Mila turning-around ink | ✅ PASS |
| Antek turning-around ink | ✅ PASS |

Stan tuszu: poses 64/110 (Zosia/Kuba/Mila/Antek po 13, Nina 12); pending ink 626. Następne: turning-around Antek+Nina + looking-over-shoulder ×5 + leaning-wall ×3.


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

Napisz **„kontynuuj"** — następna partia to widoki dodatkowe z `expansion-backlog.json`
(3/4 lewy i prawy, lekko z góry, lekko z dołu dla każdej postaci), a kolejne tury po 10
plików będą szły kolejno przez pozy → ruchy → emocje → gesty → sekwencje,
z kontrolą jakości po każdej partii.
