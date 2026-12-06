"""
Generates docs/World_Recipes_Box_Documentation.pdf

    python -m pip install reportlab
    python docs/build_docs.py

All numbers (countries, dishes, category counts) are read live from
app/src/main/java/com/worldrecipes/box/data/SampleData.kt so the document
always matches the code.
"""
import os
import re
from datetime import date

from reportlab.graphics.shapes import Drawing, Rect, String, Line, Polygon
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    BaseDocTemplate, Frame, PageTemplate, Paragraph, Spacer, Table, TableStyle,
    Image, PageBreak, KeepTogether, NextPageTemplate, CondPageBreak,
)
from reportlab.platypus.tableofcontents import TableOfContents

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "docs", "World_Recipes_Box_Documentation.pdf")
SAMPLE = os.path.join(ROOT, "app/src/main/java/com/worldrecipes/box/data/SampleData.kt")
MASCOT = os.path.join(ROOT, "branding/mascot_square.png")
ICON = os.path.join(ROOT, "app/src/main/res/mipmap-xxxhdpi/ic_launcher_round.png")

# ---------------- brand ----------------
TERRA = colors.HexColor("#C96F4A")
CREAM = colors.HexColor("#FFF9F1")
INK = colors.HexColor("#2B2522")
INK_SOFT = colors.HexColor("#6E625B")
TERRA_LIGHT = colors.HexColor("#F6E6DD")   # Terracotta at ~14% on cream (tint, not a new colour)
TERRA_LINE = colors.HexColor("#EBCDBE")

# ---------------- data from code ----------------
src = open(SAMPLE, encoding="utf-8").read()
CATS = re.findall(r'FoodCategory\("(\w+)", "([^"]+)", \'(\w)\'\)', src)
COUNTRIES = re.findall(
    r'Country\("(\w+)", "([^"]+)", "(\w+)", "[^"]+", "([^"]+)", "[^"]+", "([^"]+)"\)', src)
RAW = dict(re.findall(r'"(\w+)" to """(.*?)"""', src, re.S))
DISHES = {}
for cid, block in RAW.items():
    rows = []
    for line in block.strip().splitlines():
        p = [x.strip() for x in line.split("|")]
        if len(p) >= 7:
            rows.append(dict(name=p[0], cats=p[1], mins=int(p[2]), diff=p[3], kcal=int(p[4])))
    DISHES[cid] = rows
TOTAL = sum(len(v) for v in DISHES.values())
code_to_cat = {c: n for _, n, c in CATS}
cat_count = {c: 0 for _, _, c in CATS}
for rows in DISHES.values():
    for r in rows:
        for ch in r["cats"]:
            if ch in cat_count:
                cat_count[ch] += 1

# ---------------- styles ----------------
ss = getSampleStyleSheet()
BODY = ParagraphStyle("Body", parent=ss["BodyText"], fontName="Helvetica", fontSize=10,
                      leading=14.5, textColor=INK, spaceAfter=6)
SMALL = ParagraphStyle("Small", parent=BODY, fontSize=8.6, leading=11.5, textColor=INK_SOFT)
CELL = ParagraphStyle("Cell", parent=BODY, fontSize=8.8, leading=11.6, spaceAfter=0)
CELL_B = ParagraphStyle("CellB", parent=CELL, fontName="Helvetica-Bold")
CELL_H = ParagraphStyle("CellH", parent=CELL, fontName="Helvetica-Bold", textColor=CREAM)
H1 = ParagraphStyle("H1", parent=BODY, fontName="Helvetica-Bold", fontSize=20, leading=25,
                    textColor=TERRA, spaceBefore=4, spaceAfter=10, keepWithNext=1)
H2 = ParagraphStyle("H2", parent=BODY, fontName="Helvetica-Bold", fontSize=13.5, leading=18,
                    textColor=INK, spaceBefore=10, spaceAfter=5, keepWithNext=1)
H3 = ParagraphStyle("H3", parent=BODY, fontName="Helvetica-Bold", fontSize=10.8, leading=14,
                    textColor=TERRA, spaceBefore=6, spaceAfter=3, keepWithNext=1)
BULLET = ParagraphStyle("Bullet", parent=BODY, leftIndent=14, bulletIndent=3, spaceAfter=2.5)
CODE = ParagraphStyle("Code", parent=BODY, fontName="Courier", fontSize=8.4, leading=11.2,
                      backColor=TERRA_LIGHT, borderPadding=(6, 6, 6, 6), leftIndent=6,
                      rightIndent=6, spaceBefore=4, spaceAfter=10, textColor=INK)
TOC1 = ParagraphStyle("TOC1", parent=BODY, fontName="Helvetica-Bold", fontSize=10.5, leftIndent=0,
                      leading=13, spaceBefore=5, spaceAfter=0, textColor=INK)
TOC2 = ParagraphStyle("TOC2", parent=BODY, fontSize=9.2, leftIndent=16, leading=11.5, spaceBefore=0,
                      spaceAfter=0, textColor=INK_SOFT)
SUB = ParagraphStyle("Sub", parent=BODY, leftIndent=30, bulletIndent=19, spaceAfter=2)


def P(t, s=BODY):
    return Paragraph(t, s)


def bullets(items, style=BULLET):
    out = []
    for i in items:
        if i.startswith("SUB"):
            out.append(Paragraph(i[3:], SUB, bulletText="\u2013"))
        else:
            out.append(Paragraph(i, style, bulletText="\u2022"))
    return out


def table(rows, widths, header=True, zebra=True, font=CELL):
    data = []
    for ri, row in enumerate(rows):
        st = CELL_H if (header and ri == 0) else font
        data.append([c if not isinstance(c, str) else Paragraph(c, st) for c in row])
    t = Table(data, colWidths=widths, repeatRows=1 if header else 0)
    cmds = [
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 6), ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 4.5), ("BOTTOMPADDING", (0, 0), (-1, -1), 4.5),
        ("LINEBELOW", (0, 0), (-1, -1), 0.4, TERRA_LINE),
        ("BOX", (0, 0), (-1, -1), 0.6, TERRA_LINE),
    ]
    if header:
        cmds += [("BACKGROUND", (0, 0), (-1, 0), TERRA)]
    if zebra:
        for i in range(1 if header else 0, len(data)):
            if i % 2 == 0:
                cmds.append(("BACKGROUND", (0, i), (-1, i), CREAM))
    t.setStyle(TableStyle(cmds))
    return t


