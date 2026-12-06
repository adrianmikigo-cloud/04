#!/usr/bin/env python3
"""SERIAL STUDIO 2D — builds the 30-page capability-audit PDF.

Additive only: writes SERIAL_STUDIO_2D_AUDIT.pdf at the repo root.
Fair use of existing artwork (read-only). No production files are touched.
"""
import os, sys
from fpdf import FPDF

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMG = os.path.join(ROOT, "assets", "img")
TMP = "/tmp/audit-assets"
OUT = os.path.join(ROOT, "SERIAL_STUDIO_2D_AUDIT.pdf")
FD = "/usr/share/fonts/truetype/dejavu"

# ---------- palette ----------
INK    = (18, 32, 40)     # near-black teal
TEAL   = (31, 58, 68)
STEEL  = (74, 100, 112)
MIST   = (214, 219, 216)
GOLD   = (201, 162, 39)
GOLD_D = (160, 126, 22)
PAPER  = (251, 249, 244)
CREAM  = (244, 239, 230)
GREY   = (108, 116, 120)
GREEN  = (46, 125, 50)
GREEN_BG = (232, 242, 233)
AMBER  = (176, 122, 15)
AMBER_BG = (250, 241, 214)
RED    = (167, 44, 34)
RED_BG = (249, 231, 228)

def rgb(t): return t

class PDF(FPDF):
    def header(self):
        if self.page_no() == 1: return
        self.set_y(7)
        self.set_font("mono", "", 6.4)
        self.set_text_color(*STEEL)
        self.cell(0, 4, "WARSAW FIVE  \u00b7  SERIAL STUDIO 2D", align="L")
        self.set_x(-74)
        self.set_text_color(*GOLD_D)
        self.cell(60, 4, "AUDIT-01  \u00b7  WERSJA 1.0", align="R")
        self.set_draw_color(*GOLD); self.set_line_width(0.55)
        self.line(14, 12.4, 196, 12.4)
        self.set_text_color(*INK)

    def footer(self):
        if self.page_no() == 1: return
        self.set_draw_color(*GOLD); self.set_line_width(0.4)
        self.line(14, 285.6, 196, 285.6)
        self.set_y(287.4)
        self.set_font("dv", "", 6.2)
        self.set_text_color(*STEEL)
        self.cell(0, 4, "SERIAL STUDIO 2D — Full Capability & Skills Audit  ·  2026-12-06  ·  ga\u0142\u0105\u017a arena/47fbe256-04", align="L")
        self.set_text_color(*GOLD_D)
        self.cell(0, 4, f"Strona {self.page_no()} / 30", align="R")

pdf = PDF(format="A4", unit="mm")
pdf.set_margins(14, 15, 14)
pdf.set_auto_page_break(True, margin=17)
pdf.add_font("dv", "", f"{FD}/DejaVuSans.ttf")
pdf.add_font("dv", "B", f"{FD}/DejaVuSans-Bold.ttf")
pdf.add_font("serif", "B", f"{FD}/DejaVuSerif-Bold.ttf")
pdf.add_font("mono", "", f"{FD}/DejaVuSansMono.ttf")
pdf.set_text_color(*INK)

# ---------- low-level helpers ----------
def cell_text_h(w, text, size, bold=False):
    pdf.set_font("dv", "B" if bold else "", size)
    return pdf.multi_cell(w, size * 0.56, str(text), dry_run=True, output="HEIGHT")

def table(x, y, widths, rows, aligns=None, font=7.3, head_font=7.3,
          fills=None, head_fill=TEAL, head_fg=(255, 255, 255),
          zebra=((255, 255, 255), CREAM), min_h=6.6, pad=1.5, line_h=None):
    """Manual M-cell table with wrapped cells; returns final y."""
    total = sum(widths)
    lh = line_h or font * 0.56
    heights = []
    for i, row in enumerate(rows):
        bold = (i == 0)
        size = head_font if i == 0 else font
        hs = []
        for w, cell in zip(widths, row):
            hs.append(cell_text_h(w - 2 * pad, cell, size, bold))
        heights.append(max(min_h, max(hs) + 2.6))
    cy = y
    for i, row in enumerate(rows):
        xx = x
        for j, (w, cell) in enumerate(zip(widths, row)):
            if i == 0:
                fill, fg, bold = head_fill, head_fg, True
            else:
                fill = zebra[1] if i % 2 == 0 else zebra[0]
                fg, bold = INK, False
                if fills and fills[i]:
                    fill = fills[i]
            pdf.set_fill_color(*fill)
            pdf.set_draw_color(*STEEL)
            pdf.set_line_width(0.25)
            pdf.rect(xx, cy, w, heights[i], style="DF")
            pdf.set_xy(xx + pad, cy + 1.3)
            pdf.set_font("dv", "B" if bold else "", head_font if i == 0 else font)
            pdf.set_text_color(*fg)
            align = (aligns[j] if aligns else "LEFT")
            pdf.multi_cell(w - 2 * pad, lh, str(cell), align=align)
            xx += w
        cy += heights[i]
    pdf.set_text_color(*INK)
    pdf.set_xy(x, cy + 2.2)
    return cy + 2.2

def h1(num, title, y=15.5):
    pdf.set_xy(14, y)
    pdf.set_fill_color(*GOLD)
    pdf.rect(14, y + 0.6, 4.6, 6.2, style="F")
    pdf.set_xy(21.2, y)
    pdf.set_font("dv", "B", 15.5)
    pdf.set_text_color(*INK)
    pdf.cell(0, 7, title)
    pdf.set_draw_color(*GOLD); pdf.set_line_width(0.5)
    pdf.line(14, y + 8.6, 196, y + 8.6)
    pdf.set_y(y + 11.5)

def lead(text, size=8.6, color=STEEL):
    pdf.set_font("dv", "", size)
    pdf.set_text_color(*color)
    pdf.multi_cell(0, size * 0.62, text)
    pdf.ln(1.2)
    pdf.set_text_color(*INK)

def body(text, size=8.0, color=INK, style=""):
    pdf.set_font("dv", style, size)
    pdf.set_text_color(*color)
    pdf.multi_cell(0, size * 0.6, text)
    pdf.ln(0.8)
    pdf.set_text_color(*INK)

def bullets(items, size=8.0, indent=4.2):
    for i, it in enumerate(items):
        pdf.set_x(14 + indent)
        pdf.set_font("dv", "", size)
        pdf.set_text_color(*GOLD_D)
        pdf.cell(4.0, size * 0.6, chr(0x25B8))
        pdf.set_text_color(*INK)
        pdf.multi_cell(0, size * 0.6, it)
        pdf.ln(0.35)

def callout(text, fill=INK, fg=(255,255,255), size=8.4, border=GOLD):
    pdf.set_fill_color(*fill)
    pdf.set_draw_color(*border)
    pdf.set_line_width(0.9)
    pdf.set_font("dv", "B", size)
    pdf.set_text_color(*fg)
    h = cell_text_h(174, text, size, bold=True) + 6.0
    x, y = 14, pdf.get_y()
    pdf.rect(x, y, 182, h, style="DF")
    pdf.set_xy(x + 4, y + 3.0)
    pdf.multi_cell(174, size * 0.62, text, align="L")
    pdf.set_y(y + h + 1.6)
    pdf.set_text_color(*INK)
    pdf.set_line_width(0.25)

def kv_box(x, y, w, h, big, small, fill=TEAL, big_fg=GOLD, small_fg=(255,255,255)):
    pdf.set_fill_color(*fill)
    pdf.set_draw_color(*GOLD); pdf.set_line_width(0.7)
    pdf.rect(x, y, w, h, style="DF")
    pdf.set_xy(x + 3, y + 4)
    pdf.set_font("dv", "B", 16)
    pdf.set_text_color(*big_fg)
    pdf.cell(w - 6, 9, big, align="C")
    pdf.set_xy(x + 3, y + h - 12)
    pdf.set_font("dv", "", 6.9)
    pdf.set_text_color(*small_fg)
    pdf.multi_cell(w - 6, 3.4, small, align="C")
    pdf.set_text_color(*INK)

def img(path, x, y, w=None, h=None):
    pdf.image(os.path.join(ROOT, path) if not path.startswith("/tmp") else path, x=x, y=y, w=w, h=h)

def caption(text):
    pdf.set_font("dv", "", 6.4)
    pdf.set_text_color(*GREY)
    pdf.cell(0, 4, text, align="C")
    pdf.ln(2)
    pdf.set_text_color(*INK)

def chip(ok): return {"ok":("MOŻLIWE", GREEN_BG), "warn":("CZĘŚCIOWO", AMBER_BG), "no":("NIEMOŻLIWE", RED_BG)}[ok]
# =========================================================
# PAGE 1 — cover
# =========================================================
pdf.add_page()
pdf.set_fill_color(*INK); pdf.rect(0, 0, 210, 297, style="F")
# gold frame
pdf.set_draw_color(*GOLD); pdf.set_line_width(1.4); pdf.rect(7, 7, 196, 283)
pdf.set_line_width(0.35); pdf.rect(9.5, 9.5, 191, 278)
# scene image
img("assets/img/scenes/scene-01-the-night-tram.png", 14, 86, w=182, h=76.4)
pdf.set_draw_color(*GOLD); pdf.set_line_width(0.8); pdf.rect(14, 86, 182, 76.4)
pdf.set_xy(14, 82.5); pdf.set_font("dv", "", 6.6); pdf.set_text_color(*GOLD)
pdf.cell(0, 4, "ISTNIEJĄCA ORYGINALNA GRAFIKA  ·  scene-01-the-night-tram.png  ·  1600×672  ·  " "NIEGENEROWANA NA POTRZEBY TEGO RAPORTU", align="C")
# wordmark
pdf.set_xy(14, 26); pdf.set_font("mono", "", 8.2); pdf.set_text_color(*GOLD)
pdf.cell(0, 5, "W A R S A W   F I V E", align="C")
pdf.set_xy(14, 36); pdf.set_font("serif", "B", 37); pdf.set_text_color((255, 255, 255))
pdf.cell(0, 16, "SERIAL STUDIO 2D", align="C")
pdf.set_xy(14, 55); pdf.set_font("dv", "B", 13.2); pdf.set_text_color(*GOLD)
pdf.cell(0, 7, "FULL CAPABILITY & SKILLS AUDIT", align="C")
pdf.set_xy(14, 63.5); pdf.set_font("dv", "", 8.6); pdf.set_text_color(*MIST)
pdf.cell(182, 5, "Audyt zdolności i narzędzi przed projektem zautomatyzowanej", align="C")
pdf.set_xy(14, 68.5)
pdf.cell(182, 5, "produkcji animowanego serialu 2D", align="C")
# meta strip
pdf.set_fill_color(*TEAL); pdf.rect(14, 176, 182, 24.5, style="F")
pdf.set_draw_color(*GOLD); pdf.set_line_width(0.6); pdf.rect(14, 176, 182, 24.5)
meta = [("DOKUMENT", "AUDIT-01 · wersja 1.0"), ("DATA", "2026-12-06"), ("REPOZYTORIUM", "adrianmikigo-cloud/04"), ("GAŁĄŹ", "arena/47fbe256-04")]
mw = 182 / 4
for i, (k, v) in enumerate(meta):
    x = 14 + i * mw
    if i: pdf.line(x, 180, x, 196)
    pdf.set_xy(x + 2, 180); pdf.set_font("dv", "", 5.8); pdf.set_text_color(*GOLD)
    pdf.cell(mw - 4, 4, k, align="C")
    pdf.set_xy(x + 2, 186); pdf.set_font("dv", "B", 7.6); pdf.set_text_color((255,255,255))
    pdf.multi_cell(mw - 4, 3.6, v, align="C")
# config strip
pdf.set_xy(14, 207); pdf.set_font("dv", "B", 7.2); pdf.set_text_color(*GOLD)
pdf.cell(0, 4.6, "KONFIGURACJA PRODUKCJI", align="C")
pdf.set_xy(14, 212.5); pdf.set_font("dv", "B", 6.9); pdf.set_text_color(*PAPER)
pdf.cell(182, 4.2, "HYBRID 2D   ·   ODCINEK 1–3 MIN   ·   AUTOMATYZACJA: WYMAGANA ZGODA", align="C")
pdf.set_xy(14, 217.5)
pdf.cell(182, 4.2, "ARTWORK: ISTNIEJĄCA GENEROWANA GRAFIKA   ·   PRIORYTET: KONSYSTENCJA POSTACI", align="C")
pdf.set_xy(14, 236); pdf.set_font("dv", "", 7.2); pdf.set_text_color(*MIST)
pdf.cell(0, 4.5, "Przygotowano w Arena.ai Agent Mode · GitHub connected · tylko odczyt — zero modyfikacji plików produkcyjnych", align="C")
pdf.set_xy(14, 252); pdf.set_font("dv", "B", 8.4); pdf.set_text_color(*GOLD)
pdf.cell(0, 5, "STATUS: TYLKO RAPORT — IMPLEMENTACJA WYMAGA TWOJEJ ZGODY", align="C")

