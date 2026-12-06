"""Generator logotypu STUDNIOMIERZ.

Tworzy:
  static/images/logo/studniomierz-icon.svg         – sygnet (na ciemne tło)
  static/images/logo/studniomierz-icon-light.svg   – sygnet (na jasne tło)
  static/images/logo/studniomierz-logo.svg         – sygnet + napis (na ciemne tło)
  static/images/logo/studniomierz-logo-light.svg   – sygnet + napis (na jasne tło / druk)
  static/favicon.svg                               – favicon (sygnet na ciemnym polu)
  layouts/_partials/svg/logo-*.html                – wersje inline sterowane CSS

Użycie: python tools/gen_logo.py
"""
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent

# --- Sygnet (viewBox 0 0 64 64) -------------------------------------------------
# Kropla zbudowana z poziomych warstw (jak skrzydło w logo Seraphin) – górne warstwy
# „puste", dolne wypełnione wodą. Po prawej znacznik poziomu i fale transmisji radiowej.
DROP = "M27 5C27 5 9 26.5 9 38.5A18 18 0 0 0 45 38.5C45 26.5 27 5 27 5Z"
BANDS = [(5, 4.2), (11.4, 4.2), (17.8, 4.2), (24.2, 4.2), (30.6, 4.2), (37, 4.2), (43.4, 4.2), (49.8, 7)]
WATER_FROM = 4  # indeks pierwszej warstwy „z wodą"
LEVEL_Y = 33.2   # linia poziomu wody


def icon_body(p, water, empty, level, wave):
    """Zwraca zawartość <g> sygnetu. p = prefiks id (unikalny w dokumencie)."""
    rects_dry = "".join(f'<rect x="0" y="{y}" width="64" height="{h}"/>' for y, h in BANDS[:WATER_FROM])
    rects_wet = "".join(f'<rect x="0" y="{y}" width="64" height="{h}"/>' for y, h in BANDS[WATER_FROM:])
    return f'''<defs>
<linearGradient id="{p}w" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{water[0]}"/><stop offset="1" stop-color="{water[1]}"/></linearGradient>
<clipPath id="{p}d"><path d="{DROP}"/></clipPath>
</defs>
<g clip-path="url(#{p}d)">
<g fill="{empty}">{rects_dry}</g>
<g fill="url(#{p}w)">{rects_wet}</g>
</g>
<path d="M47 {LEVEL_Y}H57" stroke="{level}" stroke-width="2.6" stroke-linecap="round"/>
<path d="M47.5 {LEVEL_Y}l5-3.6v7.2z" fill="{level}"/>
<g fill="none" stroke="{wave}" stroke-width="2.8" stroke-linecap="round">
<path d="M45.5 13.5a6 6 0 0 1 6 6"/>
<path d="M45.5 6.5a13 13 0 0 1 13 13"/>
</g>
<circle cx="45.5" cy="19.5" r="2.4" fill="{wave}"/>'''


# --- Napis (geometryczny krój o ściętych narożnikach, siatka 60 j. wysokości) -------
GLYPHS = {
    "S": (40, "M36 4H12L4 12V22L12 30H28L36 38V48L28 56H4"),
    "T": (40, "M2 4H38M20 4V56"),
    "U": (40, "M4 4V48L12 56H28L36 48V4"),
    "D": (40, "M4 4V56H26L36 46V14L26 4Z"),
    "N": (40, "M4 56V4L36 56V4"),
    "I": (8, "M4 4V56"),
    "O": (40, "M12 4H28L36 12V48L28 56H12L4 48V12Z"),
    "M": (46, "M4 56V4L23 32L42 4V56"),
    "E": (38, "M36 4H4V56H36M4 30H28"),
    "R": (40, "M4 56V4H28L36 12V22L28 30H4M21 30L36 56"),
    "Z": (40, "M4 4H36L4 56H36"),
}
O_WATER = "M8 34H32V46L26 52H14L8 46Z"
GAP = 13
WORD = "STUDNIOMIERZ"
SPLIT = 7  # STUDNIO | MIERZ