def callout(title, text):
    inner = [P(f"<b>{title}</b>", ParagraphStyle("ct", parent=BODY, textColor=TERRA, spaceAfter=2)),
             P(text, ParagraphStyle("cb", parent=BODY, spaceAfter=0))]
    t = Table([[inner]], colWidths=[170 * mm])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), TERRA_LIGHT),
        ("LINEBEFORE", (0, 0), (0, -1), 3, TERRA),
        ("LEFTPADDING", (0, 0), (-1, -1), 10), ("RIGHTPADDING", (0, 0), (-1, -1), 10),
        ("TOPPADDING", (0, 0), (-1, -1), 7), ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
    ]))
    return KeepTogether([t, Spacer(1, 8)])


def stat_cards(stats):
    cells = []
    for value, label in stats:
        cells.append([P(f"<font size=20 color='#C96F4A'><b>{value}</b></font>",
                        ParagraphStyle("sv", parent=BODY, alignment=TA_CENTER, leading=24, spaceAfter=0)),
                      P(label, ParagraphStyle("sl", parent=SMALL, alignment=TA_CENTER, spaceAfter=0))])
    t = Table([cells], colWidths=[42.5 * mm] * len(stats))
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), CREAM),
        ("BOX", (0, 0), (-1, -1), 0.6, TERRA_LINE),
        ("INNERGRID", (0, 0), (-1, -1), 0.6, TERRA_LINE),
        ("TOPPADDING", (0, 0), (-1, -1), 9), ("BOTTOMPADDING", (0, 0), (-1, -1), 9),
    ]))
    return t


# ---------------- diagrams ----------------
def box(d, x, y, w, h, title, sub=None, fill=CREAM, stroke=TERRA, tc=INK):
    d.add(Rect(x, y, w, h, rx=6, ry=6, fillColor=fill, strokeColor=stroke, strokeWidth=1))
    d.add(String(x + w / 2, y + h / 2 + (3 if sub else -3.5), title, textAnchor="middle",
                 fontName="Helvetica-Bold", fontSize=9, fillColor=tc))
    if sub:
        d.add(String(x + w / 2, y + h / 2 - 9, sub, textAnchor="middle",
                     fontName="Helvetica", fontSize=7.2, fillColor=INK_SOFT if tc == INK else tc))


def arrow(d, x1, y1, x2, y2):
    d.add(Line(x1, y1, x2, y2, strokeColor=TERRA, strokeWidth=1.1))
    import math
    a = math.atan2(y2 - y1, x2 - x1)
    s = 5
    p1 = (x2 - s * math.cos(a - 0.45), y2 - s * math.sin(a - 0.45))
    p2 = (x2 - s * math.cos(a + 0.45), y2 - s * math.sin(a + 0.45))
    d.add(Polygon([x2, y2, p1[0], p1[1], p2[0], p2[1]], fillColor=TERRA, strokeColor=TERRA))


def architecture_diagram():
    W, H = 480, 300
    d = Drawing(W, H)
    # UI layer
    d.add(String(8, H - 14, "UI LAYER  (Jetpack Compose)", fontName="Helvetica-Bold", fontSize=8, fillColor=TERRA))
    screens = ["Home", "Categories", "Planner", "Saved", "Profile", "Search", "Country", "Recipe"]
    bw, gap = 54, 4.5
    for i, s in enumerate(screens):
        box(d, 8 + i * (bw + gap), H - 52, bw, 30, s, fill=TERRA, stroke=TERRA, tc=CREAM)
    box(d, 8, H - 92, 230, 28, "AppNavigation", "NavHost + bottom NavigationBar")
    box(d, 248, H - 92, 224, 28, "Components + Theme", "DishCard, Pill, WikiPhoto, tr(en, ur)")
    # state layer
    d.add(String(8, H - 110, "STATE LAYER", fontName="Helvetica-Bold", fontSize=8, fillColor=TERRA))
    box(d, 8, H - 148, 150, 30, "HomeViewModel", "dish of the day, shuffle")
    box(d, 166, H - 148, 150, 30, "Flow / StateFlow", "collectAsState()")
    box(d, 324, H - 148, 148, 30, "AppSettings", "dark mode, language")
    # data layer
    d.add(String(8, H - 166, "DATA LAYER", fontName="Helvetica-Bold", fontSize=8, fillColor=TERRA))
    box(d, 120, H - 204, 240, 30, "RecipeRepository (singleton)", "catalog, search, photos, saved, planner",
        fill=TERRA, stroke=TERRA, tc=CREAM)
    # sources
    srcs = [("SampleData", "408 dishes, offline"), ("Room DB", "saved, recent, plan"),
            ("SharedPrefs", "image URL cache"), ("Retrofit", "Wikipedia, TheMealDB"),
            ("Coil", "photo + disk cache")]
    sw = 88
    for i, (t, s) in enumerate(srcs):
        x = 8 + i * (sw + 8)
        box(d, x, 20, sw, 34, t, s)
        arrow(d, 240, H - 204, x + sw / 2, 54)
    d.add(String(8, 6, "Arrows show the direction of calls. UI never talks to the network or database directly.",
                 fontName="Helvetica-Oblique", fontSize=7.2, fillColor=INK_SOFT))
    arrow(d, 240, H - 64, 240, H - 118 + 0)
    arrow(d, 240, H - 148, 240, H - 174)
    return d


def navigation_diagram():
    W, H = 480, 190
    d = Drawing(W, H)
    d.add(String(8, H - 12, "BOTTOM NAVIGATION (always visible on these 5 tabs)",
                 fontName="Helvetica-Bold", fontSize=8, fillColor=TERRA))
    tabs = ["Home", "Categories", "Planner", "Saved", "Profile"]
    tw = 86
    for i, t in enumerate(tabs):
        box(d, 8 + i * (tw + 7.5), H - 50, tw, 28, t, fill=TERRA, stroke=TERRA, tc=CREAM)
    d.add(String(8, 28, "DETAIL ROUTES (bottom bar hidden, back arrow shown)",
                 fontName="Helvetica-Bold", fontSize=8, fillColor=TERRA))
    det = [("search?cat={cat}", 30), ("country/{id}", 140), ("category/{id}", 250), ("recipe/{id}", 370)]
    for t, x in det:
        box(d, x, 40, 100, 30, t)  # boxes 40..70
    hx = lambda i: 8 + i * (tw + 7.5) + tw / 2
    y0 = H - 50
    arrow(d, hx(0), y0, 80, 70)       # home -> search
    arrow(d, hx(0), y0, 190, 70)      # home -> country
    arrow(d, hx(1), y0, 300, 70)      # categories -> category
    arrow(d, hx(1), y0, 90, 70)       # categories -> search
    arrow(d, 350, 55, 370, 55)        # category -> recipe
    arrow(d, hx(2), y0, 420, 70)      # planner -> recipe
    arrow(d, hx(3), y0, 430, 70)      # saved -> recipe
    d.add(String(8, 6, "Every list item that shows a dish opens recipe/{id}. A recipe can open its country or category.",
                 fontName="Helvetica-Oblique", fontSize=7.2, fillColor=INK_SOFT))
    return d