# =========================================================
# PAGE 2 — contents + document control
# =========================================================
pdf.add_page()
h1("", "Spis treści i kontrola dokumentu")
lead("Każda sekcja odpowiada jednemu punktowi zlecenia audytu. Tabele zostały złożone tak, aby kluczowe decyzje i liczby były widoczne na pierwszy rzut oka; kolorami oznaczono werdykty (zielony — możliwe, bursztyn — częściowo, czerwień — niemożliwe z obecnych zasobów).")

y = table(14, pdf.get_y(), [30, 46, 106], [
    ["POLE", "WARTOŚĆ", "ZNACZENIE"],
    ["Dokument", "AUDIT-01 · v1.0", "Jedyny artefakt tego etapu; generator: tools/build_audit_pdf.py"],
    ["Data audytu", "2026-12-06", "Stan licencji i narzędzi na dzień audytu — re-check przed Phase 2"],
    ["Repozytorium", "adrianmikigo-cloud/04", "WARSAW FIVE — statyczny portfolio + asset hub"],
    ["Gałąź robocza", "arena/47fbe256-04", "Odgałęziona od 1d3fc59 (main, merge PR #8)"],
    ["Tryb pracy", "Read-only", "0 instalacji, 0 wygenerowanych grafik, 0 commitów do main, 0 publikacji"],
    ["Podstawa", "npm registry · PyPI · strony licencji", "Wszystkie fakty zewnętrzne mają źródło w sekcji 26 i 29"],
], font=6.6, head_font=6.8)

body("Spis treści", size=8.2, color=GOLD_D, style="B")
toc = [
 ("01–02", "Weryfikacja skilli, instrukcji repozytorium i integracji Arena"),
 ("03",    "Sandbox: narzędzia obecne, brakujące i bariery instalacyjne"),
 ("04",    "Instalowalne biblioteki i ich licencje"),
 ("05",    "External services — co wymaga konta (i czego używamy)"),
 ("06–09", "Matryce zdolności: postać · scena · produkcja video · render MP4"),
 ("10–13", "Analiza istniejącej grafiki i konwencje nazw / ramek"),
 ("14–16", "Darmowy workflow produkcyjny + bramki zgody (APPROVAL REQUIRED)"),
 ("17–18", "Rekomendowany stack technologiczny"),
 ("19–20", "Ograniczenia i ryzyka techniczne"),
 ("21–22", "Proponowana architektura repozytorium"),
 ("23–25", "Rekomendowane następne kroki + 6 decyzji do podjęcia"),
 ("26–30", "Źródła, weryfikacje niepomyślne i podsumowanie"),
]
yy = pdf.get_y()
for a, b in toc:
    pdf.set_x(20); pdf.set_font("mono", "", 7.6); pdf.set_text_color(*GOLD_D)
    pdf.cell(14, 5.4, a)
    pdf.set_font("dv", "", 7.6); pdf.set_text_color(*INK)
    pdf.cell(0, 5.4, b)
    pdf.ln(5.55)
body("Kolory i ikony użyte w tabelach:", size=7.6, style="B", color=STEEL)
y = table(14, pdf.get_y(), [44, 44, 94], [
    ["SYMBOL", "KOLOR", "ZNACZENIE"],
    ["MOŻLIWE", "zielony", "Da się zrobić z obecnych assetów / dostępnych narzędzi"],
    ["CZĘŚCIOWO", "bursztyn", "Da się w ograniczonym zakresie (patrz kolumna Ograniczenie)"],
    ["NIEMOŻLIWE", "czerwień", "Wymagałoby nowej grafiki / warstw / praw — poza audytem"],
], font=6.6, head_font=6.8)

# =========================================================
# PAGE 3 — executive summary
# =========================================================
pdf.add_page()
h1("", "Streszczenie zarządcze")
lead("Krótko: zasoby WARSAW FIVE są wystarczające do produkcji HYBRYD 2D w stylu motion-comics — montażu z istniejących plate’ów, Ken Burns, swap-ów ekspresji i cut-inów — z pełną, darmową ścieżką preview w przeglądarce i opcjonalnym renderem MP4 po Twojej zgodzie. Nie jest możliwa pełna animacja szkieletowa ani lip-sync: nie istnieją wycięte warstwy (wszystkie PNG są nieprzezroczyste), nie ma ani jednej pozycji buzi (viseme), a repozytorium nie zawiera żadnego pliku audio ani wideo.")

yy = pdf.get_y() + 1
kv_box(14, yy, 57, 34, "0", "zainstalowanych skilli w repo (zweryfikowano: brak SKILL.md, skills/, .agents/)", TEAL)
kv_box(76.5, yy, 57, 34, "176 / 390 MB", "oryginalnych PNG z kompletem derivatów WebP (176/176, test check_assets.mjs: PASS)", TEAL)
kv_box(139, yy, 57, 34, "11 / 28", "zdolności w pełni możliwych; 11 częściowych; 6 niemożliwych z obecnych assetów", TEAL)

pdf.set_y(yy + 42)
body("Co mówią liczby", size=8.2, style="B", color=GOLD_D)
bullets([
 "Scenariusz jest gotowy na animację: 12 odcinków, 40 scen, ~209 kwestii dialogowych — gotowy materiał pod episode.json i napisy .vtt.",
 "Grafika: 37 scen, 25 keyframe’ów, 20 lokacji, 5 pełnych postaci × (portret/full-body/turnaround/poses/ekspresje) + 23 kadry akcji + 17 act-frame’ów — wszystko oryginalne, wszystkie sRGB, bez kanału alfa.",
 "ZERO audio, ZERO wideo, ZERO napisów w repozytorium — cały pipeline audio/napisów trzeba zaprojektować.",
 "Render hi-res: brak ffmpeg w sandbox; Remotion 4.0.548 (licencja niestandardowa) lub ffmpeg-static (GPL-3.0) — oba po Twojej zgodzie.",
], size=7.6)

body("Werdykt w jednym zdaniu", size=8.2, style="B", color=GOLD_D)
callout("WARSAW FIVE może powstać jako HYBRID 2D „kino z motion-comics” co najmniej na poziomie aprobowanego animaticu i odcinka 1–3 min; obietnice szkieletowej animacji postaci lub automatycznego lip-sync byłyby nieuczciwe wobec obecnych zasobów.", fill=TEAL, fg=(255,255,255), size=8.6)
body("Naiważniejsze rozjazdy względem intuicji: (1) „2D” ≠ „animowane jak anime” — to jest kinowideo oparte na plate’ach; (2) „darmowe” tak w sandboxie i na Pages, warunkowo przy Remotion; (3) priorytet konsystencji postaci jest realny — bo plan zakłada 0 zmian w istniejącej grafice.", size=7.6, color=STEEL)

# =========================================================
# PAGE 4 — scope, config, method
# =========================================================
pdf.add_page()
h1("0", "Zakres, konfiguracja i metoda audytu")
body("Konfiguracja produkcji (z briefu — niewzruszalna dla tego audytu):", size=8.0, style="B", color=GOLD_D)
y = table(14, pdf.get_y(), [52, 130], [
    ["PARAMETR", "WARTOŚĆ"],
    ["Styl animacji", "HYBRID 2D — mieszanka pełnych ujęć plate + motion-comics; nie paper-cutout, nie puppet"],
    ["Długość odcinka", "1–3 minuty (override oryginalnego formatu 22 min × 12 — audyt respektuje nowy brief)"],
    ["Automatyzacja", "APPROVAL REQUIRED — żaden krok nie wykonuje się bez Twojej zgody; gałęzie i PR zamiast main"],
    ["Artwork", "EXISTING GENERATED GRAPHICS — 0 regeneracji, 0 „poprawek”, 0 podmian; 100% istniejące assety"],
    ["Priorytet", "CHARACTER CONSISTENCY — plan zakłada niezmienność oryginalnych grafik postaci"],
], font=6.7, head_font=6.9)

body("Pięć rozróżnień, których domagał się brief — i których trzymam się w tabelach:", size=8.0, style="B", color=GOLD_D)
y = table(14, pdf.get_y(), [44, 138], [
    ["KATEGORIA", "DEFINICJA W TYM DOKUMENCIE"],
    ["1. Wbudowane Arena", "Działa teraz, bez instalacji: generowanie/edycja obrazów, speech synthesis, web search, file/shell/git/gh, connectors"],
    ["2. Zainstalowane skille", "Proceduralne instrukcje agenta w repo — ZERO takich plików znaleziono (sekcja 6)"],
    ["3. Narzędzia sandbox", "Node 22, npm 10.9, Python 3.11 (venv), ImageMagick 6.9, git, gh — pełna lista w sekcji 3"],
    ["4. Instalowalne", "npm/PyPI dostępne (pomijając apt) — Remotion, GSAP, PixiJS… — dopiero po zgody (sekcje 4, 11)"],
    ["5. Zewnętrzne / konto", "ElevenLabs, AI video, Spine — wymagające rejestracji; w tym projekcie NIEużywane (sekcja 5)"],
], font=6.5, head_font=6.7)

body("Zależności decyzyjne (od czego zależy co):", size=8.0, style="B", color=GOLD_D)
y = table(14, pdf.get_y(), [46, 136], [
    ["DECYZJA", "ZALEŻY OD"],
    ["D1 (Remotion)", "Kwalifikacji licencyjnej — osoba prywatna / ≤3 osoby / non-profit (str. 26)"],
    ["D3 (głos)", "Wyniku audycji 2 kandydatów × 5 ról i dostępności PL voice-id"],
    ["D4 (sufit stylu)", "Akceptacji motion-comics — warunkuje CAŁY creative direction P0–P3"],
    ["D6 (e2e fix)", "Żadnej innej — izolowana zmiana test-only, 60 sekund pracy"],
], font=6.2, head_font=6.4)
body("Metoda i dowody (wszystko weryfikowalne):", size=8.0, style="B", color=GOLD_D)
bullets([
 "find/ls/grep po repo: struktura, SKILL.md/AGENTS.md/skills/ — brak; .github/ zawiera wyłącznie pages.yml.",
 "git status/log: gałąź czysta, HEAD = 1d3fc59 (merge PR #8); 467 MB historii w .git; working tree 469 MB.",
 "identify/convert (ImageMagick): wymiary ramek; alpha=False na próbkach (full-body, scene, turnaround); rogi pełnokolorowe malowane.",
 "tools/check_assets.mjs uruchomiony: „176/176 declared images complete”.",
 "npm view / curl: dostępność i wersje (Remotion 4.0.548, ffmpeg-static 5.3.0, puppeteer 26.0.0, playwright 1.65.2).",
 "apt/pip: deb.debian.org niedostępny (curl 000); pip PEP-668 — system zablokowany, venv działa; pip tylko w /tmp/pdfenv na potrzeby tego PDF-a.",
], size=7.3)
# =========================================================
# PAGE 5 — repository at a glance
# =========================================================
pdf.add_page()
h1("", "Repozytorium w skrócie — co znaleziono")
lead("Repozytorium to statyczny portfolio WARSAW FIVE (GitHub Pages), ale równocześnie asset-hub z kompletem grafik. To atut: jedynym źródłem prawdy o assetach jest project.json + image-manifest.json, a produkcja odcinków może się do nich odwoływać po stable slugach.")
y = table(14, pdf.get_y(), [46, 30, 106], [
    ["ELEMENT", "ROZMIAR", "ROLA W PRODUKCJI"],
    ["README.md", "31 KB", "Dokumentacja świata, cast tables — podstawa checklist consistency"],
    ["SCENARIO.md / SCENARIUSZ.md", "62 / 64 KB", "12 odcinków, 40 scen, ~209 kwestii — source of truth dialogu"],
    ["WORKFLOW.md", "16 KB", "Style DNA, palette lock, frame presets — źródło ramki 2.39:1@24fps"],
    ["index.html + site.js", "23 KB / 85 KB", "Statyczny Pages; nawigacja #hash; bez build-stepu i bez dependencji"],
    ["assets/data/project.json", "9 KB", "5 głównych + 8 supporting characterów, palety, file refs — anchor konsystencji"],
    ["assets/js/image-manifest.json", "70 KB", "176 wpisów z wymiarami i ścieżkami derivatów — walidacja referencji"],
    ["assets/img/", "390 MB", "176 oryginalnych PNG — NIE ruszać; odczyt tylko"],
    ["assets/img-webp/ + thumbs/", "20 + 19 MB", "176 WebP + 352 miniatury — lżejsza ścieżka do preview w przeglądarce"],
    ["assets/media/acts/", "17 PNG + README", "Przykładowe act-frame’y (2,0–2,9 MB); dowód że folder jest gotów na MP4"],
    ["tools/ + tests/", "4 PY + 1 MJS", "build_assets / build_media / build_scenario / fit_frame / check_assets.mjs"],
    [".github/workflows/pages.yml", "—", "Jedyny workflow: python tools/build_media.py → deploy Pages z main"],
], font=6.4, head_font=6.6)

