#!/usr/bin/env python3
"""
Genera docs/arbol_genealogico.png (3200x2200 px) leyendo métricas reales
de data/arbol_completo.json con Pillow (PIL).
"""

import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / "data" / "arbol_completo.json"
OUT_PNG = ROOT / "docs" / "arbol_genealogico.png"

FONT_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"

# Paleta archivística sobria
BG = "#F7F4EC"
PANEL_BG = "#FCF9F2"
BORDER = "#C8BEA8"
INK = "#1F2421"
MUTED = "#595E5A"

C_CAMARA = "#1E4D7B"
C_MENENDEZ = "#2B6E4E"
C_PORTE = "#7A3E65"
C_SEFARDI = "#9A6324"
C_MEDIEVAL = "#6C4A2F"
C_PUENTES = "#3B6978"
C_NUCLEO = "#2C3E50"


def load_fonts():
    return {
        "h1": ImageFont.truetype(FONT_SERIF, 44),
        "h2": ImageFont.truetype(FONT_SERIF, 24),
        "h3": ImageFont.truetype(FONT_BOLD, 19),
        "card_title": ImageFont.truetype(FONT_BOLD, 15),
        "card_sub": ImageFont.truetype(FONT_REG, 13),
        "small": ImageFont.truetype(FONT_REG, 12),
        "badge": ImageFont.truetype(FONT_BOLD, 15),
    }


def draw_dashed_line(draw: ImageDraw.ImageDraw, p1, p2, fill, width=2, dash=8, gap=6):
    x1, y1 = p1
    x2, y2 = p2
    dx = x2 - x1
    dy = y2 - y1
    dist = (dx * dx + dy * dy) ** 0.5
    if dist == 0:
        return
    ux, uy = dx / dist, dy / dist
    pos = 0.0
    while pos < dist:
        end = min(pos + dash, dist)
        sx, sy = x1 + ux * pos, y1 + uy * pos
        ex, ey = x1 + ux * end, y1 + uy * end
        draw.line([(sx, sy), (ex, ey)], fill=fill, width=width)
        pos += dash + gap


def draw_conf_badge(draw: ImageDraw.ImageDraw, cx, cy, conf: str, color: str):
    r = 6
    if conf == "confirmed":
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=color, outline=color)
    elif conf == "probable":
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill="#FFFFFF", outline=color, width=2)
        draw.pieslice([cx - r, cy - r, cx + r, cy + r], 90, 270, fill=color)
    else:  # hypothesis
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill="#FFFFFF", outline=color, width=2)


def draw_card(draw: ImageDraw.ImageDraw, x, y, w, h, title, line1="", line2="",
              accent=C_NUCLEO, conf="confirmed", dashed=False, fonts=None):
    fill = "#FFFFFF" if not dashed else "#FBF8F0"
    outline = accent if not dashed else MUTED
    if dashed:
        draw.rectangle([x, y, x + w, y + h], fill=fill)
        draw_dashed_line(draw, (x, y), (x + w, y), outline, width=2)
        draw_dashed_line(draw, (x + w, y), (x + w, y + h), outline, width=2)
        draw_dashed_line(draw, (x + w, y + h), (x, y + h), outline, width=2)
        draw_dashed_line(draw, (x, y + h), (x, y), outline, width=2)
    else:
        draw.rounded_rectangle([x, y, x + w, y + h], radius=8, fill=fill, outline=BORDER, width=2)
    # Barra lateral de color
    draw.rectangle([x + 2, y + 4, x + 9, y + h - 4], fill=accent)
    draw_conf_badge(draw, x + w - 16, y + 16, conf, accent)

    tx = x + 18
    draw.text((tx, y + 8), title, fill=INK, font=fonts["card_title"])
    if line1:
        draw.text((tx, y + 29), line1, fill=MUTED, font=fonts["card_sub"])
    if line2:
        draw.text((tx, y + 47), line2, fill=MUTED, font=fonts["small"])