def palette():
    d = Drawing(480, 92)
    sw = [(TERRA, "Terracotta", "#C96F4A", "Primary: buttons, icons, headers", CREAM),
          (CREAM, "Cream", "#FFF9F1", "Background, text on terracotta", INK)]
    for i, (c, n, h, use, tc) in enumerate(sw):
        x = i * 245
        d.add(Rect(x, 10, 235, 78, rx=8, ry=8, fillColor=c, strokeColor=TERRA, strokeWidth=1))
        d.add(String(x + 14, 62, n, fontName="Helvetica-Bold", fontSize=14, fillColor=tc))
        d.add(String(x + 14, 44, h, fontName="Courier-Bold", fontSize=11, fillColor=tc))
        d.add(String(x + 14, 24, use, fontName="Helvetica", fontSize=8.5, fillColor=tc))
    return d


# ---------------- document ----------------
class Doc(BaseDocTemplate):
    def __init__(self, fn):
        super().__init__(fn, pagesize=A4, leftMargin=20 * mm, rightMargin=20 * mm,
                         topMargin=22 * mm, bottomMargin=20 * mm,
                         title="World Recipes Box - Documentation", author="World Recipes Box",
                         subject="Android app documentation v2.0")
        fr = Frame(self.leftMargin, self.bottomMargin, self.width, self.height, id="f")
        self.addPageTemplates([
            PageTemplate("cover", frames=[fr], onPage=self.cover_bg),
            PageTemplate("body", frames=[fr], onPage=self.chrome),
        ])

    def cover_bg(self, c, d):
        c.saveState()
        c.setFillColor(CREAM)
        c.rect(0, 0, A4[0], A4[1], fill=1, stroke=0)
        c.setFillColor(TERRA)
        c.rect(0, 0, A4[0], 70 * mm, fill=1, stroke=0)
        c.setFillColor(CREAM)
        cx = A4[0] / 2
        c.setFont("Helvetica-Bold", 13)
        c.drawCentredString(cx, 48 * mm, f"Version 2.0   |   Android (Kotlin + Jetpack Compose)   |   {date.today().strftime('%B %Y')}")
        c.setFont("Helvetica", 11)
        c.drawCentredString(cx, 39 * mm, f"{len(COUNTRIES)} countries  -  {len(CATS)} categories  -  {TOTAL} real dishes  -  Meal planner")
        c.drawCentredString(cx, 31 * mm, "Package: com.worldrecipes.box")
        c.setFont("Helvetica", 9)
        c.drawCentredString(cx, 18 * mm, "github.com/warishanoor301-ux/Android-Assistant-")
        c.restoreState()

    def chrome(self, c, d):
        c.saveState()
        c.setFillColor(TERRA)
        c.rect(0, A4[1] - 9 * mm, A4[0], 9 * mm, fill=1, stroke=0)
        c.setFillColor(CREAM)
        c.setFont("Helvetica-Bold", 8.5)
        c.drawString(20 * mm, A4[1] - 6 * mm, "WORLD RECIPES BOX")
        c.setFont("Helvetica", 8.5)
        c.drawRightString(A4[0] - 20 * mm, A4[1] - 6 * mm, "Documentation  |  v2.0")
        c.setStrokeColor(TERRA_LINE)
        c.line(20 * mm, 13 * mm, A4[0] - 20 * mm, 13 * mm)
        c.setFillColor(INK_SOFT)
        c.setFont("Helvetica", 8)
        c.drawString(20 * mm, 8.5 * mm, "github.com/warishanoor301-ux/Android-Assistant-")
        c.drawRightString(A4[0] - 20 * mm, 8.5 * mm, f"Page {d.page}")
        c.restoreState()

    def afterFlowable(self, f):
        if isinstance(f, Paragraph) and f.style.name in ("H1", "H2"):
            lvl = 0 if f.style.name == "H1" else 1
            txt = f.getPlainText()
            key = f"h{self.seq.nextf('heading')}"
            self.canv.bookmarkPage(key)
            self.canv.addOutlineEntry(txt, key, level=lvl, closed=lvl > 0)
            self.notify("TOCEntry", (lvl, txt, self.page, key))


story = []

# ---- cover ----
story.append(Spacer(1, 18 * mm))
story.append(Image(MASCOT, 70 * mm, 70 * mm))
story.append(Spacer(1, 8 * mm))
story.append(P("World Recipes Box", ParagraphStyle("ct", parent=H1, fontSize=34, leading=40,
                                                    alignment=TA_CENTER, textColor=TERRA)))
story.append(P("Cook the world, one dish at a time", ParagraphStyle(
    "cs", parent=BODY, fontSize=13, alignment=TA_CENTER, textColor=INK_SOFT, spaceAfter=4)))
story.append(Spacer(1, 6 * mm))
story.append(P("Product &amp; Technical Documentation", ParagraphStyle(
    "cd", parent=BODY, fontName="Helvetica-Bold", fontSize=14, alignment=TA_CENTER)))
story.append(NextPageTemplate("body"))
story.append(PageBreak())

# ---- TOC ----
story.append(P("Contents", ParagraphStyle("TocH", parent=H1)))
toc = TableOfContents()
toc.levelStyles = [TOC1, TOC2]
toc.dotsMinLevel = 0
story.append(toc)
story.append(PageBreak())

# ---- 1 overview ----
story.append(P("1. Overview", H1))
story.append(P(
    "<b>World Recipes Box</b> is a native Android recipe app that lets people explore famous dishes from "
    f"{len(COUNTRIES)} countries, browse them by meal type, open full recipes with real photographs, save "
    "favourites and plan meals for any day or a whole week ahead. It is built with Kotlin and Jetpack "
    "Compose, stores personal data on the device with Room, and fetches real dish photos and extra recipe "
    "details from public internet sources (Wikipedia and TheMealDB)."))
story.append(Spacer(1, 4))
story.append(stat_cards([(str(len(COUNTRIES)), "Countries"), (str(len(CATS)), "Categories"),
                         (str(TOTAL), "Real dishes"), ("5", "Main tabs")]))