body("Integralność assetów (test uruchomiony, nie tylko czytany):", size=8.0, style="B", color=GOLD_D)
callout("tools/check_assets.mjs → „176/176 declared images complete. No missing files, no orphan derivatives.” — manifest i dyski są spójne.", fill=GREEN_BG, fg=(20,60,30), border=GREEN)
callout("KONTRAKT: każde ujęcie w episode.json odwołuje się do assetów wyłącznie przez manifest — check_episode.mjs zatrzyma render przy SAMEJ jednej złej ścieżce. Zero swobodnych pathów w pipeline.", fill=TEAL, fg=(255,255,255))
body("Uwagi integralności: .git zajmuje 467 MB z 469 MB repozytorium (historii nie da się „odchudzić” bez force-pusha — POZA GRANICAMI zgody). tests/e2e.mjs ma zakodowaną ścieżkę /home/user/01/IMAGE-STUDIO/node_modules/jsdom/…, która w tym sandboxie nie istnieje — test nie zadziała bez naprawy (patrz ryzyko R8).", size=7.3, color=STEEL)

# =========================================================
# PAGE 6 — §1 skills inventory = 0
# =========================================================
pdf.add_page()
h1("1", "Inwentarz skilli — zweryfikowane ZERO")
lead("Brief wymagał sprawdzenia konkretnych lokalizacji. Wynik nie jest domniemaniem — każdy wiersz pochodzi z wyszukiwania w tym repozytorium i z tej sesji.")
y = table(14, pdf.get_y(), [58, 66, 58], [
    ["SZUKANE (wzór briefu)", "WYNIK", "DOWÓD / ZAKRES"],
    ["skills/", "BRAK", "find -type d nazwa skills — żadnych trafień w drzewie"],
    [".skills/", "BRAK", "find / -path „*.skills*” — tylko systemowe katalogi cache, żadnych SKILL"],
    [".agents/skills/", "BRAK", "Rekurencyjne wyszukiwanie fail — katalog nie istnieje"],
    ["SKILL.md (dowolna ścieżka)", "BRAK", "find -iname „SKILL.md” — zero; find -iname „AGENTS.md” — zero"],
    ["AGENTS.md / CLAUDE.md / .cursorrules", "BRAK", "Pełny skan repo pod te nazwy — bez rezultatu"],
    [".github/", "1 PLIK", "Wyłącznie workflows/pages.yml — CI deploy, nie instrukcja agenta"],
    ["MCP server / media tools", "BRAK", "Lista connectorów: gmail, google_calendar, vercel — żaden nie oferuje audio/wideo/obraz"],
    ["Instrumenty agenta tej sesji", "INWENTARYZOWANE", "read/write/edit/bash/glob/grep, image gen+edit, generate_speech, web_search/fetch, connectors — sekcja 7"],
], font=6.4, head_font=6.6)

callout("ZAINSTALOWANE SKILLE: 0 — zweryfikowane, nie domyślane. Każda rekomendacja w tym audycie zakłada wyłącznie narzędzia z tego profilu; żadna „magiczna” procedura agenta nie zostanie zmyślnie powołana do życia.", fill=INK, fg=(255,255,255))

body("Instrukcje repozytorium, które DE FACTO istnieją i są wiarygodne:", size=8.0, style="B", color=GOLD_D)
bullets([
 ".github/workflows/pages.yml — deploy: python tools/build_media.py, potem upload ./ na GitHub Pages z main. To jedyny zautomatyzowany krok publikacji; gałąź robocza go nie wyzwala.",
 "tools/check_assets.mjs — kontrakt integralności assetów (176/176 PASS) — wzorzec dla przyszłego check_episode.mjs.",
 "WORKFLOW.md — proceduralny playbook 6 kroków (round → bible → scripts → generation → review → approval package) z klauzą „nothing ships without approval” — bezpośrednio reusable jako gate policy w pipeline.",
 ".gitignore — ignoruje node_modules/, package.json, package-lock.json — repo nie ma i ignoruje manifesty npm; każdy renderer musi żyć POZA zależnościami produkcyjnymi lub z jawną zgodą.",
], size=7.4)
body("Wniosek operacyjny: cały „system” ma być deterministyczny i oparty na plikach (JSON + HTML + Python/Node stdlib), a nie na ukrytych instrukcjach agenta — bo ich tu nie ma.", size=8.0, color=STEEL)

# =========================================================
# PAGE 7 — §1 built-in Arena capabilities
# =========================================================
pdf.add_page()
h1("1", "Wbudowane możliwości Arena (bez instalacji)")
lead("To jedyna kategoria, która „po prostu działa”. Każdy wiersz: status, czego dotyczy i czy używa się go w planie. Kolumna „Użycie w planie” odzwierciedla konfigurację: APPROVAL REQUIRED i 0 nowych grafik.")
y = table(14, pdf.get_y(), [46, 26, 110], [
    ["MOŻLIWOŚĆ", "STATUS", "ZASTOSOWANIE W PLANIE"],
    ["Generowanie obrazów", "DOSTĘPNE", "WYKLUCZONE zasadą — „Do not generate new artwork”; ew. tylko diagramy/wykresy (matplotlib) i NIGDY postacie"],
    ["Edycja obrazów", "DOSTĘPNE", "Analogicznie wykluczona dla artworku; dozwolona dla drobnych grafik UI raportu (ten PDF)"],
    ["Speech synthesis (TTS)", "DOSTĘPNE", "add_voice (audycja 5 głosów) → generate_speech; ~209 kwestii ≈ 17–18 linii/odcinek; ~14 s–1,75 min na klip"],
    ["Voice audition", "DOSTĘPNE", "2 kandydatów na głos, wybór usera, stabilne voice-id na wszystkie części narracji"],
    ["Web search / fetch", "DOSTĘPNE", "Zweryfikowane licencje Remotion/Rive/ffmpeg (sekcja 29); NIE do wyszukiwania „jak coś zrobić” zamiast tego PDF-a"],
    ["File / shell / git / gh", "DOSTĘPNE", "Jedyny kanał wykonawczy; gh zalogowany jako adrianmikigo-cloud (GH_TOKEN)"],
    ["GitHub Issues/PR", "DOSTĘPNE (gh)", "Bramka akceptacji: PR per odcinek; komentarze PR = decyzje dopuszczające/odrzucające"],
    ["GitHub Pages deploy", "DOSTĘPNE", "Istniejący workflow — deploy tylko z main; na gałęzi preview bez publikacji"],
    ["Generowanie MP4/video", "BRAK", "Arena nie renderuje wideo; output = pliki + preview HTML"],
    ["Montaż audio/wideo", "BRAK", "Brak NLE/DAW w sandbox; do montażu — Remotion/ffmpeg po zgodzie lub lokalnie"],
], font=6.3, head_font=6.5)

callout("Koszt Arena w tym projekcie: speech synthesis ≈ 209 klipów łącznie (może zużyć kredyty sesyjne) — audycja głosów OBOWIĄZKOWA przed jakąkolwiek produkcją; reszta operacji (search, git, pliki) bez kosztu kredytowego.", fill=TEAL, fg=(255,255,255))
body("Koszt głosowy w liczbach (szacunkowy, przed audycją):", size=8.0, style="B", color=GOLD_D)
y = table(14, pdf.get_y(), [56, 40, 86], [
    ["PARAMETR", "WARTOŚĆ", "UWAGA"],
    ["Kwestii dialogowych", "~209", "SCENARIO.md; avg 1,7 linii/scena · 17/odcinek"],
    ["Klipów TTS łącznie", "~209 + 12 stingerów", "Tytuł odcinka + „coming next” ≈ 221"],
    ["Średnia długość klipu", "8–12 s", "1 klip ≤ 1,75 min — limit 1500 znaków/wywołanie"],
    ["Odsłuch po Twojej stronie", "~45 min", "To jest TWIÓJ czas — jedyny nieodzyskiwalny koszt"],
], font=6.2, head_font=6.4)
body("Wyraźnie poza zasięgiem Arena: montaż wizualny, korekcja koloru, mastering audio, enkoder h264, upload do Pages z innej gałęzi niż main. To wszystko ląduje w sekcjach 4–5 i 15.", size=7.6, color=STEEL)

# =========================================================
# PAGE 8 — connectors
# =========================================================
pdf.add_page()
h1("2", "Integracje i konektory — co faktycznie podłączone")
lead("Wszystkie trzy konektory są „enabled” i zbadane przez list_connector_tools. Żaden z nich nie służy do produkcji mediów; ich rola to dystrybucja i komunikacja — co pasuje do gate-policy, nie do renderu.")
y = table(14, pdf.get_y(), [30, 24, 54, 74], [
    ["KONEKTOR", "STAN", "CO NAPRAWDĘ OFERUJE", "WERDYKT DLA SERIALU"],
    ["gmail", "enabled", "~30 narzędzi: messages, threads, drafts, labels, attachments, search, send", "WYSYŁKA decyzji/raportów; NIE generuje treści; link do PR w mailu zamiast założeń"],
    ["google_calendar", "enabled", "~40 narzędzi: events, calendars, free/busy, ACLs (read/write)", "OPCJONALNE: sloty rytualne „review nights” po każdym odcinku — tylko na Twoje życzenie"],
    ["vercel", "enabled", "~60 narzędzi: projects, deployments, domains, env, logs, aliases", "REDUNDANTNE: Pages już hostuje site; Vercel tylko gdybyś chciał osobny preview env — nie proponuję"],
    ["GitHub (gh)", "ZALOGOWANY", "repo, PR, issues, checks, releases — pełen pipeline code review", "KRĘGOSŁUP approval gate; PR per odcinek + label „approved” jako twarda bramka"],
], font=6.3, head_font=6.5)

body("Jak płynie decyzja w GitHub (jedyny kanał decyzyjny):", size=8.0, style="B", color=GOLD_D)
y = table(14, pdf.get_y(), [14, 168], [
    ["KROK", "CO SIĘ DZIEJE"],
    ["1", "Sandbox pushuje gałąź arena/47fbe256-04 z preview HTML + check_episode PASS → otwiera PR z szablonem approval-request."],
    ["2", "Ty otwierasz Pages? Nie — Pages jeszcze NIE buduje z gałęzi. Otwierasz raw preview z PR-attachments lub lokalny plik; decyzja w komentarzu PR („approved” / „needs-rework: …”)."],
    ["3", "Po „approved” i G4: MP4 render lokalny/CI → dopinamy do draft Release; merge do main WYŁĄCZNIE po Twoim " + "„tak” D5/G5."],
], font=6.2, head_font=6.4)
body("Czego NIE ma w konektorach (ważne):", size=8.0, style="B", color=GOLD_D)
bullets([
 "Brak Notion/Slack/Discord — decyzje nie będą zakładane na czacie; jedyny kanał decyzji to GitHub PR + ta prezentacja.",
 "Brak Strava-like „render” konektora — nie da się wywołać Remotion w chmurze z tego poziomu bez własnego CI (propozycja G4/CI w sekcji 23).",
 "Vercel nie zastąpi lokalnego renderu MP4 — to hosting, nie renderer.",
], size=7.5)
body("Praktyczna implikacja: komunikacja produkcyjna może płynąć w 100% przez GitHub (PR, issues, labels) bez jakichkolwiek płatnych usług — zgodnie z wymogiem darmowego workflow.", size=7.6, color=STEEL)

# =========================================================
# PAGE 9 — §2 tools & system sandbox
# =========================================================
pdf.add_page()
h1("3", "Narzędzia systemowe sandbox — obecne i brakujące")
body("OBECNE (zweryfikowane komendami):", size=8.0, style="B", color=GOLD_D)
y = table(14, pdf.get_y(), [34, 26, 122], [
    ["NARZĘDZIE", "WERSJA", "ZNACZENIE"],
    ["Node.js", "v22.22.3", "Runtime dla rendererów JS (GSAP/PixiJS) i Remotion po instalacji"],
    ["npm", "10.9.8", "registry.npmjs.org osiągalny (HTTP 200) — instalacja możliwa, nie wolno bez zgody"],
    ["Python", "3.11.2", "stdlib 100% w build_*.py; pip PEP-668 → venv w /tmp działa (sprawdzone, tylko na ten PDF)"],
    ["ImageMagick", "6.9.11", "identify/convert — wymiary, kadry, corner-pixel forensics, klatki contact-sheet"],
    ["git", "2.x", "Pełna kontrola wersji; gałąź robocza czysta"],
    ["gh (GitHub CLI)", "2.23.0", "Auth jako adrianmikigo-cloud; PR/checks/releases — ścieżka publikacji po zgodzie"],
], font=6.4, head_font=6.6)