def ortho_connect(draw: ImageDraw.ImageDraw, p_top, p_bot, color=MUTED, dashed=False):
    x1, y1 = p_top
    x2, y2 = p_bot
    ym = (y1 + y2) // 2
    segs = [((x1, y1), (x1, ym)), ((x1, ym), (x2, ym)), ((x2, ym), (x2, y2))]
    for a, b in segs:
        if dashed:
            draw_dashed_line(draw, a, b, color, width=2)
        else:
            draw.line([a, b], fill=color, width=2)


def main():
    with open(DATA_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)
    stats = data["stats"]
    by_conf = stats.get("by_confidence", {})

    W, H = 3200, 2200
    img = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(img)
    fonts = load_fonts()

    # Marco exterior
    draw.rectangle([18, 18, W - 18, H - 18], outline=BORDER, width=3)

    # Encabezado
    draw.text((52, 38), "Árbol Genealógico — Jorge Eduardo Cámara Porte Petit", fill=INK, font=fonts["h1"])
    draw.text(
        (52, 94),
        "Compilación documental unificada (Yucatán · Coahuila · Jalisco · Veracruz · Cuba · Béarn · Castilla/Europa) | Estándar de prueba genealógica",
        fill=MUTED,
        font=fonts["h3"],
    )

    # Métricas en vivo
    metrics = [
        (f"Individuos: {stats['total_individuals']}", C_NUCLEO),
        (f"Familias: {stats['total_families']}", C_NUCLEO),
        (f"Fuentes únicas: {stats['total_unique_sources']}", C_PUENTES),
        (f"Gen {stats['min_generation']} → Gen {stats['max_generation']} ({stats['earliest_century']} – {stats['latest_century']})", C_MEDIEVAL),
        (f"● Confirmado: {by_conf.get('confirmed', 0)}", C_MENENDEZ),
        (f"◐ Probable: {by_conf.get('probable', 0)}", C_CAMARA),
        (f"○ Hipótesis: {by_conf.get('hypothesis', 0)}", C_SEFARDI),
    ]
    mx = 52
    my = 132
    for label, col in metrics:
        tw = draw.textlength(label, font=fonts["badge"])
        bw = int(tw) + 26
        draw.rounded_rectangle([mx, my, mx + bw, my + 32], radius=6, fill="#FFFFFF", outline=col, width=2)
        draw.text((mx + 13, my + 7), label, fill=col, font=fonts["badge"])
        mx += bw + 14

    # =========================================================================
    # PANEL SUPERIOR: Pedigrí Nuclear y 4 Líneas (Gen 0 -> Gen 6)
    # =========================================================================
    draw.rounded_rectangle([40, 182, W - 40, 1020], radius=12, fill=PANEL_BG, outline=BORDER, width=2)
    draw.text((62, 196), "PEDIGRÍ NUCLEAR Y CUATRO LÍNEAS PRINCIPALES (GEN 0 → GEN 6)", fill=C_NUCLEO, font=fonts["h2"])

    # Gen 0 (y=240)
    draw_card(draw, 1260, 240, 440, 68, "Jorge Eduardo Cámara Porte Petit (I0001)",
              "Probando · Gen 0 · Mérida, Yucatán", "Hijo de Javier Eduardo y Claudia Marcela",
              accent=C_NUCLEO, conf="confirmed", fonts=fonts)
    draw_card(draw, 1730, 240, 360, 68, "Marcela Cámara Porte Petit",
              "Hermana · Gen 0 · Mérida, Yucatán", "Diario de Yucatán (20 jun 2021)",
              accent=C_NUCLEO, conf="confirmed", fonts=fonts)

    # Gen 1 (y=345)
    draw_card(draw, 930, 345, 450, 68, "C.P. Javier Eduardo Cámara Menéndez",
              "Padre · Gen 1 · Mérida, Yucatán", "8 hermanos Cámara Menéndez documentados",
              accent=C_CAMARA, conf="confirmed", fonts=fonts)
    draw_card(draw, 1520, 345, 460, 68, "Claudia Marcela Porte Petit González",
              "Madre · Gen 1 · Mérida, Yucatán", "Ruta materna sefardí objetivo (Electrónica González)",
              accent=C_PORTE, conf="confirmed", fonts=fonts)
    draw_card(draw, 2020, 345, 430, 68, "Tíos documentados (Gen 1)",
              "8 tíos Cámara Menéndez (con cónyuges)", "Alejandro Porte Petit González (colateral probable)",
              accent=C_PUENTES, conf="confirmed", fonts=fonts)

    ortho_connect(draw, (1480, 308), (1155, 345), C_CAMARA)
    ortho_connect(draw, (1480, 308), (1750, 345), C_PORTE)
    draw.line([(1380, 379), (1520, 379)], fill=INK, width=2)

    # Gen 2 (y=455)
    draw_card(draw, 540, 455, 410, 68, "Héctor Humberto Cámara Rivas",
              "Abuelo paterno · 1925 – 4 abr 2010", "5 hermanos Cámara Rivas documentados",
              accent=C_CAMARA, conf="confirmed", fonts=fonts)
    draw_card(draw, 1000, 455, 410, 68, "Berta Noemí Menéndez Navarrete",
              "Abuela paterna · ca. 1935 – viva", "Vda. de Cámara · Mérida, Yucatán",
              accent=C_MENENDEZ, conf="confirmed", fonts=fonts)
    draw_card(draw, 1520, 455, 440, 68, "Adalberto Porte Petit González",
              "Abuelo materno · Gen 2 · Confirmado", "Enlace exacto con Gen 3 Porte-Petit en revisión civil",
              accent=C_PORTE, conf="confirmed", dashed=False, fonts=fonts)
    draw_card(draw, 2000, 455, 450, 68, "Marcela González Azuela",
              "Abuela materna · Gen 2 · 1949 – fallecida", "FamilySearch KK1G-SV8 · Coahuila / Lagos de Moreno",
              accent=C_SEFARDI, conf="confirmed", dashed=False, fonts=fonts)

    ortho_connect(draw, (1155, 413), (745, 455), C_CAMARA)
    ortho_connect(draw, (1155, 413), (1205, 455), C_MENENDEZ)
    ortho_connect(draw, (1750, 413), (1740, 455), C_PORTE, dashed=False)
    ortho_connect(draw, (1750, 413), (2225, 455), C_SEFARDI, dashed=False)

    # Gen 3 (y=570)
    draw_card(draw, 140, 570, 360, 68, "Carlos Cámara Gómez",
              "Bisabuelo · n. 1893-01-02 · Yucatán", "Hijo de Pablo Cámara Ávila",
              accent=C_CAMARA, conf="confirmed", fonts=fonts)
    draw_card(draw, 520, 570, 360, 68, "María Isabel Rivas Encalada",
              "Bisabuela · Yucatán", "Hija de Porfirio A. Rivas Cámara",
              accent=C_CAMARA, conf="confirmed", fonts=fonts)
    draw_card(draw, 920, 570, 380, 68, "Abel Menéndez Romero",
              "Bisabuelo · 1905 – 1986 · Mérida", "Hijo de Carlos R. Menéndez González",
              accent=C_MENENDEZ, conf="confirmed", fonts=fonts)
    draw_card(draw, 1320, 570, 380, 68, "María Navarrete Ruz",
              "Bisabuela · †1969-10-20 · Mérida", "Hija de Felipe Neri Navarrete López",
              accent=C_MENENDEZ, conf="confirmed", fonts=fonts)
    draw_card(draw, 1740, 570, 420, 68, "Pedro Celestino Porte-Petit Candaudap",
              "Contexto Gen 3 · 1910 – 2002 · Veracruz/CDMX", "c. María Isabel de las Nieves Moreno",
              accent=C_PORTE, conf="probable", dashed=True, fonts=fonts)
    draw_card(draw, 2200, 570, 510, 68, "Dr. Antonio González Cárdenas × Mª Luz Azuela",
              "Bisabuelos Gen 3 · 1908–1977 (Coah.) × 1911–1998 (Jal.)", "→ Dr. Mariano Azuela (1873–1952) × Carmen Rivera",
              accent=C_SEFARDI, conf="confirmed", dashed=False, fonts=fonts)

    ortho_connect(draw, (745, 523), (320, 570), C_CAMARA)
    ortho_connect(draw, (745, 523), (700, 570), C_CAMARA)
    ortho_connect(draw, (1205, 523), (1110, 570), C_MENENDEZ)
    ortho_connect(draw, (1205, 523), (1510, 570), C_MENENDEZ)
    ortho_connect(draw, (1740, 523), (1950, 570), C_PORTE, dashed=True)
    ortho_connect(draw, (2225, 523), (2455, 570), C_SEFARDI, dashed=False)

    # Gen 4 (y=690) — 8 tarjetas de 355px de ancho (paso 382px)
    gen4_cards = [
        (70, "Pablo Cámara Ávila", "Gen 4 · 1862 – 1943 · Mérida", "→ Néstor Cámara Arjona", C_CAMARA, "confirmed"),
        (452, "Leopoldina Gómez Bolio", "Gen 4 · 1864 – 1935", "→ Pío A. Gómez Herrera", C_CAMARA, "confirmed"),
        (834, "Porfirio A. Rivas Cámara", "Gen 4 · 1866 – 1944", "→ José L. Rivas Meneses", C_CAMARA, "confirmed"),
        (1216, "Mª Leonor Encalada Gutiérrez", "Gen 4 · ca. 1876 –", "→ Primo W. Encalada", C_CAMARA, "probable"),
        (1598, "Carlos R. Menéndez González", "Gen 4 · 1872 Tixkokob – 1961", "Fundador Diario de Yucatán", C_MENENDEZ, "confirmed"),
        (1980, "Flora Romero", "Gen 4 · Yucatán", "c. Carlos R. Menéndez", C_MENENDEZ, "confirmed"),
        (2362, "Felipe Neri Navarrete López", "Gen 4 · 1882 – 1950", "c. Ana Gabriela Ruz Ruz", C_MENENDEZ, "probable"),
        (2744, "Georges A. Porte-Petit Troubel", "Gen 4 · 1871 – 1949", "c. Josefina Candaudap Batiza", C_PORTE, "confirmed"),
    ]
    for cx, t, l1, l2, acc, cf in gen4_cards:
        draw_card(draw, cx, 690, 355, 68, t, l1, l2, accent=acc, conf=cf, fonts=fonts)

    # Conectores Gen 3 -> Gen 4
    ortho_connect(draw, (320, 638), (247, 690), C_CAMARA)
    ortho_connect(draw, (320, 638), (629, 690), C_CAMARA)
    ortho_connect(draw, (700, 638), (1011, 690), C_CAMARA)
    ortho_connect(draw, (700, 638), (1393, 690), C_CAMARA)
    ortho_connect(draw, (1110, 638), (1775, 690), C_MENENDEZ)
    ortho_connect(draw, (1110, 638), (2157, 690), C_MENENDEZ)
    ortho_connect(draw, (1510, 638), (2539, 690), C_MENENDEZ)
    ortho_connect(draw, (1950, 638), (2921, 690), C_PORTE)

    # Gen 5-6 (y=815 & y=915)
    gen5_cards = [
        (70, "Néstor Cámara Arjona", "Gen 5 · 1827 – 1880 Cuzamá", "c. Mª Paula Ávila Ayala (1850)", C_PUENTES, "confirmed"),
        (452, "Pío Agustín Gómez Herrera", "Gen 5 · 1834 – 1887 Mérida", "c. Juana P. Bolio Ramón (1863)", C_PUENTES, "confirmed"),
        (834, "José Lorenzo Rivas Meneses", "Gen 5 · n. 1819 Mérida", "c. Martina Cámara y Pérez", C_PUENTES, "confirmed"),
        (1216, "Primo W. Encalada Vallado", "Gen 5 · 1850 – 1915 Mérida", "c. Amalia Gutiérrez de la Concha", C_PUENTES, "probable"),
        (1598, "Antonio M. G. Menéndez de la Peña", "Gen 5 · 1845 – 1912 · Remedios, Cuba", "c. Ángela Rosalía González-Benítez", C_MENENDEZ, "confirmed"),
        (1980, "Padres de Felipe N. Navarrete", "Gen 5 · Mérida, Yucatán", "¿López? / pendientes de acta", C_MENENDEZ, "hypothesis"),
        (2362, "Jean Porte-Petit Casaurang", "Gen 5 · 1840 Cardesse – 1888 MX", "c. Filomena Troubel López", C_PORTE, "confirmed"),
        (2744, "Pierre Candaudap Laneglat", "Gen 5 · ca. 1840 Oloron – 1910", "c. Inés Batiza (Veracruz)", C_PORTE, "probable"),
    ]
    for cx, t, l1, l2, acc, cf in gen5_cards:
        draw_card(draw, cx, 815, 355, 68, t, l1, l2, accent=acc, conf=cf, fonts=fonts)
        ortho_connect(draw, (cx + 177, 758), (cx + 177, 815), acc)

    # Gen 6 resumen (y=915)
    gen6_cards = [
        (70, 737, "José Domingo Cámara Sosa × Juana Mª T. Arjona Granado-Baeza",
         "Gen 6 · Tihosuco / Mérida · Padres de Néstor Cámara Arjona y 6 hermanos (1810–1827)", C_PUENTES, "confirmed"),
        (834, 737, "Juan M. Gómez Flota (1793–) × Mª P. Herrera | F. Rivas × Mª J. Meneses",
         "Gen 6 · Mérida, Yucatán · + Miguel W. Encalada × Mª Vallado (Gen 6)", C_PUENTES, "confirmed"),
        (1598, 737, "Clúster Bolio–Ramón (Hocabá) → Santiago Bolio Justiniani (†1660)",
         "Gen 6–10 · Sestri Ponente (Génova) → Yucatán · Enlace Bolio aún hipotético", C_PUENTES, "hypothesis"),
        (2362, 737, "Joseph Porte dit Petit (1805–1869) × Claire Casaurang | Dr. J. Troubel",
         "Gen 6 · Cardesse / Ste-Marie d'Oloron (Béarn, Francia) & Minatitlán (Veracruz) → <1718", C_PORTE, "confirmed"),
    ]
    for cx, cw, t, l1, acc, cf in gen6_cards:
        draw_card(draw, cx, 915, cw, 68, t, l1, "", accent=acc, conf=cf, dashed=(cf == "hypothesis"), fonts=fonts)

    # =========================================================================
    # PANEL INFERIOR: 4 PILARES PROFUNDOS (Siglo XIX -> Siglo VI)
    # =========================================================================
    draw.rounded_rectangle([40, 1042, W - 40, 2068], radius=12, fill=PANEL_BG, outline=BORDER, width=2)
    draw.text((62, 1058), "CUATRO PILARES HISTÓRICOS PROFUNDOS (DEL SIGLO XIX AL SIGLO VI)", fill=C_NUCLEO, font=fonts["h2"])

    col_w = 755
    col_xs = [62, 835, 1608, 2381]
    pillars = [
        ("PILAR 1 · CÁMARA → COLONIAL → MEDIEVAL (s. XVI → s. VI)", C_MEDIEVAL, [
            ("José Domingo Cámara Sosa (Gen 6, ca. 1785)", "Puente s. XVIII–XIX pendiente de acta parroquial", C_PUENTES, "confirmed", False),
            ("Línea punteada: entronque Cámara Solís / Osorio", "Brecha documental s. XVIII (Cámara Domínguez / Solís)", C_MEDIEVAL, "hypothesis", True),
            ("Juan de la Cámara (1525–1602) × Francisca Sandoval", "Gen 13 · Conquistador de Yucatán · Alcalde de Mérida", C_CAMARA, "confirmed", False),
            ("Francisco de Montejo (1479–1553) & Íñigo de Arellano", "Gen 15–16 · Adelantado de Yucatán · Casa de Arellano", C_MEDIEVAL, "probable", False),
            ("Íñigo López de Mendoza, Marqués de Santillana (1398)", "Gen 18 · Poeta y magnate castellano · Casa de Mendoza", C_MEDIEVAL, "probable", False),
            ("Alfonso XI (1311) → Fernando III el Santo (1199–1252)", "Gen 20–24 · Reyes de Castilla y León", C_MEDIEVAL, "probable", False),
            ("Rodrigo Díaz de Vivar, El Cid (1048–1099)", "Gen 30 · Burgos / Valencia (vía Navarra y Castilla)", C_MEDIEVAL, "probable", False),
            ("Guillermo el Conquistador (1028) & Alfredo el Grande (849)", "Gen 30–37 · Normandía, Inglaterra y Wessex", C_MEDIEVAL, "probable", False),
            ("Carlomagno (747–814) → Carlos Martel (688–741)", "Gen 40–42 · Emperador carolingio · Dinastía Pipínida", C_MEDIEVAL, "probable", False),
            ("San Arnulfo de Metz (ca. 582–640) — Gen 45", "Gen 45 · Obispo de Metz · Límite histórico más antiguo", C_MEDIEVAL, "probable", False),
        ]),
        ("PILAR 2 · MENÉNDEZ–NAVARRETE (YUCATÁN → CUBA → ASTURIAS)", C_MENENDEZ, [
            ("Berta Noemí Menéndez Navarrete (Gen 2, ca. 1935)", "Abuela paterna · Mérida, Yucatán", C_MENENDEZ, "confirmed", False),
            ("Abel Menéndez Romero (1905–1986) × María Navarrete Ruz", "Gen 3 · Periodista y director · Mérida, Yucatán", C_MENENDEZ, "confirmed", False),
            ("Carlos R. Menéndez González (1872–1961) × Flora Romero", "Gen 4 · n. Tixkokob, Yucatán · Fundador Diario de Yucatán", C_MENENDEZ, "confirmed", False),
            ("Antonio M. G. Menéndez de la Peña (1845–1912)", "Gen 5 · Remedios, Cuba · Abuelo F. A. Menéndez (Gijón, Gen 7)", C_MENENDEZ, "confirmed", False),
            ("Felipe Neri Navarrete López (1882–1950) × Ana G. Ruz", "Gen 4 · Discrepancia López/Tejero resuelta (FamilySearch)", C_MENENDEZ, "probable", False),
            ("Red familiar Navarrete–Ruz–Peniche–Millet", "Gen 2–5 · 45 individuos verificados en Yucatán/Cuba", C_MENENDEZ, "probable", False),
        ]),
        ("PILAR 3 · PORTE-PETIT–BÉARN (VERACRUZ → FRANCIA <1718)", C_PORTE, [
            ("Claudia Marcela Porte Petit González (Gen 1)", "Hija de Adalberto Porte Petit González × Marcela González A.", C_PORTE, "confirmed", False),
            ("Brecha civil Gen 2 → Gen 3 (Adalberto Porte Petit G.)", "Pendiente acta civil que enlace con la gen. 1900–1915", C_PORTE, "hypothesis", True),
            ("Pedro Celestino Porte-Petit Candaudap (1910–2002)", "Gen 3 · Jurista · Córdoba, Veracruz / CDMX", C_PORTE, "probable", False),
            ("Georges A. Porte-Petit Troubel (1871–1949) × J. Candaudap", "Gen 4 · Córdoba, Veracruz (m. 24 ago 1900)", C_PORTE, "confirmed", False),
            ("Jean Porte-Petit Casaurang (1840–1888) × Filomena Troubel", "Gen 5 · Cardesse (Béarn) → Minatitlán/Veracruz", C_PORTE, "confirmed", False),
            ("Joseph Porte dit Petit (1805–1869) × Claire Casaurang", "Gen 6 · Cardesse & Ste-Marie d'Oloron (AD64)", C_PORTE, "confirmed", False),
            ("Jean Laborde dit Porte (1767) × Hélainne Guirault", "Gen 7–9 · Sistema católico bearnés 'nom de maison' (<1718)", C_PORTE, "confirmed", False),
        ]),
        ("PILAR 4 · GONZÁLEZ AZUELA (COAHUILA → JALISCO) & SEFARDÍ", C_SEFARDI, [
            ("Marcela González Azuela (Gen 2, 1949–fallecida)", "FamilySearch KK1G-SV8 · Hna. de Óscar González Azuela", C_SEFARDI, "confirmed", False),
            ("Dr. Antonio González Cárdenas × Mª Luz Azuela Rivera", "Gen 3 · Coahuila (1908–1977) × Lagos (1911–1998)", C_SEFARDI, "confirmed", False),
            ("José Ramón González Cárdenas × Josefa Cárdenas Rdz.", "Gen 4 · Coahuila (1873–1958 × 1880–1972) · S. XIX", C_SEFARDI, "confirmed", False),
            ("Dr. Mariano Azuela González × Carmen Rivera Torre", "Gen 4 · Autor de 'Los de abajo' (1873–1952 · Lagos)", C_SEFARDI, "confirmed", False),
            ("Evaristo Azuela × Paulina González Romo de Vivar", "Gen 5–7 · Lagos · Tello de Orozco · Martín del Campo", C_SEFARDI, "confirmed", False),
            ("Agustín Tello de Orozco (1661) & Diego Romo de Vivar (1589)", "Gen 8–12 · Nueva Galicia colonial · Toledo → Los Altos", C_SEFARDI, "probable", False),
            ("Ruta Sefardí: Coahuila/Saltillo · Nueva Galicia · Veracruz", "Cotejo documental AGN Inquisición / Sagrada Mitra / CDIJUM", C_SEFARDI, "hypothesis", True),
        ]),
    ]

    for idx, (ptitle, pcol, items) in enumerate(pillars):
        px = col_xs[idx]
        draw.rounded_rectangle([px, 1105, px + col_w, 2046], radius=10, fill="#FFFFFF", outline=pcol, width=2)
        draw.rounded_rectangle([px, 1105, px + col_w, 1148], radius=10, fill=pcol)
        draw.rectangle([px, 1135, px + col_w, 1148], fill=pcol)
        draw.text((px + 16, 1116), ptitle, fill="#FFFFFF", font=fonts["card_title"])

        iy = 1164
        step_h = 84 if len(items) <= 7 else 74
        for j, (it_title, it_sub, it_col, it_cf, is_gap) in enumerate(items):
            ch = 64 if len(items) <= 7 else 58
            draw_card(draw, px + 16, iy, col_w - 32, ch, it_title, it_sub, "",
                      accent=it_col, conf=it_cf, dashed=is_gap, fonts=fonts)
            if j < len(items) - 1:
                cx_mid = px + col_w // 2
                next_y = iy + step_h
                if is_gap or items[j + 1][4]:
                    draw_dashed_line(draw, (cx_mid, iy + ch), (cx_mid, next_y), C_SEFARDI, width=2, dash=5, gap=4)
                else:
                    draw.line([(cx_mid, iy + ch), (cx_mid, next_y)], fill=pcol, width=2)
            iy += step_h

    # =========================================================================
    # LEYENDA INFERIOR (y=2088..2175)
    # =========================================================================
    draw.rounded_rectangle([40, 2088, W - 40, 2166], radius=10, fill="#FFFFFF", outline=BORDER, width=2)
    draw.text((64, 2102), "LEYENDA:", fill=INK, font=fonts["badge"])
    draw_conf_badge(draw, 175, 2112, "confirmed", C_MENENDEZ)
    draw.text((190, 2102), "Confirmado (acta/esquela)", fill=INK, font=fonts["card_sub"])
    draw_conf_badge(draw, 415, 2112, "probable", C_CAMARA)
    draw.text((430, 2102), "Probable (convergencia secundaria)", fill=INK, font=fonts["card_sub"])
    draw_conf_badge(draw, 705, 2112, "hypothesis", C_SEFARDI)
    draw.text((720, 2102), "Hipótesis / brecha abierta", fill=INK, font=fonts["card_sub"])

    draw.line([(950, 2112), (1010, 2112)], fill=C_CAMARA, width=3)
    draw.text((1022, 2102), "Vínculo continuo", fill=INK, font=fonts["card_sub"])
    draw_dashed_line(draw, (1180, 2112), (1240, 2112), C_SEFARDI, width=3)
    draw.text((1252, 2102), "Puente pendiente / privacidad civil post-1930", fill=INK, font=fonts["card_sub"])

    draw.text(
        (64, 2134),
        "Fuentes principales: Diario de Yucatán · FamilySearch · Seminario de Genealogía Mexicana (Sanchiz, IIH-UNAM) · Geneanet (elginarcila) · AD64 / Emigration64 · RAH / Salazar y Castro.",
        fill=MUTED,
        font=fonts["small"],
    )

    OUT_PNG.parent.mkdir(parents=True, exist_ok=True)
    img.save(OUT_PNG, format="PNG")
    print(f"PNG generado exitosamente: {OUT_PNG} ({W}x{H} px)")


if __name__ == "__main__":
    main()