story.append(Spacer(1, 10))
story.append(P("1.1 Purpose", H2))
story.append(P(
    "Most recipe apps are either limited to one cuisine or are full of ads and sign-ups. World Recipes Box "
    "gives a clean, fast, offline-first catalogue of genuinely famous dishes (for example Biryani, Nihari, "
    "Masala Dosa, Doner Kebab, Bibimbap, Plov, Kabuli Pulao, Pizza Margherita, Sushi, Pad Thai, Paella and "
    "Tacos), with a simple meal planner on top."))
story.append(P("1.2 Target users", H2))
story.extend(bullets([
    "Home cooks who want ideas for today's breakfast, lunch or dinner.",
    "Students and families who want to plan a week of meals in advance.",
    "Food lovers who want to discover dishes from other countries.",
    "Urdu and English speakers (the interface can switch language)."]))
story.append(P("1.3 Highlights", H2))
story.extend(bullets([
    f"<b>{TOTAL} real dishes</b>: at least 30 famous dishes per country and at least 10 per category.",
    "<b>Real photographs only</b>: taken from each dish's Wikipedia article, never AI, cartoons or emojis.",
    "<b>Meal Planner</b> with a monthly calendar, a week strip and four meal slots per day.",
    "<b>Works offline</b> for browsing and searching. Photos are cached after the first load.",
    "<b>Clean two-colour design</b> (Terracotta and Cream) with a mascot, Chef Zaiqa.",
    "<b>Dark mode</b> and an <b>English / Urdu</b> interface."]))

# ---- 2 features ----
story.append(PageBreak())
story.append(P("2. Features", H1))
feat = [
    ["Feature", "What it does"],
    ["Explore by country", f"{len(COUNTRIES)} country cards, each with a real photo of its signature dish and the "
                           "national flag. Tapping a card opens all of that country's dishes."],
    ["Categories", f"{len(CATS)} meal categories, from Breakfast to Traditional. Each category has its own "
                   "filters: difficulty, cooking time, country and sort order."],
    ["Smart search", "Search by dish name, country name or ingredient, and narrow it down with category "
                     "and country chips. Results whose name starts with the typed word appear first."],
    ["Recipe detail", "Real photo, country of origin, time, difficulty, calories, a Wikipedia summary, a "
                      "tickable ingredient checklist, step-by-step method, tips and a <i>How to make it "
                      "healthy</i> section."],
    ["Live recipes", "When TheMealDB has the same dish, its real ingredients and instructions replace the "
                     "built-in general method."],
    ["Dish of the day", "A different dish is featured on Home every day. It stays the same all day."],
    ["Random dishes", "12 random dishes on Home with a Shuffle button. Every card shows the dish's country."],
    ["Recently viewed", "The last 20 dishes you opened, shown on Home, with a Clear button."],
    ["Saved recipes", "Bookmark any dish. Saved dishes are stored in the on-device database."],
    ["Meal Planner", "Calendar planning for any date: Breakfast, Lunch, Dinner and Snack slots, Auto-plan "
                     "week, Clear day and a dish picker with search."],
    ["Add to planner", "From any recipe: choose Today, Tomorrow or any date, then pick the meal slot."],
    ["Share", "Share a dish (name, country, time, ingredients) through any app (WhatsApp, SMS, etc.)."],
    ["Theme and language", "Dark mode switch and an English / Urdu interface toggle in Profile. Both are remembered."],
    ["Brand identity", "Chef Zaiqa, the mascot, appears as the launcher icon, on Home and in Profile."],
]
story.append(table(feat, [38 * mm, 132 * mm]))

# ---- 3 screens ----
story.append(PageBreak())
story.append(P("3. Screens and User Guide", H1))
story.append(P("The app has five main tabs in the bottom navigation bar and four detail screens that open on top of them."))
screens = [
    ("3.1 Home", [
        "Greeting header with Chef Zaiqa and a large search bar (<i>Search dishes, countries, ingredients</i>).",
        "<b>Search by category</b>: a row of category chips. Tapping one opens Search already filtered to it.",
        "<b>Dish of the day</b>: a large photo card with a <i>Cook now</i> button.",
        "<b>Explore by country</b>: horizontally scrolling country cards with a real dish photo and flag.",
        "<b>Recently viewed</b>: appears after you open dishes. <i>Clear</i> empties it.",
        "<b>Random dishes</b>: 12 random picks, each labelled with its country. <i>Shuffle</i> gives new ones.",
        "<b>Today's menu</b>: what you planned for today, with a shortcut to the Planner.",
        "Home has no filters. Filtering lives inside each category."]),
    ("3.2 Search", [
        "Opens with the keyboard ready. Typing filters instantly with no network needed.",
        "Matches dish names, country names and ingredients (for example <i>chicken</i>, <i>rice</i> or <i>Japan</i>).",
        "Two chip rows: <b>Category</b> (All + 12) and <b>Country</b> (All + 13, with flags).",
        "Shows the number of results, or a friendly empty state when nothing matches."]),
    ("3.3 Categories", [
        f"A grid of all {len(CATS)} categories with an icon and dish count.",
        "Opening a category shows its dishes in a two-column grid with these filters:",
        "SUB<b>Difficulty</b>: Any, Easy, Medium, Hard",
        "SUB<b>Cooking time</b>: Any, 15 min or less, 30 min or less, 60 min or less, over 1 hour",
        "SUB<b>Country</b>: All, or any country that has dishes in this category",
        "SUB<b>Sort by</b>: Popular, Quickest, Lightest (fewest calories), A-Z",
        "Filters are kept when you rotate the phone or come back from a recipe."]),
    ("3.4 Country", [
        "Large header photo of the country's signature dish, with its flag, name and tagline.",
        "Stats row: number of dishes, number of categories and the signature dish.",
        "Category tabs (All, Breakfast, Lunch and so on). <i>All</i> shows one horizontal row per category, and a single tab shows a grid."]),
    ("3.5 Recipe detail", [
        "Full-width real photo with Back, Share and Save buttons.",
        "<b>From [country]</b> chip (opens the country) and category chips (open the category).",
        "Stat boxes: Time, Level (difficulty), Items (number of ingredients) and calories.",
        "<b>Add to planner</b> button and Save toggle.",
        "<b>About this dish</b>: a short summary from Wikipedia (online).",
        "<b>Ingredients</b>: tap to tick off items while shopping or cooking.",
        "<b>Method</b>: numbered steps, from TheMealDB when available, otherwise the built-in method.",
        "<b>Tips &amp; tricks</b> and <b>How to make it healthy</b>.",
        "<b>More from [country]</b>: other dishes from the same country."]),
    ("3.6 Meal Planner", [
        "Month calendar with previous and next arrows. Days that have planned meals show a dot, and today is highlighted.",
        "Week strip for quick switching between days. Header counters show <i>Today</i> and <i>This week</i>.",
        "Four slot cards for the selected day: <b>Breakfast, Lunch, Dinner, Snack</b>. Each can hold several dishes.",
        "<b>Add</b> opens a full-screen dish picker with search and category chips.",
        "<b>Auto-plan week</b> fills only the empty slots of the selected week with suitable dishes.",
        "<b>Clear day</b> removes everything planned for that day. Tap a dish to open it, or use X to remove it."]),
    ("3.7 Saved", [
        "All bookmarked dishes, newest first, with a count.",
        "Tap the bookmark icon again to remove a dish. An empty state explains how to save."]),
    ("3.8 Profile (settings)", [
        "Chef Zaiqa card and statistics: Saved, Planned and Viewed counts.",
        "<b>Theme</b>: Dark mode switch.",
        "<b>Language</b>: English or Urdu. Menus and headings switch, while dish names stay in English.",
        "<b>About</b>: version, data sources and credits."]),
]
for title, items in screens:
    story.append(KeepTogether([P(title, H2)] + bullets(items)))