body("BRAKUJĄCE (zweryfikowane „command not found” / apt):", size=8.0, style="B", color=GOLD_D)
y = table(14, pdf.get_y(), [34, 26, 122], [
    ["NARZĘDZIE", "STATUS", "KONSEKWENCJA"],
    ["ffmpeg / ffprobe", "BRAK", "Brak lokalnego enkodera — MP4 wymaga Remotion (własny bin) lub ffmpeg-static (npm)"],
    ["Blender / Krita / OpenToonz", "BRAK", "Brak riggingu i frame-by-frame; rekomendacje: nie planować automatyzacji nimi"],
    ["Inkscape / rsvg-convert", "BRAK", "Brak CLI do SVG→PDF/PNG — SVG animacje tylko w przeglądarce (preview OK)"],
    ["Chromium / Firefox", "BRAK", "Brak headless testów Canvas/WebGL; e2e tylko przez jsdom (i jest zepsuty — R8)"],
    ["sox / espeak / lame", "BRAK", "Brak lokalnego TTS/audio — jedyna droga: Arena speech albo Twoja maszyna (Piper)"],
    ["GPU / CUDA", "BRAK (2 vCPU)", "Brak sprzętowej akceleracji — render frame-by-frame będzie wolniejszy niż na desktopie"],
    ["apt (deb.debian.org)", "NIEDOSTĘPNY", "curl → 000 (timeout); apt-cache: Candidate (none) — brak drogi systemowej bez zmian w sieci"],
], font=6.4, head_font=6.6)

body("Co uruchomimy w sandboxie w P0 BEZ ŻADNEJ instalacji:", size=8.0, style="B", color=GOLD_D)
bullets([
 "git diff/commit/push na gałąź roboczą; PR przez gh; check_assets.mjs re-run po każdej zmianie; build_media.py re-run (stdlib only).",
 "Generowanie episode.json, captions.vtt, shot-list markdown — czysty Python/Node stdlib.",
 "Walidacja refów vs image-manifest.json (pełne 176/176 już PASS) i symulacja timingów.",
 "Preview player.js + GSAP-z-vendored GSAP — Pages renderuje bez buildu; Canvas 2D działa w każdej przeglądarce 2020+.",
], size=7.4)
callout("Wniosek: sandbox nadaje się do analizy, generowania specyfikacji (JSON), preview HTML i git — NIE nadaje się do finalnego enkodu i nie do riggingu. Enkod ląduje w Remotion (Node) lub na Twoim komputerze.", fill=TEAL, fg=(255,255,255))

# =========================================================
# PAGE 10 — §4 installable libraries
# =========================================================
pdf.add_page()
h1("4", "Biblioteki instalujące się (licencje zweryfikowane)")
lead("Dostępność: npm view i PyPI/files.pythonhosted.org odpowiadają. NIC z tej tabeli nie zostało zainstalowane w tym repo. Kolumna „Licencja” to fakt sprawdzony w źródłach (sekcja 29), nie z pamięci.")
y = table(14, pdf.get_y(), [33, 22, 30, 97], [
    ["PAKIET", "WERSJA", "LICENCJA", "UWAGA"],
    ["remotion / @remotion/cli", "4.0.548", "NON-STANDARD", "Free: osoby prywatne, ≤3 osoby, non-profit, evaluation. Inaczej $25/mies./seat lub $0.01/render (min $100/mies.) — patrz R3, str. 26–27"],
    ["ffmpeg-static", "5.3.0", "GPL-3.0", "Binarka GPL (ffmpeg 6.1.1, --enable-gpl); OK internal, NIE redistrybuować binarki"],
    ["puppeteer", "26.0.0", "Apache-2.0", "Pobiera Chrome-headless-shell (~150–250 MB) przy install — approve przed P2"],
    ["playwright", "1.65.2", "Apache-2.0", "Alternatywa do e2e/caption screenshots; zastąpiłby jsdom (naprawa R8)"],
    ["sharp", "0.35.6", "Apache-2.0", "Szybkie WebP/JPEG resize'y z Node — opcjonalne; PIL w venv już wystarczył do WebP"],
    ["node-canvas", "3.2.3", "MIT", "Natywny binding (cairo) — ryzyko build-failure w Debian sandbox bez libcairo-dev"],
    ["gsap", "3.15.1", "FREE (WSZYSTKIE)", "Od Webflow GSAP jest darmowy także komercyjnie — preferowany tween w preview"],
    ["pixi.js", "8.23.0", "MIT", "WebGL-backed sprite renderer — lepszy parallax gdybyśmy kiedyś segmenowali"],
    ["three", "0.187.0", "MIT", "Tylko gdyby potrzebny prawdziwy 3D/2.5D depth — niepotrzebny w motion-comics"],
    ["@rive-app/canvas", "2.57.1", "runtime MIT", "Runtime darmowy; EDITOR zamknięty (free = pliki publiczne; private = płatne); brak viseme w artworku → Rive nie rozwiąże lip-sync"],
    ["Pillow + numpy", "venv", "HPND / BSD", "Jedyny zestaw do alteracji pixeli (boksy, crop, contact sheets) — w /tmp/pdfenv tylko"],
    ["OpenToonz / Krita / Blender", "app", "BSD / GPL / GPL", "Darmowe, ale GUI-owe i ręczne — NIE są automatyzowalne w CI ani tu"],
], font=5.9, head_font=6.2)
body("Zasada: nic z tej tabeli nie trafia do repo bez Twojego " + "\u201etak” G2 (str. 23). Renderowane preview pozostanie oparte o CDN-free, vendored pliki (GSAP lokalnie), żeby Pages działały offline i bez keyi.", size=7.3, color=STEEL)
# =========================================================
# PAGE 11 — §5 external services
# =========================================================
pdf.add_page()
h1("5", "Usługi zewnętrzne (konto / API key) — i czemu nie")
lead("Brief wymaga, by oddzielić to, co wymaga rejestracji, od reszty. Zestawienie jest kompletne względem popularnych opcji; kolumna „używamy?” zakłada ograniczenia HYBRID 2D + consistency + zero opłat.")
y = table(14, pdf.get_y(), [34, 22, 22, 104], [
    ["USŁUGA", "KOSZT", "KONTO / KLUCZ", "WERDYKT + POWÓD"],
    ["ElevenLabs / OpenAI TTS / Azure Speech", "$$ / subsk.", "wymagane", "NIE — płatne; Arena speech wystarcza na P0 (209 kwestii); Piper (OSS, lokalny) jako free alternatywa"],
    ["Google Cloud TTS / AWS Polly", "$ po free-tier", "wymagane", "NIE — to samo; dodaj kłopoty z kluczem w publicznym Pages"],
    ["Runway Gen-4 / Kling / Luma / Pika / Hedra", "$$–$$$", "wymagane", "NIE — generuje NOWY wygląd postaci (łamie CHARACTER CONSISTENCY), każdy klip kłócony z oryginałem"],
    ["Live2D / Spine (rigging płatny)", "$$$", "wymagane", "NIE — wymaga sprite-cutout; nie istnieją (alpha=False); cykl P0 bez nich"],
    ["Sync.live / Rhubarb Lip Sync", "free/open", "lokalne", "CZĘŚCIOWO — Rhubarb OSS działa offline, ale brak viseme sprites w artworku → wynik to pusty gest; nie udajemy"],
    ["Cloud render farms (Remotion Lambda, Runway)", "$", "wymagane", "NIE na start — propozycja G4: GitHub Actions zamiast (2 000 min/mies. free private; unlimited public)"],
    ["Suno/Udio music", "$$", "wymagane", "NIE — brak potrzebnej ścieżki; ciszy/proceduralny room-tone w Canvas; legalna muzyka osobna decyzja"],
    ["GitHub Releases (draft assets)", "free", "brak dodatk.", "TAK — przyszłe MP4 hostowane jako release assets (poza limitem Pages) — po zgodzie G4/G5"],
], font=6.1, head_font=6.3)

callout("ZASADA: żadna płatna usługa nie jest wymagana do P0 ani P1. Każda, przy której pojawi się „tak”, wymaga osobnej zgody i pozycji w tym dokumencie.", fill=INK, fg=(255,255,255))
body("Ujawnione koszty niezerowe (wszystkie akceptowalne, jeśli świadome): (1) Arena speech — kredyty sesyjne za ~209 klipów; (2) GitHub Minutes — tylko jeśli zgodzisz się na CI render; (3) Twój czas — to jedyna „waluta”, której nie da się zautomatyzować.", size=7.4, color=STEEL)

# =========================================================
# PAGE 12 — §3 matrix A: character
# =========================================================
pdf.add_page()
h1("3A", "Matryca zdolności — animacja postaci")
y = table(14, pdf.get_y(), [32, 24, 64, 62], [
    ["ZDOLNOŚĆ", "WERDYKT", "METODA Z ISTNIEJĄCYCH ASSETÓW", "OGRANICZENIE / RYZYKO"],
    ["Rigging szkieletowy (bones)", "NIEMOŻLIWE", "Brak wyciętych części; full-body to jednopłaszczyznowe PNG z malowanym tłem — nic do związania", "Wymagałoby segmentacji (Krita/OpenToonz, ręcznie, godziny/postać) + nowych plików"],
    ["Walk / run cycle", "NIEMOŻLIWE", "Mila ma cut-in action shots (sprint/hurdle/vault — extras/) — to WYCINKI, nie cykl 8–12 klatek", "Cykl wymagałby 3–4 faz × 5 postaci — zero takich plików"],
    ["Mimika (expression swap)", "CZĘŚCIOWO", "5 ekspresji/postać + sheets; crossfade 80–120 ms zamiast interpolacji", "Tylko dwie skrajne: neutral→emocja; bez intermediate morphu"],
    ["Oczy / blinks", "NIEMOŻLIWE", "Brak osobnnych warstw oczu/powiek", "Nie da się mrugnąć bez re-draw — nikt nie wyrysuje powieki z istniejącego PNG"],
    ["Buzia / lip-sync", "NIEMOŻLIWE", "Brak viseme (A/E/I/O/U/M/MBP…); expressions to całe twarze", "Nie pomoże Rhubarb/papagayo — wejście (buzia) nie istnieje"],
    ["Ruch dłoni / ciało", "CZĘŚCIOWO", "Subtle whole-plate translate/rotate ±2°, breathing-scale 1.00→1.02", "„Oddech” na płaskiej grafice — działa na średnim planie, psuje się na bliskich"],
    ["Hand-drawn frame-by-frame", "NIEMOŻLIWE", "Nie ma onion-skin/clean-up layer pipeline w repo; brak Krita/Toonz w sandbox", "Ręczne 60→180 klatek/ep × 12 ep — poza zakresem automatu"],
], font=5.9, head_font=6.1)

body("Jak oglądać limit animacji — typy ujęć dla E1:", size=8.0, style="B", color=GOLD_D)
y = table(14, pdf.get_y(), [44, 138], [
    ["TYP UJĘCIA", "LICZBA / WSKAZANIE"],
    ["Establishing (2.39:1, slow push)", "3–4; scena-01 tram / bridge — otwiera odcinek i go domyka"],
    ["Two-shot dialog (static + breathing)", "4–6; sedno ~60% czasu ekranowego E1"],
    ["Cut-in action (Mila/Antek)", "1–2; 0,5–0,8 s each; hold na trafie-stonowanych stillach"],
    ["Insert (prop close-up: mapa/ledger)", "1–2; rekwizyt = ujęcie pełnoprawne, nie tło"],
    ["Reaction (portrait swap 80–120 ms)", "1–3; emocja = pojedyncza klatka + dźwięk — anime styl cut"],
], font=6.1, head_font=6.3)
body("Co istnieje naprawdę (i co z tego wynika dla scenariusza):", size=8.0, style="B", color=GOLD_D)
bullets([
 "5 głównych postaci × gwarantowany zestaw: portrait 768×1376 · full-body 768×1376 · turnaround 1408×768 · poses 1408×768 · expressions 768×1376 + sheets 1408×768.",
 "23 kadry akcji (głównie Mila + group/lights) — gotowe na cut-iny wstawiane jak anime \u201cgenga\u201d.",
 "Przygotowanie do cut-inu: crop/zoom na action still + speed lines (Canvas) + SFX hit — czyste, brak nowych assetów.",
 "Konsystencja: 0 zmian piksela — jedyny uczciwy sposób, by AI-generated faces nie dryfowały między ujęciami.",
], size=7.4)