def wordmark(c1, c2, water):
    x, a, b, extra = 0, [], [], []
    for i, ch in enumerate(WORD):
        w, d = GLYPHS[ch]
        (a if i < SPLIT else b).append(f'<path transform="translate({x} 0)" d="{d}"/>')
        if ch == "O":
            extra.append(f'<path transform="translate({x} 0)" d="{O_WATER}" fill="{water}"/>')
        x += w + GAP
    width = x - GAP
    style = 'fill="none" stroke-width="8" stroke-linejoin="miter" stroke-miterlimit="2" stroke-linecap="square"'
    return width, (f'<g {style} stroke="{c1}">{"".join(a)}</g>'
                   f'<g {style} stroke="{c2}">{"".join(b)}</g>' + "".join(extra))


def svg(view, body, title):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{view}" role="img" aria-label="{title}">'
            f'<title>{title}</title>{body}</svg>\n')


def full_logo(p, colors):
    ww, wm = wordmark(colors["text"], colors["text2"], colors["water"][0])
    scale = 0.44
    tx = 78
    h = 64
    ty = (h - 60 * scale) / 2
    body = (f'<g>{icon_body(p, colors["water"], colors["empty"], colors["level"], colors["wave"])}</g>'
            f'<g transform="translate({tx} {ty:.2f}) scale({scale})">{wm}</g>')
    return f"0 0 {tx + ww * scale + 2:.1f} {h}", body


DARK = dict(water=("#5ee7f2", "#2f8cff"), empty="#3d5662", level="#5ee7f2", wave="#e6eef1",
            text="#e6eef1", text2="#5ee7f2")
LIGHT = dict(water=("#19b5cc", "#1f6fe0"), empty="#b9c8cf", level="#0e97ad", wave="#13242c",
             text="#13242c", text2="#0e97ad")
# Wersja inline: kolory sterowane zmiennymi CSS (zmieniają się automatycznie przy wydruku).
CSSV = dict(water=("var(--logo-water-1)", "var(--logo-water-2)"), empty="var(--logo-empty)",
            level="var(--logo-level)", wave="var(--logo-wave)", text="var(--logo-text)", text2="var(--logo-text2)")

out = ROOT / "static/images/logo"
out.mkdir(parents=True, exist_ok=True)
(out / "studniomierz-icon.svg").write_text(svg("0 0 64 64", icon_body("a", DARK["water"], DARK["empty"], DARK["level"], DARK["wave"]), "Studniomierz"), encoding="utf-8")
(out / "studniomierz-icon-light.svg").write_text(svg("0 0 64 64", icon_body("a", LIGHT["water"], LIGHT["empty"], LIGHT["level"], LIGHT["wave"]), "Studniomierz"), encoding="utf-8")
for name, col in (("studniomierz-logo.svg", DARK), ("studniomierz-logo-light.svg", LIGHT)):
    v, b = full_logo("a", col)
    (out / name).write_text(svg(v, b, "Studniomierz"), encoding="utf-8")

fav = ('<rect width="64" height="64" rx="14" fill="#0b1418"/>'
       '<g transform="translate(3 3) scale(.9)">' + icon_body("f", DARK["water"], DARK["empty"], DARK["level"], DARK["wave"]) + '</g>')
(ROOT / "static/favicon.svg").write_text(svg("0 0 64 64", fav, "Studniomierz"), encoding="utf-8")

parts = ROOT / "layouts/_partials/svg"
parts.mkdir(parents=True, exist_ok=True)
def css_attrs(markup):
    """Zamienia atrybuty prezentacyjne z var() na style – pewniejsze we wszystkich przeglądarkach."""
    import re
    return re.sub(r'(fill|stroke|stop-color)="(var\([^)]+\))"', r'style="\1:\2"', markup)


v, b = full_logo("{{ .id }}", CSSV)
b = css_attrs(b)
(parts / "logo-full.html").write_text(
    "{{- /* wygenerowane przez tools/gen_logo.py; param: dict \"id\" \"unikalny-prefiks\" */ -}}\n"
    f'<svg class="logo logo--full" xmlns="http://www.w3.org/2000/svg" viewBox="{v}" aria-hidden="true" focusable="false">{b}</svg>\n',
    encoding="utf-8")
(parts / "logo-icon.html").write_text(
    "{{- /* wygenerowane przez tools/gen_logo.py; param: dict \"id\" \"unikalny-prefiks\" */ -}}\n"
    '<svg class="logo logo--icon" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" aria-hidden="true" focusable="false">'
    + css_attrs(icon_body("{{ .id }}", CSSV["water"], CSSV["empty"], CSSV["level"], CSSV["wave"])) + "</svg>\n",
    encoding="utf-8")
print("OK", v)
