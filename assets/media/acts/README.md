# Multimedia aktów i scen — automatyczne dodawanie

Wrzuć grafiki lub klipy do folderu aktu, a **pojawią się automatycznie zarówno w galerii aktu (`#acts`), jak i bezpośrednio przy powiązanej scenie w Bibliotece scenariusza (`#library`) oraz w pełnoekranowym dossier sceny** — bez edycji `project.json` ani kodu strony.

Workflow GitHub Pages uruchamia `python3 tools/build_media.py` przy każdym pushu na `main`. Lokalnie odświeżysz manifest poleceniem:

```bash
python3 tools/build_media.py
```

---

## Standard folderów i nazewnictwa plików

### 1. Kadry powiązane z konkretną sceną (zalecane)

```text
assets/media/acts/act-<A>/ep<EE>-sc<SS>-<scene-id>/a<AA>-e<EE>-s<SS>-<KK>-<opis>.png
```

| Token | Znaczenie | Przykład |
|---|---|---|
| `act-<A>` | Numer aktu (`1`, `2`, `3`) | `act-1` |
| `ep<EE>-sc<SS>-<scene-id>` | Podfolder sceny (odcinek, numer sceny, `id` z `project.json`) | `ep01-sc01-tram-chase` |
| `a<AA>` | Akt (2 cyfry) | `a01` |
| `e<EE>` | Odcinek (2 cyfry) | `e01` |
| `s<SS>` | Numer sceny (2 cyfry) | `s01` |
| `<KK>` | Kolejny kadr / ujęcie w scenie (2 cyfry) | `01`, `02`, `03`… |
| `<opis>` | Krótki angielski slug (małe litery, myślniki) | `boarding-the-four` |

**Przykłady (Odcinek 1 · Akt I):**
- `act-1/ep01-sc01-tram-chase/a01-e01-s01-01-boarding-the-four.png` → Akt I + Scena 01 (*Nocny tramwaj*)
- `act-1/ep01-sc13-kitchen-table/a01-e01-s13-01-climbing-to-the-kitchen.png` → Akt I + Scena 13 (*Stół w kuchni*)

> Nawet bez podfolderu plik nazwany `a01-e01-s01-01-opis.png` albo `ep01-sc01-01-opis.png` wrzucony luzem do `act-1/` sam przypnie się do właściwej sceny i aktu. (Podanie **zarówno** odcinka `eEE`, jak i sceny `sSS` jednoznacznie rozróżnia wszystkie 37 scen.)

### 2. Materiały ogólne aktu / odcinka
- `act-1/` — Akt I (odcinki 1–3), np. `act1-ep01-tram-interior.png`
- `act-2/` — Akt II (odcinki 4–9)
- `act-3/` — Akt III (odcinki 10–12)

*(Działa również alternatywny katalog `assets/media/scenes/ep<EE>-sc<SS>-<scene-id>/`.)*

---

## Opcjonalne podpisy PL/EN (`captions.json`)

Bez żadnego pliku JSON tytuł generuje się automatycznie z nazwy pliku (`a01-e01-s01-01-boarding-the-four.png` → `Boarding the four`).
Jeśli chcesz własne tytuły i opisy **PL + EN**, połóż w tym samym folderze plik `captions.json`:

```json
{
  "a01-e01-s01-01-boarding-the-four.png": {
    "title": "Boarding the Number 4",
    "title_pl": "Wejście do „czwórki”",
    "note": "Five strangers step aboard the 1948 tram in pouring rain.",
    "note_pl": "Pięcioro nieznajomych wsiada w deszczu do wagonu z 1948 roku."
  }
}
```

## Obsługiwane formaty
- **Grafiki:** `PNG`, `JPG`, `JPEG`, `WebP`, `GIF`, `AVIF`, `SVG` (zalecane `1600×672`, 2.39:1 — użyj `python3 tools/fit_frame.py wide ...`)
- **Wideo:** `MP4`, `WebM`, `MOV`, `M4V`, `OGV` (plakat z obrazka o tej samej nazwie bazowej obok klipu, np. `a01-e01-s01-06-clip.mp4` + `a01-e01-s01-06-clip.png`)