# =========================================================
# PAGE 13 — §3 matrix B: scene
# =========================================================
pdf.add_page()
h1("3B", "Matryca zdolności — animacja sceny")
y = table(14, pdf.get_y(), [32, 24, 64, 62], [
    ["ZDOLNOŚĆ", "WERDYKT", "METODA Z ISTNIEJĄCYCH ASSETÓW", "OGRANICZENIE / RYZYKO"],
    ["Parallax tła (wielowarstwowy)", "CZĘŚCIOWO", "Pseudo-parallax: Ken Burns + oddzielny foreground plate (np. tram przez okno) — 2 płaszczyzny max", "Brak wyciętych warstw FG/MG/BG — prawdziwy 5-plan parallax wymaga separacji"],
    ["Ruch kamery (pan/tilt/dolly)", "MOŻLIWE", "Transform matrix na plate: ease-in/out, hold, snap; 12–20 s na ujęcie; 2.39:1 szacunek 1600 px = margines", "Upscale >110% degraduje — trzymamy crop ≤ 12%"],
    ["Zoom & pan (Ken Burns)", "MOŻLIWE", "Klasyczny produkt: 1.0→1.12 scale + 4–8% translate; 100% deterministyczny", "Nudny po 3 ujęciach — reżyseria rytmu obowiązkowa (shot list w episode.json)"],
    ["Animacja warstw (layer anim)", "CZĘŚCIOWO", "Tylko gotowe podziały: scene → tram + wnętrze to jeden PNG — nie rozłożymy", "Wyjątek: overlay świecenia okien/kurzu drawn proceduralnie"],
    ["Światło / cień / flicker", "MOŻLIWE", "Gradient vignette, flicker 12 Hz na \u201cneon\u201d overlay, warm/cool grade per scene (CSS/Canvas)", "Stałe grade — brak real-time raytracingu, ale nie potrzeba"],
    ["Cząsteczki (deszcz, kurz, śnieg)", "MOŻLIWE", "Proceduralny Canvas/PixiJS: ~300 cząstek, 3 warstwy głębi, losowy seed per shot", "Deszcz na \u201cpolished\u201d CG plate może wyglądać jak filtr — wymaga gustu; OK na noir plate’ach"],
    ["Przejścia (fades, wipes, iris)", "MOŻLIWE", "Crossfade 12–18 klatek, iris wipe (map reference w keyframes), cut-on-action", "Trzymać ≤ 3 typy/odcinek — spójność montażu"],
], font=5.9, head_font=6.1)

body("Pięć domyślnych ruchów kamery (enum w episode.json):", size=8.0, style="B", color=GOLD_D)
y = table(14, pdf.get_y(), [34, 148], [
    ["RUCH", "PARAMETRY / KIEDY"],
    ["push-in", "scale 1.00→1.10, easeOutCubic, 4–6 s; dialogi i ujawnienia"],
    ["pull-out", "1.12→1.00, easeInOutCubic, 4–5 s; zamknięcia scen"],
    ["pan-l / pan-r", "translateX ∓6%, linear-ish drift, 5–7 s; podróże tramwajem"],
    ["drift-up", "translateY −5% + scale 1.0, 6 s; reveal mostu / skyline"],
    ["hold", "brak ruchu, 2,5–4 s; reaction cuty i puste beaty dramatyczne"],
], font=6.2, head_font=6.4)
body("Zasada scenowa: camera move + grade + particles + vignette = „żywa” scena z płaskiej grafiki. Każdy efekt jest deterministyczny (seed), więc wynik jest powtarzalny klatka-w-klatkę — wymóg renderu Remotion.", size=7.6, color=STEEL)
body("Przeciw: żadna scena nie dostanie nowych elementów (budynki, auta, postacie tła) — jeśli ujęcie wymaga TIK-aniam “czegoś”, zmienia się ujęcie (crop/angle na istniejących), nie grafikę.", size=7.6, color=STEEL)

# =========================================================
# PAGE 14 — §3 matrix C: video production
# =========================================================
pdf.add_page()
h1("3C", "Matryca zdolności — produkcja video")
y = table(14, pdf.get_y(), [32, 24, 64, 62], [
    ["ZDOLNOŚĆ", "WERDYKT", "METODA Z ISTNIEJĄCYCH ASSETÓW", "OGRANICZENIE / RYZYKO"],
    ["Storyboard generation", "MOŻLIWE", "SCENARIO.md (40 scen) → shot list per scena: plate + slugline + timestamp + dialogue refs", "Automat = szkic reżyserski; decyzje montażowe zostają po Twojej stronie (gate P1)"],
    ["Animatic creation", "MOŻLIWE", "episode.json → sequence plate’ów + timingi (2–4 s/ujęcie) + scratch TTS + subs — pierwszy kompletny „cut”", "Timing dialogu bywa 1.2–1.5× czytany na sucho — audio-driven ajuste po audycji"],
    ["Timeline editing (NLE)", "MOŻLIWE", "Remotion timeline (React + frames) lub JSON-defined shots; zwykły NLE NIE jest potrzebny", "Remotion = code-first; brak DnD jak w Premiere — reżyszeria zanim zaczniesz"],
    ["Audio synchronizacja", "CZĘŚCIOWO", "Klatki klatek: audio duration → scene hold; ducking SFX under voice — pipeline jest, źródła brak", "ZERO plików audio w repo — każda minuta wymaga TTS lub miksu od Ciebie"],
    ["Subtitles / napisy", "MOŻLIWE", "Z dialogu SCENARIO.md → .vtt (PL/EN), burn-in Remotion lub WebVTT overlay w preview", "PL + EN w scrubbie; timing z audycji, nie z tekstu"],
    ["MP4 rendering (h264)", "CZĘŚCIOWO", "Remotion bundled ffmpeg LUB ffmpeg-static (GPL) — po instalacji; webm via MediaRecorder bez instalacji", "Sandbox: brak ffmpeg — render MUSI przenieść się tam, gdzie jest Node+Chromium"],
    ["1080p output", "CZĘŚCIOWO", "Native 1600×672 (2.39:1) albo 2518×1080 po upscale 1.57× (Lanczos)", "Upscale nie doda detali — rekomenduję native 1600×672 lub 1920×810 (letterbox-free)"],
    ["1080p24 master, QC", "MOŻLIWE", "check_episode.mjs: refs, timing sum, duration, subs presence — wzorzec check_assets.mjs", "WCAG-ish kontrast napisów do weryfikacji na docelowym ekranie"],
], font=5.9, head_font=6.1)

body("Kolejność montażu per ujęcie (pipeline deterministyczny):", size=8.0, style="B", color=GOLD_D)
bullets([
 "1) plate select (episode.json) → 2) camera transform (seeded) → 3) color grade (scene LUT z WORKFLOW.md) → 4) particles (seeded) → 5) vignette/flicker → 6) caption layer → 7) audio duck → QC.",
 "Każdy krok to czysta funkcja (frame, seed) → identyczny piksel na dwóch maszynach; różnice tylko przy zoomie ułamkowym (round do 1/64 px).",
], size=7.4)
callout("Format wyjściowy rekomendowany: 1600×672 @ 24 fps, h264 High@L4.0, 8–12 Mb/s, faststart — natywny dla assetów; poniżej 672p nie schodzić (czytelność twarzy > koszty).", fill=TEAL, fg=(255,255,255))

# =========================================================
# PAGE 15 — §4 render matrix D
# =========================================================
pdf.add_page()
h1("4", "Matryca renderingu — sześć ścieżek MP4/WebM")
y = table(14, pdf.get_y(), [36, 20, 26, 100], [
    ["ŚCIEŻKA", "WYNIK", "GDZIE", "ZALETY I PUŁAPKI"],
    ["GitHub Pages + GSAP preview", "MOŻLIWE", "browser / sandbox", "Zero instalacji, natychmiastowy feedback, PR-embedded preview; WYNIK = HTML, nie MP4"],
    ["MediaRecorder (captureStream)", "CZĘŚCIOWO", "przeglądarka usera", "Zapisuje .webm w trakcie odtwarzania; flaky timing, focus-loss; dobry DRAFT, nie master"],
    ["Remotion 4 + bundled ffmpeg", "CZĘŚCIOWO", "Node po instalacji", "Najlepszy stosunek kod→MP4 h264 1080p-grade; Chromium auto-download; licencja warunkowa (R3)"],
    ["ffmpeg-static via npm", "CZĘŚCIOWO", "Node/CI", "webm→mp4, concat, burn subs; binarka GPL-3.0 — internal OK, redist NIE (R4)"],
    ["GitHub Actions (ubuntu runner)", "CZĘŚCIOWO", "chmura GitHub", "Free 2 000 min/mies. (repo private); unlimited public; renders klatek w CI — propozycja G4"],
    ["OpenToonz / Krita / Blender lokalnie", "NIEMOŻLIWE (tu)", "desktop usera", "GUI, ręczne; brak CLI automation, brak w sandbox — tylko jeśli pipeline kiedyś się zmieni"],
], font=5.9, head_font=6.1)

body("Jak wygląda kontrola jakości po każdym sklejeniu:", size=8.0, style="B", color=GOLD_D)
bullets([
 "Contact sheet 9 klatek (3×3) z każdej sceny — jeden PNG/łącznik do PR; generowany z preview bez enkodowania.",
 "checklist: left/right framing dla PL napisów, collision-detektor caption vs twarz (manual review), rytm < 12 cuts/min.",
], size=7.4)
body("Rekomendowana ścieżka decyzji:", size=8.0, style="B", color=GOLD_D)
bullets([
 "Jeśli kwalifikujesz się do Free License Remotion → P2 = `npx remotion render` lokalnie (lub G4 w CI): jeden kod źródłowy, dwa wyjścia (preview HTML i MP4).",
 "Jeśli NIE → wariant „Pages-first”: preview HTML jako master decyzyjny + MediaRecorder/ffmpeg-static do draftu .mp4 bez Remotion.",
 "Nigdy: nagrywanie ekranu pulpitu jako „master” — teoretycznie możliwe, praktycznie bezużyteczne i nieaudytowalne.",
], size=7.5)

# =========================================================
# PAGE 16 — verdict chart
# =========================================================
pdf.add_page()
h1("", "Werdykt ilościowy — 28 sprawdzonych zdolności")
lead("Zliczenie wyłącznie wierszy z matryc 12–15: zielone = wykonalne z obecnych assetów narzędziami z sekcji 7/9/10; bursztynowe = wykonalne w ograniczonym zakresie; czerwone = z obecnych assetów niemożliwe.")
y0 = pdf.get_y()
img("/tmp/audit-assets/verdict_donut.png", 68, y0 + 2, w=74, h=74)
pdf.set_y(y0 + 84)
y = table(14, pdf.get_y(), [60, 10, 112], [
    ["GRUPA", "N", "ROZBICIE WERDYKTÓW"],
    ["Animacja postaci (3A)", "7", "0 możliwych · 2 częściowo · 5 NIEMOŻLIWYCH"],
    ["Animacja sceny (3B)", "7", "5 możliwych · 2 częściowo · 0 NIEMOŻLIWYCH"],
    ["Produkcja video (3C)", "8", "5 możliwych · 3 częściowo · 0 NIEMOŻLIWYCH"],
    ["Render MP4/WebM (4)", "6", "1 możliwy · 4 częściowo · 1 NIEMOŻLIWY"],
    ["RAZEM", "28", "11 możliwych · 11 częściowo · 6 niemożliwych (wiersze matryc 12–15)"],
], font=6.4, head_font=6.6)
body("Formuła sukcesu = matryce B+C+D w całości + matryca A w wersji „swap/micro-motion”. Formuła porażki = próba udawać matrycę A w pełni albo omijanie bramek zgody.", size=7.6, color=STEEL)
# =========================================================
# PAGE 17 — §4 artwork overview
# =========================================================
pdf.add_page()
h1("4", "Istniejąca grafika — inwentarz ogólny")
lead("176 oryginalnych PNG (390 MB) — zero plików audio, zero wideo, zero napisów. Rozkład wg kategorii (na podstawie assets/img/*):")
img("/tmp/audit-assets/assets_chart.png", 17, pdf.get_y() + 1, w=150, h=88)
pdf.set_y(pdf.get_y() + 96)
y = table(14, pdf.get_y(), [52, 34, 96], [
    ["ZBIÓR", "ROZMIAR", "UWAGA"],
    ["assets/img/ (originals)", "176 PNG, 390 MB", "Źródło prawdy — NIGDY nie eksportować ponownie na miejsce; odczyt tylko"],
    ["assets/img-webp/", "176 WebP, 20 MB", "Pełny zestaw derivatów 1600/1408px — do preview web (Pages)"],
    ["assets/thumbs/", "352 WebP, 19 MB", "720px + @2x 1400px — galerie/lightboxy act preview"],
    ["assets/media/acts/", "17 PNG + README", "Gotowy folder pod act clips; rozmiary 2,0–2,9 MB; zero MP4 na audycie"],
    ["Audio / wideo / napisy", "0 plików", ".mp3/.wav/.ogg/.mp4/.webm/.mov/.m4v/.srt/.vtt — ZERO wyników find"],
], font=6.4, head_font=6.6)
body("Formaty i zgodność: wszystkie 176 PNG to sRGB truecolor bez kanału alfa (sprawdzone identify + corner-pixel); scena/full-body/turnaround potwierdzone wizualnie. Konwencja nazw: kebab-case, kończona typem (…-scene-01, …-full-body, …-turnaround). Manifest image-manifest.json mapuje każdy original → webp + 2 thumbs + wymiary.", size=7.2, color=STEEL)

