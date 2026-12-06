"""
Generates docs/World_Recipes_Box_Documentation.pdf (2-page summary).

    python -m pip install reportlab
    python docs/build_docs.py

Counts are read from SampleData.kt so the document always matches the code.
"""
import os
import re
from datetime import date

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    BaseDocTemplate, Frame, PageTemplate, Paragraph, Spacer, Table, TableStyle, Image, KeepTogether,
)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "docs", "World_Recipes_Box_Documentation.pdf")
SAMPLE = os.path.join(ROOT, "app/src/main/java/com/worldrecipes/box/data/SampleData.kt")
MASCOT = os.path.join(ROOT, "branding/mascot_square.png")

TERRA = colors.HexColor("#C96F4A")
CREAM = colors.HexColor("#FFF9F1")
INK = colors.HexColor("#2B2522")
SOFT = colors.HexColor("#6E625B")
TINT = colors.HexColor("#F6E6DD")
LINE = colors.HexColor("#EBCDBE")

# ---------- numbers from code ----------
src = open(SAMPLE, encoding="utf-8").read()
N_CATS = len(re.findall(r'FoodCategory\(', src))
COUNTRIES = re.findall(r'Country\("\w+", "([^"]+)"', src)
RAW = re.findall(r'"\w+" to """(.*?)"""', src, re.S)
N_DISHES = sum(len([l for l in b.strip().splitlines() if l.count("|") >= 6]) for b in RAW)

# ---------- styles ----------
B = ParagraphStyle("b", fontName="Helvetica", fontSize=8.6, leading=11.6, textColor=INK, spaceAfter=3)
BL = ParagraphStyle("bl", parent=B, leftIndent=9, bulletIndent=1, spaceAfter=1.6)
C = ParagraphStyle("c", parent=B, fontSize=8.1, leading=10.4, spaceAfter=0)
CH = ParagraphStyle("ch", parent=C, fontName="Helvetica-Bold", textColor=CREAM)
H = ParagraphStyle("h", parent=B, fontName="Helvetica-Bold", fontSize=11.2, leading=14, textColor=TERRA,
                   spaceBefore=6, spaceAfter=3, keepWithNext=1)
W = 170 * mm   # text width


def P(t, s=B):
    return Paragraph(t, s)


def bl(items):
    return [Paragraph(i, BL, bulletText="\u2022") for i in items]


def tbl(rows, widths, header=True):
    data = [[Paragraph(c, CH if header and r == 0 else C) for c in row] for r, row in enumerate(rows)]
    t = Table(data, colWidths=widths, repeatRows=1 if header else 0)
    st = [("VALIGN", (0, 0), (-1, -1), "TOP"),
          ("LEFTPADDING", (0, 0), (-1, -1), 4), ("RIGHTPADDING", (0, 0), (-1, -1), 4),
          ("TOPPADDING", (0, 0), (-1, -1), 2.4), ("BOTTOMPADDING", (0, 0), (-1, -1), 2.4),
          ("LINEBELOW", (0, 0), (-1, -1), 0.4, LINE), ("BOX", (0, 0), (-1, -1), 0.5, LINE)]
    if header:
        st.append(("BACKGROUND", (0, 0), (-1, 0), TERRA))
    for i in range(1 if header else 0, len(data)):
        if i % 2 == 0:
            st.append(("BACKGROUND", (0, i), (-1, i), CREAM))
    t.setStyle(TableStyle(st))
    return t


def two_col(left, right, gap=6 * mm):
    w = (W - gap) / 2
    t = Table([[left, right]], colWidths=[w + gap / 2, w + gap / 2])
    t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"),
                           ("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (0, 0), gap / 2),
                           ("LEFTPADDING", (1, 0), (1, 0), gap / 2), ("RIGHTPADDING", (1, 0), (1, 0), 0),
                           ("TOPPADDING", (0, 0), (-1, -1), 0), ("BOTTOMPADDING", (0, 0), (-1, -1), 0)]))
    return t