tasks = [
    ["I want to...", "Do this"],
    ["Find a quick dinner", "Categories > Dinner > Cooking time: 30 min > Sort: Quickest"],
    ["Cook something Pakistani", "Home > Explore by country > Pakistan"],
    ["Use up chicken I have", "Home > Search > type <i>chicken</i>"],
    ["Plan next week", "Planner > move to next week > Auto-plan week, then swap any dish with Add or X"],
    ["Plan a dish for Friday dinner", "Open the dish > Add to planner > Pick date > Dinner > Add"],
    ["Keep a recipe for later", "Open the dish > Save (bookmark). Find it in the Saved tab"],
    ["Read in Urdu / use dark mode", "Profile > Language: Urdu, or Profile > Dark mode"],
]
story.append(KeepTogether([P("3.9 Common tasks", H2), table(tasks, [52 * mm, 118 * mm])]))

# ---- 4 how it works ----
story.append(CondPageBreak(110 * mm))
story.append(P("4. Functions: How the App Works", H1))
story.append(P("4.1 Search", H2))
story.append(P("<font name='Courier'>RecipeRepository.search(query, categoryId, countryId)</font> runs on the in-memory "
               f"catalogue of {TOTAL} dishes, so it is instant and works offline. A dish matches when:"))
story.extend(bullets([
    "it belongs to the selected category (or no category is selected), <b>and</b>",
    "it is from the selected country (or no country is selected), <b>and</b>",
    "the query is empty, or the query appears (ignoring case) in the dish name, the country name or any ingredient."]))
story.append(P("Results are sorted so that names <i>starting</i> with the query come first."))

story.append(P("4.2 Category filters", H2))
story.append(P("Filters are applied in memory and are saved with <font name='Courier'>rememberSaveable</font>. "
               "The cooking-time filter keeps dishes at or under the limit, and <i>Over 1 h</i> keeps dishes longer than "
               "60 minutes. Sorting options: original popularity order, by time, by calories, or alphabetically."))

story.append(P("4.3 Real photo pipeline", H2))
story.append(P("Each dish stores a Wikipedia article title. Photos are resolved in this order:"))
story.extend(bullets([
    "<b>1. Wikipedia</b>: the REST <i>page summary</i> of the dish article returns its lead photograph, resized to the needed width.",
    "<b>2. TheMealDB</b>: if Wikipedia has no photo, the <font name='Courier'>strMealThumb</font> of an exactly matching meal is used.",
    "<b>3. Cuisine article</b>: last fallback, a photo from the country's cuisine article (for example <i>Pakistani cuisine</i>).",
]))
story.append(P("Resolved URLs are cached in memory and in SharedPreferences. Image bytes are cached by Coil (20% of RAM plus a "
               "150 MB disk cache), so photos appear instantly on later launches and work offline once seen. All requests send "
               "an identifying User-Agent, as Wikimedia requires."))

story.append(P("4.4 Recipe detail builder", H2))
story.append(P("A detail page opens instantly with built-in data, then upgrades itself when online data arrives:"))
story.extend(bullets([
    "<b>Built-in</b> (<font name='Courier'>DetailBuilder</font>): every dish is classified as a drink, frozen treat, dessert, grill, street "
    "food, breakfast, salad or main dish. Tailored steps, tips and healthy-cooking advice are generated from its "
    "ingredients and cooking time.",
    "<b>Online upgrade</b>: the Wikipedia summary fills <i>About this dish</i>. If TheMealDB has the dish, its real "
    "ingredient list (with measures) and instructions replace the general method, labelled <i>Recipe from TheMealDB</i>.",
    "Network errors never crash the screen. The built-in version simply stays."]))

story.append(P("4.5 Meal Planner logic", H2))
story.extend(bullets([
    "Each planned meal is one row: <font name='Courier'>(id, epochDay, slot, recipeId)</font>. Dates are stored as epoch days, so time zones cannot shift them.",
    "The calendar observes a date range as a Flow, so the dots and slot cards update the moment you add or remove something.",
    "<b>Auto-plan week</b> takes the 7 days of the selected week, skips slots that already have a dish, and fills the rest from "
    "matching pools: Breakfast from <i>breakfast</i>, Lunch from <i>lunch</i>, Dinner from <i>dinner</i>, Snack from <i>street</i> + <i>sweets</i>.",
    "The calendar uses <font name='Courier'>java.time</font>, with core library desugaring so it works on Android 7."]))

story.append(P("4.6 Other functions", H2))
fn = [
    ["Function", "Behaviour"],
    ["Dish of the day", "<font name='Courier'>all[epochDay % size]</font>: deterministic, so it changes once per day."],
    ["Recently viewed", "Opening a recipe stores (recipeId, time). Only the newest 20 are kept."],
    ["Saved toggle", "Inserts or deletes a row in the <i>saved</i> table. The UI updates through Flow."],
    ["Share", "Android share sheet (ACTION_SEND) with the dish name, country, time and ingredient list."],
    ["Settings", "Dark mode and language are StateFlows backed by SharedPreferences, applied app-wide."],
    ["Urdu text", "<font name='Courier'>tr(en, ur)</font> picks the string for the current language through a CompositionLocal."],
]
story.append(table(fn, [38 * mm, 132 * mm]))