# =========================================================
# PAGE 18 — §4 characters
# =========================================================
pdf.add_page()
h1("4", "Istniejąca grafika — postacie i konsystencja")
lead("Priorytet CHARACTER CONSISTENCY zaczyna się tutaj: pełna obsada WARSAW FIVE ma zablokowane refs w project.json; audyt potwierdza kompletność i jednorodność.")
img("assets/img/characters/full-body/zosia-wisniewska-full-body.png", 14, pdf.get_y() + 2, w=49.1, h=88)
img("assets/img/characters/turnarounds/zosia-wisniewska-turnaround.png", 80, pdf.get_y() + 2, w=116, h=63.3)
pdf.set_y(pdf.get_y() + 92)
y = table(14, pdf.get_y(), [36, 30, 116], [
    ["POSTAĆ", "ROLA", "KOMPLET (portret·full·turnaround·poses·expr)"],
    ["Zosia Wiśniewska", "protagonistka", "5/5 + sheet · slug zosia-wisniewska · żółty beanie, denim jacket — kotwica wizualna"],
    ["Kuba Nowak", "mechanik / strażnik", "5/5 + sheet · slug kuba-nowak · diesel-punk workshop DNA"],
    ["Mila Kowalczyk", "sprinterka", "5/5 + sheet + 13 action stills (sprint/hurdle/vault/…) — najbogatsza baza cut-inów"],
    ["Antek Zieliński", "skupiciel / pamięć", "5/5 + sheet · slug antek-zielinski · mapa i archiwum"],
    ["Nina Sokołowska", "reporterka", "5/5 + sheet · slug nina-sokolowska · recorder jako motyw"],
], font=6.2, head_font=6.4)
y = table(14, pdf.get_y(), [182], [
    ["SUPPORTING (8): Jadwiga Nowak (keeper, 78) · Marek Zieliński (archiwista) · Tomek Wierzbicki (tramwajarz) · Ola Zawadzka (neoniarka) · Pan Adam (kiosk) · Rosa (bookshop?) · bliźniaki z Pragi · babcia Zosi — źródło: project.json „supporting”; 8 portraitów, brak full-body"],
], font=6.4)
body("Implikacja dla reżyserii: supporting cast pojawia się w bliskich planach wyłącznie przez portret (portrait-only) — ujęcia szersze rezerwujemy dla main 5 i Milacuts. To nie jest wada — to plan kompozycji pod limit assetów.", size=7.2, color=STEEL)

# =========================================================
# PAGE 19 — §4 scenes/props/locations
# =========================================================
pdf.add_page()
h1("4", "Sceny, lokacje, keyframe’y — co reżyser ma na stole")
y = table(14, pdf.get_y(), [30, 14, 34, 104], [
    ["KATEGORIA", "N", "WZORZEC NAZWY", "PRZYKŁAD / ZASTOSOWANIE"],
    ["scenes/", "37", "scene-NN-slug.png", "scene-01-the-night-tram.png — establishing shot; pełne kadry 1600×672"],
    ["locations/", "20", "location-slug.png", "location-palace-of-culture-dusk.png, location-tram-depot-night.png — tła master"],
    ["keyframes/", "25", "keyframe-NN-slug.png", "keyframe-02-the-erased-street.png — beat boards pod animatic timing"],
    ["backgrounds/", "3", "background-slug-plate.png", "workshop-interior-plate; rooftop-rain-night — czysta płyta pod parallax 2-plan"],
    ["props/", "7", "prop-slug.png", "np. ledger/mapa — cut-in inserts (close-up rekwizytu jako ujęcie „pełnopłatne”)"],
    ["vehicles/", "3", "vehicle-slug.png", "tram lineage + rowery — hero props, nie warstwy ruchome"],
    ["styles/", "10", "style-NN-slug.png", "style-05-comic-book-graphic-novel.png — wizualny punkt odniesienia; NIE asset produkcyjny"],
    ["concept-art/ + reference/", "6", "concept-… / ref-…", "Dokumentacja świata — nie wchodzą do montażu"],
    ["extra characters (kadry akcji)", "23", "extras/<name>/…png", "mila-kid-sprint.png (1376×768) — główny surowiec cut-in"],
], font=6.1, head_font=6.3)

img("assets/img/characters/extras/mila-kowalczyk/mila-kid-sprint.png", 14, pdf.get_y() + 2, w=118, h=65.8)
pdf.set_y(pdf.get_y() + 70)
caption("mila-kid-sprint.png — gotowy na cut-in 0,5–0,8 s w scenie 6 (track at dawn); 0 nowych grafik potrzebnych")

# =========================================================
# PAGE 20 — §4 frame presets & style DNA
# =========================================================
pdf.add_page()
h1("4", "Kadry, Style DNA i palette lock")
body("Presety (źródło: WORKFLOW.md / tools/fit_frame.py / image-manifest.json):", size=8.0, style="B", color=GOLD_D)
y = table(14, pdf.get_y(), [26, 30, 26, 100], [
    ["PRESET", "WYMIAR [px]", "RATIO", "ROLA"],
    ["wide", "1600 × 672", "2.39:1", "MASTER — kadr produkcyjny WARSAW FIVE; sceny, lokacje, act-frames"],
    ["sheet", "1408 × 768", "16:9≈", "turnarounds, poses, sheets — materiały referencyjne (nie final)"],
    ["portrait", "768 × 1376", "9:16", "portraits + full-body + expressions — bliskie plany"],
    ["poster", "848 × 1264", "≈2:3", "key art / poster (assets/img/poster, 848×1264)"],
], font=6.6, head_font=6.8)

body("Style DNA (skrócony kontrakt — pełna wersja: WORKFLOW.md):", size=8.0, style="B", color=GOLD_D)
bullets([
 "Jedno źródło światła + rim light; deszcz/pył/neon jako faktury; palety zablokowane per sekwencja (śródmieście noc: teal/gold; świt Praga: rose/dust).",
 "Twarze semi-realistyczne z painterly renderingiem; oczy nadmiarowo „lustrzane” — NIE poprawiać, NIE stylizować ponownie.",
 "Grain 35mm + halation delikatne — nałożyć overlay w Canvas/Remotion, nie na assety.",
 "Kadr pusty w 1/3 (negative space) — bezpieczny pod napisy burn-in bez kolizji z twarzami.",
 "Kontrast do napisów: pasma 6–8% czerni + 1 px shadow — czytelność WCAG AA dla 28 px caption",
], size=7.4)
body("Reguła twarda: żadna istniejąca grafika nie jest skalowana przez fit_frame.py ponownie w toku P0–P3; transformy kamery dzieją się tylko na poziomie renderu, nigdy z powrotem na pliki.", size=7.6, color=STEEL)

# =========================================================
# PAGE 21 — §5 workflow overview P0-P3
# =========================================================
pdf.add_page()
h1("5", "Darmowy workflow — przegląd faz P0 → P3")
lead("Zasady projektu paragraf briefu: free/open-source, bez płatnych API, bez mandatory subscriptions, bez zbędnych kredytów AI, GitHub-based asset management, GitHub Pages jako UI, podgląd w przeglądarce, render lokalny tylko gdy konieczny. Diagram przepływu:")

# flow diagram
phases = [
    ("P0", "EP1 TEASER\nanimatic", "SCENARIO → episode.json\nszmerowe TTS + subs\n0 instalacji"),
    ("P1", "PAGES PREVIEW\n+ PR GATE", "statyczny player (GSAP)\nPR z preview-linkem\nAPPROVAL REQUIRED"),
    ("P2", "RENDER MP4\n(po zgodzie)", "Remotion LUB ffmpeg-static\nh264 1600×672@24\nbounces po stronie desktop/CI"),
    ("P3", "BATCH ×12", "pętla po episode.json\ncheck_episode.mjs gate\nrelease z MP4 (po zgodzie)"),
]
bw, bh, gap = 40.5, 44, 7
x = 14
y0 = pdf.get_y() + 2
for i, (tag, title, desc) in enumerate(phases):
    pdf.set_fill_color(*TEAL if i < 2 else STEEL)
    pdf.set_draw_color(*GOLD); pdf.set_line_width(0.8)
    pdf.rect(x, y0, bw, bh, style="DF")
    pdf.set_xy(x + 2, y0 + 2.4); pdf.set_font("dv", "B", 9.5); pdf.set_text_color(*GOLD)
    pdf.cell(bw - 4, 5, tag, align="C")
    pdf.set_xy(x + 2, y0 + 8.5); pdf.set_font("dv", "B", 6.4); pdf.set_text_color((255,255,255))
    pdf.multi_cell(bw - 4, 3.4, title, align="C")
    pdf.set_xy(x + 2, y0 + 18.5); pdf.set_font("dv", "", 5.4); pdf.set_text_color(*MIST)
    pdf.multi_cell(bw - 4, 2.9, desc, align="C")
    if i < 3:
        ax = x + bw + 0.6
        pdf.set_fill_color(*GOLD)
        pdf.rect(ax, y0 + bh/2 - 1.2, gap - 1.2, 2.4, style="F")
    x += bw + gap
pdf.set_y(y0 + bh + 6)

y = table(14, pdf.get_y(), [44, 138], [
    ["PRINCIPIUM", "JAK JE SPEŁNIAMY"],
    ["Free & open-source", "GSAP/three/pixi (MIT/free), Remotion (warunek kwalifikacji), Python stdlib, Pages (darmowy hosting statyczny)"],
    ["No paid APIs", "Zero wywołań płatnych endpointów w całym pipeline; Arena speech = sesyjne kredyty, nie subskrypcja"],
    ["No mandatory subscriptions", "GitHub free; Pages free; brak konta poza GitHub — wszystko else opcjonalne"],
    ["No unnecessary AI", "AI = tylko TTS scratch (voice audit dual) — żadnego generowania obrazów/wideo"],
    ["GitHub-based assets", "assets/ + manifest; media-manifest.json re-build w pages.yml bez dodatkowych usług"],
    ["GitHub Pages interface", "Preview player jako strona statyczna; deploy z main po merge PR (istniejący workflow)"],
    ["Browser preview", "Zero-install playback; deterministic seeded renderer — każdy widz widzi to samo"],
    ["Local render only when needed", "MP4 dopiero po P2/G4 — każdorazowo po zgodzie; P0/P1 kończą się na Pages"],
], font=6.2, head_font=6.4)

# =========================================================
# PAGE 22 — §5 what runs where
# =========================================================
pdf.add_page()
h1("5", "Co gdzie działa — podział odpowiedzialności")
y = table(14, pdf.get_y(), [56, 62, 64], [
    ["ARENA SANDBOX (ten pokój)", "TWOJA PRZEGLĄDARKA (zero instalacji)", "TWÓJ KOMPUTER / CI (po zgodzie)"],
    ["Parsuje SCENARIO.md → JSON ujęć\nBuduje episode.json (plate, timing, ruch)\nGeneruje .vtt z kwestii\ncheck_episode.mjs (refy, rytm, QC)\nSkłada staticzny preview (GSAP)\nGit: branch → commit → push → PR",
     "Otwiera preview z Pages / lokalnie\nDecyzja: approve / reject w PR\nVoice audition (2 kandydatów/głos)\nMetryka dramaturgiczna: rytm, widz\nZgłoszenie poprawek (issue/PR comment)",
     "npm install (po G2): remotion + ffmpeg-static\nnpx remotion render → MP4 1600×672@24\nalbo ffmpeg-static: PNG sequence → MP4\nUpload MP4 jako Release asset (G4/G5)\nJeden render = jeden commit wersji"],
], font=5.8, head_font=6.4, min_h=9)

