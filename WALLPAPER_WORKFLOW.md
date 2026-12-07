# WARSAW MAP — Workflow generacji wallpaper (`WALLPAPER_WORKFLOW.md`)

Powtarzalny przewodnik produkcyjny do generowania **wallpaper w stylu Arcane / Fortiche oil-painted**,
które łączą istniejące charactery z sceneriami Warszawy. Ten dokument opisuje cały
cykl: inputs → generacja → post-processing → publikacja na GitHub Pages.

> **Rejestr zapisanych workflow:** przeglądaj i wyświetlaj aktualny stan w [`WORKFLOW_REGISTRY.md`](WORKFLOW_REGISTRY.md).
> Każdy nowy workflow dołącza się tam z datą, statusem i linkiem do pliku.

---

## 1. Cel
Produkcja **maksymalnej rozdzielczości** wallpaper (1920 px na dłuższym boku) w jednym
spójnym stylu malarskim (Arcane / Fortiche), z oryginalnym logotypem i bez ludzi/niechcianych elementów.
Dostępne publicznie w galerii `wallpaper.html` na GitHub Pages.

## 2. Inputs (stałe, niezmienione)
| Element | Ścieżka | Uwagi |
|---|---|---|
| Postacie | `assets/media/characters/char-<NN>-<name>-v03-arcane-painted.png` | Wariant `v03-arcane-painted` — zgodny z stylem. 5 postacich: Zosia, Kuba, Mila, Antek, Nina |
| Scenerie | `praga-art/warsaw_map/<kategoria>/WARSAW_*.png` | Wcześniej wygenerowane scenerie (panorama, ulica, most, noc, rynek, dachy, mgła, …) |
| Logotyp | `assets/media/logos/logo-en-02c-spire-transparent.png` | Oryginalny przezroczysty, 1376×768, proporcje i przezroczystość zachowane |

## 3. Przebieg cyklu (kotlety komandowane)

### 3.1 Generacja (max 10 obrazów na turę)
- Limit generatora: **10 wywołań `generate_image` na jedną turę**. Przekroczenie = brak plików.
- Każde wywołanie bierze **dwie referencje**: postać (`v03-arcane-painted`) + sceneria.
- Prompt zawiera: styl Arcane/Fortiche, maksymalna rozdzielczość, **„No people”**,
  nowy efekt atmosferyczny, zasadę „character and scenery share one coherent painted style and lighting”.
- Nazwa pliku: `WALLPAPER_<CHAR>_<EFFECT>.png` w `praga-art/warsaw_map/wallpapers/`.

### 3.2 Post-processing (ImageMagick `convert`)
1. **Upscale do 1920 px na dłuższym boku** — `-filter Lanczos`, proporcje zachowane (16:9, 9:16, 2.36:1).
2. **Wersja z logo** — logo scaled do 22% szerokości sceny, nałożone z subtelnym cieniowaniem
   (blur alpha ×0.5), pozycja `SouthEast` (+28/+28). Brak kratownicznego tła, przezroczystość zachowana.
3. **Web-optymalizacja** — master PNG → JPEG q88 w `assets/media/wallpapers/` (rozdzielczość nie spada, tylko kompresja web). Master PNG pozostawia się lokalnie (nie wchodzi do git).

### 3.3 Publiczna strona galerii (`wallpaper.html`)
1. Dodać nowe kompozycje do tablicy `DATA` (kroki: `[char, effectPL, fileStem]`).
2. Zaktualizować statystyki w chips (kompozycje / obrazów).
3. Zaktualizować `praga-art/warsaw_map/MANIFEST.md` (lista efektów + podsumowanie).

### 3.4 Wdrożenie na GitHub Pages
1. `git add wallpaper.html assets/media/wallpapers/ praga-art/warsaw_map/MANIFEST.md`
2. `git commit` → `git push origin main` (jeśli `main` posunął się: `git fetch && git rebase origin/main` → push).
3. Poczekać na workflow **`Deploy static content to Pages`** → status **`success`**.
4. Sprawdzić stronę z parametrem unieważniającym cache (`?nocache=<ts>`) — GitHub Pages ma opóźnienie propagacji CDN.
5. Podać użytkownikowi link: **https://adrianmikigo-cloud.github.io/04/wallpaper.html**

## 4. Zasady jakości (QC)
- Spójność stylu: postać i sceneria w jednym malarskim oświetleniu.
- Brak ludzi, brak sztucznych tekstów/watermarków/fake logo.
- Logo czytelne na jasnych i ciemnych tłach (dzięki cieniowaniu), nigdy nie pokrywające kluczowej architektury.
- Rozdzielczość maksymalna 1920 px — bez sztucznego powiększania poza model.
- Nowe efekty dodawane **powolnie**, po jednej serii na turę, bez powielania.

## 5. Efekty atmosferyczne (zastawione do tej pory)
god-rays, deszcz+lusterka, śnieg, złota mżawka, rim-light, blue hour, chmury burzowe,
eteryczny blask, aurora, ciepły blask, mżawka ranna, żarówka, światło srebrne,
listokrzak, noc gwiazd, promienie+pył, dym, tęcza, neon, świetliki,
flare lensowy, błękitna porta, trail gwiazd, bioluminescencja, vintage mosiężny,
kosmiczna nebula, podwójna tęcza, burza elektryczna, lampiony, krystaliczny szron.

## 6. Komunikaty prompt (szablon)
```
Cinematic Arcane / Fortiche oil-painted wallpaper at maximum resolution with a
<EFFECT> effect: <opis>. Place the reference character (<CHAR>) heroically in the
<scenery>, fully painted in the Arcane/Fortiche illustration style with rich saturated
color grading, sculptural lighting, painterly brushstrokes. Character and scenery share
one coherent painted style and lighting. High resolution, sharp, ultra-detailed.
No text, no watermark, no fake logo.
```
Referencje: `[char-v03-arcane-painted.png, sceneria.png]`.