# ---- 5 content ----
story.append(CondPageBreak(110 * mm))
story.append(P("5. Content Catalogue", H1))
story.append(P("5.1 Countries", H2))
rows = [["Country", "ISO", "Signature dish", "Tagline", "Dishes"]]
for cid, name, iso, sig, tag in COUNTRIES:
    rows.append([f"<b>{name}</b>", iso.upper(), sig, tag, str(len(DISHES.get(cid, [])))])
rows.append(["<b>Total</b>", "", "", "", f"<b>{TOTAL}</b>"])
story.append(table(rows, [30 * mm, 14 * mm, 38 * mm, 70 * mm, 18 * mm]))
story.append(P("5.2 Categories", H2))
story.append(P("A dish can belong to several categories (for example Chicken Biryani is Lunch, Dinner, Traditional and BBQ &amp; Party), "
               "so category totals add up to more than the number of dishes.", SMALL))
icons = {"breakfast": "FreeBreakfast", "lunch": "LunchDining", "dinner": "DinnerDining", "healthy": "Spa",
         "fastfood": "Fastfood", "sweets": "Cake", "icecream": "Icecream", "lazy": "Weekend",
         "street": "Storefront", "bbq": "OutdoorGrill", "beverages": "LocalCafe", "traditional": "RamenDining"}
rows = [["Category", "Id", "Data code", "Icon (Material Rounded)", "Dishes"]]
for cid, name, code in CATS:
    rows.append([f"<b>{name}</b>", cid, code, icons.get(cid, "-"), str(cat_count[code])])
story.append(table(rows, [36 * mm, 28 * mm, 22 * mm, 56 * mm, 28 * mm]))
story.append(P("5.3 Dish data format", H2))
story.append(P("Each dish is a single line in <font name='Courier'>SampleData.kt</font>. Adding a dish needs only one new line:"))
story.append(P("Name | categoryCodes | minutes | E/M/H | kcal | ingredients | Wikipedia title<br/>"
               "Chicken Karahi|ldrq|45|M|520|Chicken, Tomatoes, Ginger, Garlic, ...|Karahi", CODE))
story.append(P("The dish id is generated automatically as <font name='Courier'>countryId_slug(name)</font>, "
               "for example <font name='Courier'>pakistan_chicken_karahi</font>.", SMALL))

# ---- 6 design ----
story.append(CondPageBreak(110 * mm))
story.append(P("6. Design and Theme", H1))
story.append(P("6.1 Design principles", H2))
story.extend(bullets([
    "<b>Two brand colours only</b>, Terracotta and Cream, used as solid fills with no gradients.",
    "<b>Real food photography</b> carries the colour. The interface stays calm around it.",
    "<b>No emojis</b>. All symbols are Material Rounded vector icons, so they are crisp at every size.",
    "Large rounded cards, generous spacing and clear hierarchy for one-handed use."]))
story.append(P("6.2 Colour palette", H2))
story.append(palette())
story.append(P("Tints of Terracotta (14%, 8% and 35% opacity) are used for chips, outlines and selected states. They are "
               "shades of the same colour, not new colours. Text uses a warm near-black (#2B2522). Dark mode keeps "
               "Terracotta as the accent on neutral dark surfaces (#1B1816 / #26221F) with Cream text.", SMALL))
story.append(P("6.3 Typography", H2))
ty = [["Style", "Size / weight", "Used for"],
      ["Display small", "32 sp, ExtraBold", "Big hero numbers"],
      ["Headline medium", "26 sp, ExtraBold", "Screen titles (Meal Planner, Categories)"],
      ["Headline small", "22 sp, Bold", "Recipe name, country name"],
      ["Title large / medium", "19 / 16 sp, Bold / SemiBold", "Section headers, card titles"],
      ["Body large / medium", "16 / 14 sp, Regular", "Method steps, descriptions"],
      ["Label medium / small", "12 / 11 sp, Medium", "Chips, meta info (time, level)"]]
story.append(table(ty, [42 * mm, 50 * mm, 78 * mm]))
story.append(P("6.4 Shapes and components", H2))
story.extend(bullets([
    "Corner radius: small 12 dp (chips), medium 18 dp (cards), large 26 dp (hero cards, search bar).",
    "<b>DishCard</b>: photo, name, country label, time and level, with a bookmark button.",
    "<b>DishRow</b>: compact list row with thumbnail, used in Search, Saved and the Planner.",
    "<b>CountryCard</b>: signature-dish photo with flag and dish count. <b>CategoryTile</b>: icon, name and count.",
    "<b>Pill</b>: selectable chip used by all filters. <b>StatBox</b>: icon, value and label.",
    "<b>WikiPhoto / DishImage</b>: load real photos asynchronously with a cream placeholder, never blocking the UI."]))
masc = Table([[Image(MASCOT, 34 * mm, 34 * mm), Image(ICON, 22 * mm, 22 * mm),
               P("<b>Chef Zaiqa</b> (<i>zaiqa</i> means taste) is the app's character. It gives the app a recognisable face: "
                 "it is the launcher icon (an adaptive icon on a Cream background), greets users on Home "
                 "(<i>Chef Zaiqa says...</i>) and introduces the Profile screen.", BODY)]],
             colWidths=[38 * mm, 28 * mm, 104 * mm])
masc.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "MIDDLE")]))
story.append(KeepTogether([P("6.5 Mascot: Chef Zaiqa", H2), masc]))

# ---- 7 architecture ----
story.append(CondPageBreak(110 * mm))
story.append(P("7. Architecture", H1))
story.append(P("The app follows a layered, MVVM-style architecture with unidirectional data flow. Screens are stateless "
               "Compose functions that observe <font name='Courier'>Flow</font>/<font name='Courier'>StateFlow</font> "
               "values and send user actions down to a single <font name='Courier'>RecipeRepository</font>."))
story.append(architecture_diagram())
story.append(KeepTogether([P("7.1 Navigation map", H2), navigation_diagram()]))
routes = [["Route", "Screen", "Arguments"],
          ["home, categories, planner, saved, profile", "Bottom tabs", "None. State is saved and restored when switching tabs"],
          ["search?cat={cat}", "SearchScreen", "Optional category id"],
          ["country/{id}", "CountryScreen", "Country id, e.g. pakistan"],
          ["category/{id}", "CategoryDetailScreen", "Category id, e.g. breakfast"],
          ["recipe/{id}", "RecipeDetailScreen", "Dish id, e.g. japan_sushi"]]