body("Czego NIE da się zrobić w sandbox:", size=8.0, style="B", color=GOLD_D)
bullets([
 "Enkod MP4/h264 — brak ffmpeg, brak Chromium; jedynie --help/dry-run instalacji.",
 "Odtworzenie i odsłuch TTS w czasie rzeczywistym — audio generujemy na pliki, odsłuchujesz Ty.",
 "Screenshot/pixel-diff preview — brak headless browsera; weryfikacja wizualna = Twoje oczy na Pages.",
 "Deploy na Pages spoza main — pages.yml wyzwala się tylko z main; gałąź = 0 publikacji.",
], size=7.4)
callout("Wzorzec pracy: sandbox robi papier i pliki; przeglądarka robi decyzje; desktop/CI robi enkoder. Żaden z tych światów nie wymusza płatnej usługi.", fill=TEAL, fg=(255,255,255))
# =========================================================
# PAGE 23 — §5 approval gates
# =========================================================
pdf.add_page()
h1("5", "APPROVAL REQUIRED — bramki G0…G5")
lead("Każda bramka to Twoja jawna decyzja. Nic nie startuje automatycznie po merge; lista odtwarza flow pracy tego repozytorium (branch → PR → merge → Pages).")
y = table(14, pdf.get_y(), [16, 44, 60, 62], [
    ["BRAMKA", "ZAKRES", "MATERIAL DLA DECYZJI", "EFEKT ZGODY"],
    ["G0", "Ten raport", "SERIAL_STUDIO_2D_AUDIT.pdf (ten dokument)", "Otworzenie Phase 0; wykluczenie wdrożeń bez pytań"],
    ["G1", "Zakres P0", "E1 teaser 45–75 s; shot list z 8–12 ujęć", "Budowa episode.json + preview (bez MP4)"],
    ["G2", "Instalacje", "npm install remotion ffmpeg-static (lub e2e fix: playwright)", "Node modules lokalnie/CI; tools/ render"],
    ["G3", "Audycja głosów", "2 kandydatów × 5 głosów (PL/EN), 15 s każdy", "voice-id freeze; TTS scratch dla P0"],
    ["G4", "Render MP4", "MP4 1600×672@24 h264 (desktop/CI)", "Upload jako draft Release; preview strony nadal statyczne"],
    ["G5", "Publikacja", "merge PR do main + ewentualny link w site nav", "Pages redeploy; odcinek publiczny; decyzja NIEodwracalna"],
], font=6.1, head_font=6.3)

body("Reguły twarde (nie negocjowane automatycznie):", size=8.0, style="B", color=GOLD_D)
bullets([
 "Gałąź arena/47fbe256-04 ≠ produkcja — push na gałąź NIGDY nie wyzwala Pages; publikacja tylko merge do main.",
 "PR zawiera: checklist assetów (check_assets PASS), QC episode.json, link do Pages preview, hash decyzji.",
 "Odrzucenie = issue z etykietą needs-rework + branch fix; żadnego force-merge.",
 "Zamykane bez merge = bezpieczne — wszystko jest addytywne, zero destrukcyjnych zmian w git.",
], size=7.5)
callout("Jeśli w którejkolwiek bramce odpowiedź brzmi „nie”, zatrzymujemy się. To jest dokładnie to, czego oczekuje APPROVAL REQUIRED.", fill=INK, fg=(255,255,255))

# =========================================================
# PAGE 24 — §6 recommended stack
# =========================================================
pdf.add_page()
h1("6", "Rekomendowany stack technologiczny")
lead("Kryteria wyboru: zero obowiązkowych subskrypcji, zero zależności w repo do momentu G2, wszystko odtwarzalne lokalnie, wszystko audytowalne w PR.")
y = table(14, pdf.get_y(), [30, 50, 26, 76], [
    ["WARSTWA", "WYBÓR", "LICENCJA", "DLACZEGO"],
    ["Master format", "1600×672 @ 24 fps · 2.39:1", "—", "Zgodny z WORKFLOW.md i natywną szerokością scen (1600 px) — zero upscale"],
    ["Episode spec", "anim/episodes/ep-XX/episode.json", "— (dane)", "Deterministyczny; diff-friendly; jeden plik per odcinek; check_episode.mjs"],
    ["Napisy", "captions.vtt (PL+EN)", "—", "Z SCENARIO.md; WebVTT natywnie w <video> lub burn-in w Remotion"],
    ["Preview player", "Vanilla JS + GSAP 3.15.1", "free (wszystkie użycia)", "Deterministyczny, bez bundlera; Pages działa; seeded particles"],
    ["Asset refs", "project.json + image-manifest.json", "— (dane)", "Jedno źródło prawdy; 176 refs już zweryfikowane (check_assets)"],
    ["TTS scratch", "Arena generate_speech (voice-id)", "kredyty sesji", "Zero konta; 209 kwestii; PL wsparcie do audycji (G3)"],
    ["Enkod (opcja A)", "Remotion 4.0.548", "Free* warunkowa", "Najwyższa jakość + h264; *Free tylko ≤3 os. / nonprofit / evaluation"],
    ["Enkod (opcja B)", "ffmpeg-static 5.3.0", "GPL-3.0 binary", "Fallback bez Remotion; internal OK; NIE redist; działa z PNG-sequence"],
    ["Hosting preview", "GitHub Pages (istniejący)", "free", "0 dodatkowej infrastruktury; HTTPS; deploy z main"],
    ["CI render (opcja)", "GitHub Actions ubuntu-latest", "free tier", "2 000 min/mies. private; tylko po G4; nikt nie płaci"],
    ["QC testy", "Node stdlib + jsdom (naprawiony)", "MIT", "Wzorzec check_assets.mjs; tests/e2e.mjs do naprawy (R8)"],
    ["Zarządzanie assetami", "git + LFS NIE", "—", "Assety < 100 MB/plik OK w git; historia 467 MB — LFS tylko przy przyszłych MP4 (Releases)"],
], font=5.8, head_font=6.1)
body("Czego wprost NIE ma w stacku: bazy danych, backendu, chmury, Kubernetes, frameworków UI, SaaS do video, płaconego TTS, płaconego stocka — wszystko powyżej jest plikiem w repo lub darmowym hostingiem.", size=7.2, color=STEEL)

# =========================================================
# PAGE 25 — §7 risks table
# =========================================================
pdf.add_page()
h1("7", "Ograniczenia i ryzyka techniczne (R1–R13)")
y = table(14, pdf.get_y(), [9, 66, 12, 95], [
    ["#", "RYZYKO", "SEV", "MITYGACJA W PLANIE"],
    ["R1", "Brak warstw/alfa — żaden PNG nie jest wycinanką; malowane tło w full-body", "RED", "Akceptacja motion-comics; żadnych promise riggingu; crop/zoom ≤12%"],
    ["R2", "Lip-sync / viseme — niemożliwy: zero shapes buzi; expressions to całe twarze", "RED", "Bez obietnic; audio + subs + ekspresja-mouth na cut-inie; Rhubarb odrzucony"],
    ["R3", "Remotion licencja: Free tylko ≤3 os. / nonprofit / evaluation; Automators $0, 01/render min $100", "AMB", "Decyzja D1; fallback opcja B (ffmpeg-static + PNG sequence)"],
    ["R4", "ffmpeg-static = GPL-3.0 (--enable-gpl); dystrybucja binarki stwarza obowiązki", "AMB", "Tylko internal tooling; brak redist; legal copyleft czytany osobno"],
    ["R5", "Zero audio w repo; TTS nigdy nie da „doświadczonego” głosu; PL diacritics niezweryfikowane", "AMB", "G3 audycja 2 kandydatów; scratch ≠ master; final audio = Twój voice lub Piper lokalnie"],
    ["R6", "Sandbox 2 vCPU / 3,8 GB RAM — Remotion render 60–180 s/odcinek na desktop, tu wolny", "AMB", "P2 tylko desktop/CI; w sandbox tylko dry-run i specyfikacje"],
    ["R7", "Historia .git 467 MB — klony wolne; Pages ma limit ~1 GB", "AMB", "MP4 do Releases (nie do repo); preview trzyma tylko WebP ~20 MB"],
    ["R8", "tests/e2e.mjs zepsuty: zakodowana ścieżka /home/user/01/IMAGE-STUDIO/… (jsdom)", "AMB", "Jedno-liniowa naprawa (osobna zgoda) albo migracja na playwright (G2)"],
    ["R9", "Pages deploy tylko z main — błędny merge publikuje odcinek natychmiast", "RED", "G5 osobno; PR review checklist; brak auto-merge (--auto zabronione)"],
    ["R10", "Konsystencja Twarzy AI samych assetów (sheets są jednopłaszczyznowe)", "AMB", "0 modyfikacji; referencja per scena = full-body + sheet; drift zgłaszany w PR"],
    ["R11", "Prawo autorskie do AI-art (DE/UE: sporne; USA: human-authorship) — ryzyko przy monetyzacji", "AMB", "W portfolio OK; komercjalizacja = konsultacja prawna; nie moja kompetencja"],
    ["R12", "Scene count vs cut quality — 40 scen × 2,5 s = 100 s/odcinek ≠ 3 min", "AMB", "D1 shot list decyduje: hold 3–5 s na establishing + dialogue-driven pacing"],
    ["R13", "Arena speech — zużycie kredytów; brak PL voice-id potwierdzonego", "AMB", "Audycja przed produkcją; limit 209 klipów na 12 odcinków; mów wprost"],
], font=5.4, head_font=6.0)
body("Czerwone (R1, R2, R9) są nieakceptowalne bez Twojej świadomej akceptacji — dlatego lądują jako część decyzji D4 (styl) i D5 (publikacja).", size=7.2, color=STEEL)
# =========================================================
# PAGE 26 — §7 license deep-dive + honesty list
# =========================================================
pdf.add_page()
h1("7", "Dwa ryzyka pod lupą — licencja i test")
body("Decyzja D1 — drzewo kwalifikacji Remotion Free License (stan na 2026-12-06, źródło: LICENSE.md + FAQ remotion.dev):", size=8.0, style="B", color=GOLD_D)
y = table(14, pdf.get_y(), [14, 168], [
    ["KROK", "PYTANIE / REGUŁA"],
    ["1", "Czy jesteś osobą prywatną (programistą-indywidualistą)?  → TAK = Free License, bez opłat, także komercyjnie."],
    ["2", "Organizacja zysku do 3 osób (łącznie z Tobą)?  → TAK = Free. 4+ osoby → Company License."],
    ["3", "Non-profit / not-for-profit?  → TAK = Free (nawet 4+ osoby) — „formed and operated primarily for charitable, educational, scientific, artistic, public-benefit purposes”."],
    ["4", "Ewalujesz Remotion przed użyciem komercyjnym?  → Free na czas ewaluacji; nie wolno dostarczyć płatnego produktu bez kwalifikacji."],
    ["5", "Organizacja $0 zysku NIE kwalifikuje się sama z siebie — „A company does not qualify merely because it is unprofitable”."],
    ["6", "Tworzysz produkt automatyzujący rendery dla klientów (render-as-a-service)?  → „Remotion for Automators”: $0,01/render, min. $100/mies. — NIE planujemy SaaS."],
    ["7", "Dostarczasz klientowi TYLKO gotowy MP4 (nigdy kod/Remotion)?  → Klient nie jest „User” — liczy się tylko Twój headcount (≤3 = OK)."],
], font=6.2, head_font=6.4)
body("Fallback bezpieczny prawnie: opcja B (str. 24) — ffmpeg-static (GPL) lub czysty webm z MediaRecorder + konwersja na Twoim desktopie; zero Remotion, zero licencyjnego pytania.", size=7.0, color=STEEL)

body("R8 pod lupą — naprawa tests/e2e.mjs w 60 sekund:", size=8.0, style="B", color=GOLD_D)
body("Plik importuje jsdom z zakodowanej ścieżki „/home/user/01/IMAGE-STUDIO/node_modules/jsdom/lib/api.js”. W tym sandboxie katalog nie istnieje → test kończy się ModuleNotFoundError. Naprawa to zmiana jednej linii na import z repozytorium (np. po dodaniu devDependency wewnętrznie / albo migracja do playwright po G2). To test-only zmiana — zgoda D6 wymagana jako osobna decyzja, nie jest to plik produkcyjny.", size=7.2)

body("Czego audyt NIE zrobił (i nie udaje, że zrobił):", size=8.0, style="B", color=GOLD_D)
bullets([
 "Nie zainstalowano żadnego pakietu w repo (node_modules i package.json nadal ignorowane) — jedyny wyjątek: /tmp/pdfenv użyty do złożenia tego PDF-a (fpdf2, matplotlib).",
 "Nie wygenerowano, nie naprawiono, nie przeskalowano żadnej istniejącej grafiki ani jednego piksela.",
 "Nie zmodyfikowano żadnego istniejącego pliku produkcyjnego (assets/, index.html, SCENARIO.md, project.json, pages.yml — nietknięte).",
 "Nie opublikowano, nie scalono, nie wypchnięto żadnej zmiany na inną gałąź.",
 "Nie wywołano Arena speech — zero wydanych kredytów.",
], size=7.4)