class Doc(BaseDocTemplate):
    def __init__(self, fn):
        super().__init__(fn, pagesize=A4, leftMargin=20 * mm, rightMargin=20 * mm, topMargin=16 * mm,
                         bottomMargin=14 * mm, title="World Recipes Box - Documentation",
                         author="World Recipes Box", subject="Android app documentation v2.0")
        self.addPageTemplates([PageTemplate("p", frames=[Frame(self.leftMargin, self.bottomMargin, self.width,
                                                               self.height, id="f", leftPadding=0,
                                                               rightPadding=0, topPadding=0, bottomPadding=0)],
                                            onPage=self.chrome)])

    def chrome(self, c, d):
        c.saveState()
        c.setFillColor(TERRA)
        c.rect(0, A4[1] - 7 * mm, A4[0], 7 * mm, fill=1, stroke=0)
        c.setFillColor(CREAM)
        c.setFont("Helvetica-Bold", 7.5)
        c.drawString(20 * mm, A4[1] - 4.7 * mm, "WORLD RECIPES BOX  |  APP DOCUMENTATION")
        c.setFont("Helvetica", 7.5)
        c.drawRightString(A4[0] - 20 * mm, A4[1] - 4.7 * mm, f"Version 2.0  |  {date.today().strftime('%B %Y')}")
        c.setFillColor(SOFT)
        c.setFont("Helvetica", 7)
        c.drawString(20 * mm, 7 * mm, "github.com/warishanoor301-ux/WorldRecipesBox1")
        c.drawRightString(A4[0] - 20 * mm, 7 * mm, f"Page {d.page} of 2")
        c.restoreState()


s = []

# ---------- title block ----------
title = [P("World Recipes Box", ParagraphStyle("t", parent=B, fontName="Helvetica-Bold", fontSize=22,
                                                leading=26, textColor=TERRA, spaceAfter=1)),
         P("Cook the world, one dish at a time", ParagraphStyle("st", parent=B, fontSize=10, textColor=SOFT,
                                                                 spaceAfter=5)),
         P("<b>World Recipes Box</b> is a native Android recipe app built with <b>Kotlin and Jetpack Compose</b>. "
           f"Users can explore <b>{N_DISHES} famous dishes from {len(COUNTRIES)} countries</b> across "
           f"<b>{N_CATS} categories</b>, open full recipes with <b>real photographs</b>, save favourites and plan "
           "meals for any day or a whole week. Browsing and search work offline. Real photos and extra recipe "
           "details come from Wikipedia and TheMealDB.", B)]
head = Table([[title, Image(MASCOT, 30 * mm, 30 * mm)]], colWidths=[W - 34 * mm, 34 * mm])
head.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("LEFTPADDING", (0, 0), (-1, -1), 0),
                          ("RIGHTPADDING", (0, 0), (-1, -1), 0)]))
s.append(head)

stats = [(str(len(COUNTRIES)), "Countries"), (str(N_CATS), "Categories"), (str(N_DISHES), "Real dishes"),
         ("5", "Main tabs"), ("2", "Brand colours")]
cells = [P(f"<font size=14 color='#C96F4A'><b>{v}</b></font><br/><font size=7.5 color='#6E625B'>{l}</font>",
           ParagraphStyle("sc", parent=B, alignment=1, leading=15, spaceAfter=0)) for v, l in stats]
st = Table([cells], colWidths=[W / 5] * 5)
st.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), CREAM), ("BOX", (0, 0), (-1, -1), 0.5, LINE),
                        ("INNERGRID", (0, 0), (-1, -1), 0.5, LINE), ("TOPPADDING", (0, 0), (-1, -1), 4),
                        ("BOTTOMPADDING", (0, 0), (-1, -1), 4)]))
s += [Spacer(1, 4), st]

s.append(P("Countries: " + ", ".join(COUNTRIES) + ".", ParagraphStyle("cn", parent=B, fontSize=8, textColor=SOFT,
                                                                        spaceBefore=4)))