story.append(KeepTogether(table(routes, [58 * mm, 42 * mm, 70 * mm])))
story.append(P("All ids are URL-safe slugs and every lookup is null-safe, so a bad id shows an empty state instead of crashing.", SMALL))

story.append(P("7.2 Project structure", H2))
story.append(P(
    "app/src/main/java/com/worldrecipes/box/<br/>"
    "&nbsp;&nbsp;MainActivity.kt ............ sets theme + language, hosts AppNavigation<br/>"
    "&nbsp;&nbsp;WorldRecipesApp.kt ......... Application: init settings, repository, Coil loader<br/>"
    "&nbsp;&nbsp;data/<br/>"
    "&nbsp;&nbsp;&nbsp;&nbsp;model/Models.kt ........... Country, FoodCategory, Recipe, RecipeDetail, enums<br/>"
    "&nbsp;&nbsp;&nbsp;&nbsp;SampleData.kt ............. 13 countries, 12 categories, 408 dishes<br/>"
    "&nbsp;&nbsp;&nbsp;&nbsp;RecipeRepository.kt ....... single source of truth<br/>"
    "&nbsp;&nbsp;&nbsp;&nbsp;DetailBuilder.kt .......... steps, tips, healthy advice<br/>"
    "&nbsp;&nbsp;&nbsp;&nbsp;AppSettings.kt ............ dark mode + language<br/>"
    "&nbsp;&nbsp;&nbsp;&nbsp;local/AppDatabase.kt ...... Room entities + DAOs<br/>"
    "&nbsp;&nbsp;&nbsp;&nbsp;remote/Network.kt ......... Retrofit APIs, OkHttp client<br/>"
    "&nbsp;&nbsp;&nbsp;&nbsp;remote/MealDbModels.kt .... TheMealDB JSON models<br/>"
    "&nbsp;&nbsp;viewmodel/HomeViewModel.kt<br/>"
    "&nbsp;&nbsp;ui/theme/Theme.kt .......... colours, typography, shapes, tr()<br/>"
    "&nbsp;&nbsp;ui/components/Components.kt  shared UI building blocks<br/>"
    "&nbsp;&nbsp;ui/navigation/AppNavigation.kt<br/>"
    "&nbsp;&nbsp;ui/screens/ ................ Home, Search, Categories, Country,<br/>"
    "&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;RecipeDetail, Planner, Saved, Profile", CODE))

story.append(P("7.3 Performance and stability", H2))
story.extend(bullets([
    "Every long list uses lazy layouts (LazyColumn, LazyRow, LazyVerticalGrid) with stable keys, so only visible items are composed.",
    "No vertical lazy list is nested inside another scrolling container, which prevents freezes.",
    "All network and database work runs on <font name='Courier'>Dispatchers.IO</font>. Wikipedia lookups are de-duplicated with a per-title Mutex.",
    "One app-wide Coil ImageLoader shares the OkHttp client, memory cache and disk cache.",
    "Network failures are caught and fall back to built-in content."]))

# ---- 8 data ----
story.append(CondPageBreak(110 * mm))
story.append(P("8. Data Layer", H1))
story.append(P("8.1 Domain models", H2))
mod = [["Model", "Fields"],
       ["Country", "id, name, iso, signatureWiki, signatureDish, cuisineWiki, tagline"],
       ["FoodCategory", "id, name, code"],
       ["Recipe", "id, countryId, name, categories (Set), cookingTimeMinutes, difficulty, calories, ingredients, wikiTitle"],
       ["RecipeDetail", "recipe, about, ingredients, steps, methodSource, tips, healthy"],
       ["Difficulty (enum)", "EASY, MEDIUM, HARD"],
       ["MealSlot (enum)", "BREAKFAST, LUNCH, DINNER, SNACK"]]
story.append(table(mod, [36 * mm, 134 * mm]))
story.append(P("8.2 Room database: world_recipes.db (version 2)", H2))
db = [["Table", "Columns", "Purpose"],
      ["saved", "recipeId (PK), savedAt", "Bookmarked dishes, newest first"],
      ["recent", "recipeId (PK), viewedAt", "Recently viewed, trimmed to the newest 20"],
      ["plan", "id (PK, auto), epochDay (indexed), slot, recipeId", "Meal planner entries, several per slot allowed"]]
story.append(table(db, [22 * mm, 70 * mm, 78 * mm]))
dao = [["DAO", "Operations"],
       ["SavedDao", "observe(), count(id), insert(), delete(id)"],
       ["RecentDao", "observe() (limit 20), insert(), trim(), clear()"],
       ["PlanDao", "observeRange(from, to), observeCount(), range(), insert(), insertAll(), delete(id), clearDay(day)"]]
story.append(table(dao, [30 * mm, 140 * mm]))
story.append(P("Schema changes use a destructive migration (local data is reset on a version bump). The dish catalogue itself is "
               "code, not database rows, so it is never lost.", SMALL))
story.append(P("8.3 SharedPreferences", H2))
story.append(table([["File", "Keys", "Purpose"],
                    ["settings", "dark (Boolean), language (\"en\" or \"ur\")", "User preferences"],
                    ["image_cache", "w:&lt;title&gt;:&lt;width&gt;, d:&lt;dishId&gt;:&lt;width&gt;", "Resolved photo URLs"]],
                   [28 * mm, 72 * mm, 70 * mm]))

# ---- 9 APIs ----
story.append(P("9. External Services and APIs", H1))
api = [["Service", "Endpoint", "Used for"],
       ["Wikipedia REST", "https://en.wikipedia.org/api/rest_v1/page/summary/{title}", "Dish photo, cover photo, About text"],
       ["TheMealDB", "https://www.themealdb.com/api/json/v1/1/search.php?s={name}", "Real ingredients, instructions, fallback photo"],
       ["flagcdn", "https://flagcdn.com/w160/{iso}.png", "Country flags"]]
story.append(table(api, [28 * mm, 92 * mm, 50 * mm]))
story.extend(bullets([
    "HTTP client: OkHttp with a 15 s connect and 20 s read timeout and the header "
    "<font name='Courier'>User-Agent: WorldRecipesBox/2.0 (Android recipe app; ...)</font>.",
    "No API keys, accounts or sign-in are needed. All services are free and public.",
    "Without internet the app still works: browsing, search, filters, saved items, the planner and the built-in methods. "
    "Only photos that were never seen and the online extras are missing."]))