# =========================================================
# PAGE 27 — §8 proposed architecture
# =========================================================
pdf.add_page()
h1("8", "Proponowana architektura repozytorium (addytywna)")
lead("Żaden istniejący plik nie jest ruszany. Wszystko nowe mieszka w anim/ oraz jednym dodatkowym narzędziu. Drzewo docelowe:")
pdf.set_font("mono", "", 6.5); pdf.set_fill_color(*INK); pdf.set_text_color(*PAPER)
tree = """adrianmikigo-cloud/04  (branch arena/47fbe256-04)
├─ index.html / assets/ …        # NIETKNIĘTE (Pages site)
├─ anim/                          # NOWE — cały pipeline produkcyjny
│  ├─ README.md                  # jak czytać pipeline + bramki G0–G5
│  ├─ docs/decisions.md           # ten audyt + Twoje odpowiedzi D1–D6
│  ├─ episodes/ep-01-night-tram/
│  │  ├─ episode.json             # ujęcia, plate, timing, ruch kamery, seed
│  │  └─ captions.vtt             # EN + PL (z SCENARIO.md)
│  ├─ episodes/ep-02 … ep-12/     # (po P3)
│  ├─ shared/player.js            # GSAP player (deterministyczny, seeded)
│  ├─ shared/player.css           # dark cinematic, spójne z site.css
│  └─ previews/ep-01.html         # SAMODZIELNY podgląd (Pages)
├─ tools/
│  ├─ build_episode.mjs           # episode.json → previews/*.html (Node stdlib)
│  ├─ check_episode.mjs           # QC: refy, timing, subs (wzorzec check_assets)
│  └─ build_audit_pdf.py          # generator tego audytu (istnieje od dziś)
└─ .github/workflows/
   └─ anim-render.yml             # PROPOZYCJA G4 — dopiero po Twojej zgodzie"""
pdf.multi_cell(182, 3.35, tree, fill=True)
pdf.ln(1.5); pdf.set_text_color(*INK)
y = table(14, pdf.get_y(), [46, 136], [
    ["GWARANCJA", "SZCZEGÓŁ"],
    ["0 zmian w produkcji", "assets/**, SCENARIO.md, index.html, pages.yml, project.json — read-only na zawsze"],
    ["Jeden nowy plik per odcinek", "episode.json + captions.vtt — reszta generowana"],
    ["Pages nadal statyczne", "previews/*.html są czystym HTML — zero buildu, zero serwera"],
    ["Zgodne z .gitignore", "bez package.json w repo — render tooling licza lokalnie; CI = akcje GitHub"],
    ["MP4 poza repo", "Releases tylko po G4/G5; git zostaje lekki (< 500 MB)"],
], font=6.2, head_font=6.4)

# =========================================================
# PAGE 28 — §9 next steps + decisions
# =========================================================
pdf.add_page()
h1("9", "Rekomendowane następne kroki")
y = table(14, pdf.get_y(), [12, 56, 114], [
    ["FAZA", "ZAKRES", "EXIT CRITERIA (bez Twojej zgody = STOP)"],
    ["P0", "E1 teaser 45–75 s — animatic", "episode.json + captions.vtt + previews/ep-01.html w PR; check_episode PASS; zero złożonych instalacji"],
    ["P1", "Decyzja artystyczno-montażowa", "Pages preview obejrzany; PR approved LUB needs-rework z konkretnymi uwagami"],
    ["P2", "Enkod MP4 (po G2/G4)", "MP4 1600×672@24 h264 faststart; 1 plik; upload jako draft Release"],
    ["P3", "Batch ep-02…ep-12", "12× ten sam pipeline; każdy odcinek osobny PR; zbiorcza retrospektywa po ep-04"],
], font=6.2, head_font=6.4)

body("Twoje decyzje — 6 pytań, bez których P0 nie rusza:", size=8.0, style="B", color=GOLD_D)
y = table(14, pdf.get_y(), [10, 172], [
    ["#", "PYTANIE"],
    ["D1", "Remotion: jesteś osobą prywatną / ≤3-osobowym zespołem / non-profit?  (TAK → Remotion Free · NIE → fallback opcja B, str. 24)"],
    ["D2", "Czy akceptujesz lokalne npm install remotion + ffmpeg-static (ok. 300 MB) po stronie Twojego komputera/CI?"],
    ["D3", "Głos: Arena speech (audycja 2 kandydatów × 5 postaci) czy cisza + Piper OSS na Twoim desktopie?"],
    ["D4", "Sufit stylu: motion-comics (Ken Burns + swap + cut-in) akceptowalny?  (NIE → audyt do powtórzenia z innym brifem)"],
    ["D5", "Zakres P0 = tylko E1 teaser? I czy po P1 robimy P2 automatycznie, czy znów pytamy?"],
    ["D6", "tests/e2e.mjs — naprawa jednej linii importu OK? (test-only; zero ryzyka dla produkcji)"],
], font=6.2, head_font=6.4)
callout("Koszt decyzji: 5–10 minut Twojego czasu. Koszt braku decyzji: projekt stoi — świadomie, zgodnie z APPROVAL REQUIRED.", fill=GOLD_D, fg=(255,255,255))

body("Szacunkowy wysiłek i horyzont:", size=8.0, style="B", color=GOLD_D)
y = table(14, pdf.get_y(), [22, 56, 50, 54], [
    ["FAZA", "WYSIŁEK (sandbox)", "TWÓJ CZAS", "WIELKOŚĆ WYNIKÓW"],
    ["P0", "~4–6 h + doprecyzowanie", "30–45 min (watch + 1 notatka)", "1 HTML preview (~300 KB) + JSON + VTT"],
    ["P1", "na życzenie rework", "20–30 min / iteracja", "annotated PR; zero MP4"],
    ["P2", "~30–60 min/odcinek (desktop)", "2 min (double-click MP4)", "MP4 ~8–18 MB / 60–90 s"],
    ["P3", "12× P0+P2 pipeline's", "~15 min / odcinek gate", "12× MP4 + zbiorcza Retro dokumentacja"],
], font=6.0, head_font=6.2)

body("Co się stanie w dniu Twojego „tak” (kolejność działań):", size=8.0, style="B", color=GOLD_D)
bullets([
 "1) jedyne pytanie dodatkowe: URL preview docelowy (file:// vs Pages po G5) — jeden z dwóch, Twoja decyzja;",
 "2) scaffold anim/episodes/ep-01-night-tram/episode.json z SCENARIO.md (scene-01 → shot list, 8–12 ujęć);",
 "3) captions.vtt (EN+PL) z tej samej sceny; check_episode.mjs — i zatrzymujemy się na G1.",
], size=7.4)

# =========================================================
# PAGE 29 — sources & verification log
# =========================================================
pdf.add_page()
h1("", "Źródła i dziennik weryfikacji")
body("Fakty zewnętrzne — sprawdzone 2026-12-06 (dostęp tylko do rejestrów/licencji; żadna strona nie miała wpływu na treść audytu):", size=7.6, color=STEEL)
y = table(14, pdf.get_y(), [58, 124], [
    ["ŹRÓDŁO", "USTALENIE"],
    ["github.com/remotion-dev/remotion LICENSE.md", "Free: individuals, ≤3-osobowe for-profit, non-profit, evaluation; inaczej Company License / Automators $0,01 (min $100/mo)"],
    ["remotion.dev/docs/license/faq", "Org. not-for-profit nawet >3 os. kwalifikuje się; „unprofitable ≠ nonprofit”; client-only-MP4 delivery: liczy się headcount wykonawcy"],
    ["rive.app runtimes docs + rive-flutter#476", "Runtimes MIT (wolny); editor zamknięty, darmowy dla publicznych plików; private = płatne plany — brak viseme i tak by go spalił"],
    ["socket.dev — Glossary: GPL-3.0 (ffmpeg-static)", "ffmpeg-static 5.3.0 → binarka ffmpeg 6.1.1 GPL-3.0-or-later; internal OK, redist nie; @ffmpeg-installer i ffprobe-static podobnie"],
    ["registry.npmjs.org", "Remotion 4.0.548, ffmpeg-static 5.3.0, puppeteer 26.0.0, playwright 1.65.2, gsap 3.15.1, pixi.js 8.23.0, three 0.187.0, @rive-app/canvas 2.57.1, sharp 0.35.6, node-canvas 3.2.3"],
    ["pypi.org / files.pythonhosted.org", "Dostępne; PEP-668 blokuje system pip → venv OK (użyte wyłącznie do złożenia tego PDF-a)"],
    ["deb.debian.org", "HTTP 000 (curl) — apt bez zmian w sieci niedostępny; brak pakietów systemowych"],
    ["git / gh w sandbox", "HEAD 1d3fc59 (merge PR #8) na arena/47fbe256-04; gh 2.23.0 auth: adrianmikigo-cloud; pages.yml deploy z main tylko"],
    ["tools/check_assets.mjs (uruchomiony)", "„176/176 declared images complete. No missing files, no orphan derivatives.”"],
    ["identify + corner-pixel forensics", "wide/sheet/portrait sRGB, alpha=False; corners full-color painted (np. Zosia: TL 38,58,63 · BL 22,38,40)"],
], font=5.9, head_font=6.1)
body("Weryfikacje niepomyślne, które ZNALAZŁY problemy (dla rzetelności): apt niedostępny; pip systemowy zablokowany; brak ffmpeg/Chromium/GPU; e2e.mjs martwy import; 0 plików audio/wideo — każdy z nich jest w sekcji ryzyk i nie został ukryty.", size=7.2, color=STEEL)

# =========================================================
# PAGE 30 — sign-off
# =========================================================
pdf.add_page()
h1("", "Podsumowanie i akceptacja")
lead("Audyt dowiódł trzech rzeczy pewnych i jednej warunkowej. Pewnych: (1) zasoby artworkowe są kompletne i jednorodne dla motion-comics; (2) cały pipeline preview działa bez instalacji i bez opłat — GitHub Pages + GSAP + git; (3) nic nie wymaga płatnej usługi zanim nie powiesz „tak”. Warunkowej: enkoder MP4 (Remotion vs ffmpeg-static) — decyzja D1/D2, bo zależy od kwalifikacji licencyjnej, nie od technologii.")
callout("WERDYKT: możliwy do dostarczenia HYBRID 2D serial — 1–3 min/ep, odcinek 1 jako teaser, pełna zgodność z APPROVAL REQUIRED, 100% istniejąca grafika, 0 nowych grafik, 0 płatnych usług w P0/P1.", fill=TEAL, fg=(255,255,255), size=9)
body("Definicja ukończenia P0 (po Twoim „tak”):", size=8.0, style="B", color=GOLD_D)
bullets([
 "anim/episodes/ep-01-night-tram/episode.json + captions.vtt (EN+PL) — zatwierdzone co do shot listy.",
 "anim/previews/ep-01.html — samodzielny, deterministyczny, działa z file:// i z Pages.",
 "tools/check_episode.mjs → PASS; tools/check_assets.mjs → nadal 176/176.",
 "PR otwarty na arena/47fbe256-04 z checklistą i linkiem preview; ZERO merge bez D5.",
], size=7.4)
body("Definicja ukończenia P0 NIE obejmuje: MP4 (P2), merge do main (G5), nowych grafik, publikacji na Pages.", size=7.2, color=STEEL)

pdf.ln(2)
pdf.set_draw_color(*GOLD); pdf.set_line_width(0.6)
for label in ["PRODUCT OWNER — WARSAW FIVE", "AUDYT WYKONAŁ — SERIAL STUDIO 2D"]:
    pdf.set_font("dv", "", 7.2); pdf.set_text_color(*STEEL)
    pdf.cell(0, 5, label)
    pdf.set_draw_color(*INK); pdf.line(14, pdf.get_y() + 9, 120, pdf.get_y() + 9)
    pdf.ln(13.5)
body("Data / podpis: ______________________________        Data / podpis: ______________________________", size=7.4, color=INK)

pdf.ln(1)
pdf.set_fill_color(*INK)
pdf.set_font("dv", "", 6.6); pdf.set_text_color(*GOLD)
pdf.multi_cell(182, 3.6, "AUDIT-01 · wersja 1.0 · 2026-12-06 · gałąź arena/47fbe256-04 · repo adrianmikigo-cloud/04\nLicencje i dostępność narzędzi — stan na dzień audytu; sprawdź ponownie przed G2. Dokument generyczny: tools/build_audit_pdf.py.\nTo nie jest porada prawna; kwestie licencyjne Remotion/ffmpeg to wskazówki do decyzji biznesowej.", align="C", fill=True)

pdf.output(OUT)
print("pages:", pdf.page_no())