# ---------- features ----------
s.append(P("1. Key Features", H))
left = bl([
    "<b>Explore by country</b>: cards with a real photo of each country's signature dish and its flag. Tapping one opens all its dishes.",
    f"<b>{N_CATS} categories</b>: Breakfast, Lunch, Dinner, Healthy, Fast Food, Sweets, Ice Cream, Lazy Foods, Street Food, BBQ &amp; Party, Beverages, Traditional.",
    "<b>Category filters</b>: Difficulty, Cooking time (15 / 30 / 60 min, over 1 h), Country, and Sort (Popular, Quickest, Lightest, A-Z).",
    "<b>Smart search</b> by dish name, country or ingredient, with category and country chips.",
    "<b>Dish of the day</b>, <b>Random dishes</b> (each shows its country) and <b>Recently viewed</b> on Home.",
])
right = bl([
    "<b>Recipe detail</b>: real photo, country, time, difficulty, calories, Wikipedia summary, ingredient checklist, method, tips and <i>How to make it healthy</i>.",
    "<b>Meal Planner</b>: monthly calendar, week strip, Breakfast / Lunch / Dinner / Snack slots, Auto-plan week and Clear day.",
    "<b>Saved recipes</b> with a bookmark, plus <b>Share</b> to any app.",
    "<b>Dark mode</b> and <b>English / Urdu</b> interface (in Profile).",
    "<b>Mascot Chef Zaiqa</b> as the launcher icon and brand character. No emojis anywhere.",
])
s.append(two_col(left, right))

# ---------- screens ----------
s.append(P("2. Screens", H))
s.append(tbl([
    ["Screen", "Purpose and main elements"],
    ["<b>Home</b>", "Greeting, search bar, category shortcuts, Dish of the day, country cards, Recently viewed, Random dishes, Today's menu."],
    ["<b>Categories</b>", "Grid of 12 categories. Opening one shows its dishes in a grid with filters for difficulty, time, country and sort."],
    ["<b>Planner</b>", "Calendar with dots on planned days, four meal slots per day, a dish picker with search, Auto-plan week and Clear day."],
    ["<b>Saved</b>", "Bookmarked dishes, newest first. Tap the bookmark again to remove."],
    ["<b>Profile</b>", "Chef Zaiqa card, stats (saved, planned, viewed), Dark mode switch, English / Urdu toggle, About."],
    ["<b>Search</b>", "Instant offline search with Category and Country filter chips and a result count."],
    ["<b>Country</b>", "Signature-dish header photo with flag and stats, and dishes grouped by category tabs."],
    ["<b>Recipe</b>", "Full recipe, Add to planner (Today, Tomorrow or any date, plus meal slot), Save, Share, More from this country."],
], [24 * mm, W - 24 * mm]))

# ---------- functions ----------
s.append(P("3. How It Works (Functions)", H))
fl = bl([
    "<b>Search</b>: filters the in-memory catalogue by category, country and text (name, country or ingredient). Names starting with the query rank first.",
    "<b>Real photos</b>: Wikipedia article image first, then the TheMealDB thumbnail, then the country's cuisine image. URLs and images are cached (150 MB disk) for offline use.",
    "<b>Recipe builder</b>: built-in steps, tips and healthy advice by dish type. These upgrade to real TheMealDB ingredients and instructions when available.",
])
fr = bl([
    "<b>Planner</b>: each entry stores (day, slot, dish) in Room. Auto-plan fills only empty slots of the week from matching categories.",
    "<b>Dish of the day</b>: chosen by date, so it stays the same all day and changes daily.",
    "<b>Recently viewed</b> keeps the last 20 dishes. <b>Saved</b> and the planner update live through Kotlin Flow.",
    "<b>Settings</b>: dark mode and language are stored in SharedPreferences and applied app-wide.",
])
s.append(two_col(fl, fr))

# ---------- theme ----------
s.append(P("4. Theme and Design", H))
sw = Table([[P("<font color='#FFF9F1'><b>Terracotta</b><br/>#C96F4A<br/><font size=7>Primary: buttons, icons, headers</font></font>",
               ParagraphStyle("s1", parent=C, leading=10.5)),
             P("<b>Cream</b><br/>#FFF9F1<br/><font size=7 color='#6E625B'>Background, text on terracotta</font>",
               ParagraphStyle("s2", parent=C, leading=10.5))]], colWidths=[40 * mm, 40 * mm])
sw.setStyle(TableStyle([("BACKGROUND", (0, 0), (0, 0), TERRA), ("BACKGROUND", (1, 0), (1, 0), CREAM),
                        ("BOX", (0, 0), (-1, -1), 0.6, TERRA), ("INNERGRID", (0, 0), (-1, -1), 0.6, TERRA),
                        ("TOPPADDING", (0, 0), (-1, -1), 5), ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
                        ("LEFTPADDING", (0, 0), (-1, -1), 6)]))