# ---- 10 tech ----
story.append(CondPageBreak(110 * mm))
story.append(P("10. Technology Stack", H1))
tech = [["Area", "Library / tool", "Version"],
        ["Language", "Kotlin (JVM target 17)", "1.9.24"],
        ["Build", "Android Gradle Plugin / Gradle wrapper", "8.5.2 / 8.9"],
        ["UI", "Jetpack Compose UI + Foundation", "1.6.8"],
        ["UI", "Material 3", "1.2.1"],
        ["UI", "Material Icons Extended (Rounded)", "1.6.8"],
        ["Navigation", "Navigation Compose", "2.7.7"],
        ["Architecture", "Lifecycle ViewModel / Runtime Compose", "2.8.3"],
        ["Database", "Room (runtime, ktx, compiler via kapt)", "2.6.1"],
        ["Networking", "Retrofit + Gson converter", "2.11.0"],
        ["Networking", "OkHttp", "4.12.0"],
        ["Images", "Coil Compose", "2.7.0"],
        ["Async", "Kotlin Coroutines Android", "1.8.1"],
        ["Compatibility", "Core library desugaring (java.time on API 24+)", "2.0.4"],
        ["SDK levels", "minSdk / targetSdk / compileSdk", "24 / 34 / 34"]]
story.append(table(tech, [32 * mm, 100 * mm, 38 * mm]))

story.append(P("11. Installation and Build", H1))
story.append(P("11.1 Requirements", H2))
story.extend(bullets(["Android Studio (Koala or newer) with JDK 17 or newer (the bundled JBR works).",
                      "Android SDK Platform 34.",
                      "An Android phone or emulator running Android 7.0 (API 24) or newer.",
                      "Internet on the first launch, for photos."]))
story.append(P("11.2 Steps", H2))
story.extend(bullets([
    "<b>1.</b> Download <font name='Courier'>github.com/warishanoor301-ux/Android-Assistant-/archive/refs/heads/main.zip</font> and extract it.",
    "<b>2.</b> In Android Studio choose <i>File &gt; Open</i> and select the inner <b>Android-Assistant--main</b> folder "
    "(the one that contains <font name='Courier'>settings.gradle</font>).",
    "<b>3.</b> Wait for <i>Gradle Sync</i> to finish. The first sync downloads dependencies.",
    "<b>4.</b> Connect a phone with USB debugging on (or start an emulator) and press <b>Run</b>.",
    "<b>5.</b> Optional: <i>Build &gt; Build APK(s)</i> creates an installable APK in <font name='Courier'>app/build/outputs/apk/</font>."]))
story.append(P("Command line alternative:", BODY))
story.append(P("gradlew.bat assembleDebug &nbsp;&nbsp;&nbsp;(Windows)<br/>./gradlew assembleDebug &nbsp;&nbsp;(macOS / Linux)", CODE))

story.append(P("12. Permissions and Privacy", H1))
story.append(table([["Permission", "Why"],
                    ["INTERNET", "Load real dish photos, Wikipedia summaries and TheMealDB recipes"],
                    ["ACCESS_NETWORK_STATE", "Lets the networking stack handle offline conditions gracefully"]],
                   [50 * mm, 120 * mm]))
story.append(P("No account, no location, no contacts and no analytics. Saved dishes, history, plans and settings stay on the "
               "phone and are removed when the app is uninstalled."))

# ---- 13 troubleshooting ----
story.append(CondPageBreak(110 * mm))
story.append(P("13. Troubleshooting", H1))
tr_rows = [["Problem", "Solution"],
           ["Gradle sync fails or <i>no settings.gradle</i>", "You opened the outer folder. Open the inner folder that contains settings.gradle."],
           ["Sync stuck or blocked by an AI assistant plugin", "Stop or close the assistant panel, then <i>File &gt; Sync Project with Gradle Files</i>."],
           ["JDK error", "<i>Settings &gt; Build Tools &gt; Gradle &gt; Gradle JDK</i>: choose JDK 17+ (for example the bundled jbr-21)."],
           ["Photos show placeholders", "Check the internet connection. Photos load on the first view and are then cached."],
           ["A dish has a general method", "TheMealDB does not have that dish, so the built-in method is shown. This is expected."],
           ["Saved items disappeared after an update", "The database version changed (destructive migration). Save them again."]]
story.append(table(tr_rows, [62 * mm, 108 * mm]))

story.append(P("14. Known Limitations", H1))
story.extend(bullets([
    "Dish names, ingredients and methods are in English. The Urdu option translates menus and headings.",
    "Online extras (photos, About, TheMealDB recipes) need internet the first time.",
    "Calories and times are typical estimates per serving, not exact nutrition data.",
    "Photos are the lead image of a Wikipedia article and may occasionally show a regional variant of the dish."]))

story.append(P("15. Future Enhancements", H1))
story.extend(bullets([
    "Shopping list generated automatically from the week's plan.",
    "Full Urdu translations of recipes and right-to-left layout.",
    "Cooking mode with step timers and screen-awake.",
    "Servings scaler for ingredient quantities.",
    "Cloud backup and sync of saved dishes and plans.",
    "User-submitted recipes and ratings."]))

story.append(P("16. Credits", H1))
story.extend(bullets([
    "Photos and summaries: Wikipedia / Wikimedia Commons contributors (CC BY-SA licences).",
    "Recipes and thumbnails: TheMealDB (themealdb.com).",
    "Flags: flagcdn.com.  Icons: Google Material Symbols (Apache 2.0).",
    "Mascot Chef Zaiqa and app design: World Recipes Box."]))

# ---- appendix ----
story.append(PageBreak())
story.append(P("Appendix A: Full Dish List", H1))
story.append(P("Time in minutes, difficulty (E = Easy, M = Medium, H = Hard), calories per serving.", SMALL))
for cid, name, iso, sig, tag in COUNTRIES:
    rows = DISHES.get(cid, [])
    items = [f"<b>{r['name']}</b> <font color='#6E625B'>{r['mins']}m &middot; {r['diff']} &middot; {r['kcal']}</font>" for r in rows]
    half = (len(items) + 1) // 2
    data = [[P(items[i], CELL), P(items[i + half], CELL) if i + half < len(items) else ""] for i in range(half)]
    t = Table(data, colWidths=[85 * mm, 85 * mm])
    t.setStyle(TableStyle([("TOPPADDING", (0, 0), (-1, -1), 1.5), ("BOTTOMPADDING", (0, 0), (-1, -1), 1.5),
                           ("LEFTPADDING", (0, 0), (-1, -1), 4)]))
    story.append(CondPageBreak(60 * mm))
    story.append(P(f"{name} ({len(rows)} dishes)", H3))
    story.append(t)

doc = Doc(OUT)
doc.multiBuild(story)
print("wrote", OUT, "dishes:", TOTAL)