tr = bl([
    "<b>Two brand colours only</b>, solid, with no gradients. Light tints of Terracotta are used for chips and outlines.",
    "<b>Dark mode</b>: neutral dark surfaces (#1B1816 / #26221F) with a Terracotta accent and Cream text.",
    "<b>Typography</b>: Material 3 scale, from ExtraBold headlines (26-32 sp) to 14-16 sp body text.",
    "<b>Shapes</b>: rounded corners of 12 / 18 / 26 dp. <b>Icons</b>: Material Rounded vectors.",
    "<b>Imagery</b>: real food photographs only, never AI, cartoons or emojis.",
])
s.append(two_col([sw, Spacer(1, 4), P("Mascot <b>Chef Zaiqa</b> (<i>zaiqa</i> means taste) gives the app a recognisable "
                                      "identity on the launcher icon, Home and Profile.", B)], tr))

# ---------- architecture & tech ----------
s.append(P("5. Architecture and Technology", H))
al = bl([
    "<b>Pattern</b>: MVVM with unidirectional data flow. Compose screens observe Flow / StateFlow and call a single <b>RecipeRepository</b>.",
    "<b>Layers</b>: UI (screens, components, theme, navigation), then state (ViewModel, AppSettings), then data (catalogue, Room, network, image cache).",
    "<b>Navigation</b>: 5 bottom tabs plus routes search, country/{id}, category/{id} and recipe/{id}.",
    "<b>Stability</b>: lazy lists with stable keys, all I/O on Dispatchers.IO, and null-safe lookups with network fallbacks.",
])
ar = [tbl([
    ["Area", "Technology"],
    ["Language / UI", "Kotlin 1.9.24, Jetpack Compose 1.6.8, Material 3 1.2.1"],
    ["Navigation / state", "Navigation Compose 2.7.7, Lifecycle 2.8.3, Coroutines 1.8.1"],
    ["Storage", "Room 2.6.1 (saved, recent, plan), SharedPreferences"],
    ["Network / images", "Retrofit 2.11, OkHttp 4.12, Coil 2.7"],
    ["Build", "AGP 8.5.2, Gradle 8.9, JDK 17, minSdk 24, target 34"],
], [27 * mm, (W - 6 * mm) / 2 - 27 * mm])]
s.append(two_col(al, ar))

# ---------- data / APIs ----------
s.append(P("6. Data and External Services", H))
s.append(tbl([
    ["Source", "Used for"],
    ["<b>Built-in catalogue</b> (SampleData.kt)", f"{N_DISHES} dishes: name, categories, time, difficulty, calories, ingredients. Works offline."],
    ["<b>Room database</b> (world_recipes.db)", "Tables: <i>saved</i> (bookmarks), <i>recent</i> (last 20 viewed), <i>plan</i> (meal planner entries)."],
    ["<b>Wikipedia REST API</b>", "Real dish photos and the <i>About this dish</i> summary."],
    ["<b>TheMealDB API</b>", "Real ingredients, measures and instructions when the dish exists, plus a fallback photo."],
    ["<b>flagcdn.com</b>", "Country flag images."],
], [52 * mm, W - 52 * mm]))

# ---------- install / privacy ----------
s.append(P("7. Installation", H))
il = bl([
    "Download <b>github.com/warishanoor301-ux/WorldRecipesBox1</b> (Code, then Download ZIP) and extract it.",
    "In Android Studio choose File, then Open, and select the folder that contains <i>settings.gradle</i>.",
    "Wait for Gradle Sync, connect a phone (Android 7.0+) or emulator, and press <b>Run</b>.",
])
ir = bl([
    "<b>Permissions</b>: INTERNET and ACCESS_NETWORK_STATE, for photos and online recipes only.",
    "<b>Privacy</b>: no account, location or analytics. All data stays on the phone.",
    "<b>Note</b>: use the internet on first launch so photos load. They are cached afterwards.",
])
s.append(KeepTogether([two_col(il, ir)]))

doc = Doc(OUT)
doc.build(s)
print("wrote", OUT, "| dishes", N_DISHES)
