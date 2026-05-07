import svgwrite

# ------------------------------------------------------------
# Thesis framework figure
# Creates an SVG where the shared nodes ("Drought indicators"
# and "Residential property prices") are partially covered by
# the two panel boxes.
# ------------------------------------------------------------

W, H = 1400, 700
dwg = svgwrite.Drawing("../outputs/thesis_framework.svg", size=(W, H))

# ---------- Colors ----------
BG = "#ffffff"
MAIN_FILL = "#ffffff"
PANEL_FILL = "#ffffff"
SIDE_FILL = "#f4f6f8"
STROKE = "#333333"
SIDE_STROKE = "#888888"
DASH = "#666666"

dwg.add(dwg.rect(insert=(0, 0), size=(W, H), fill=BG))

# ---------- Helpers ----------
def add_box(x, y, w, h, text, fill=MAIN_FILL, stroke=STROKE,
            stroke_width=2.2, rx=18, font_size=24, weight="600",
            text_color="#111111", line_height=30, z_group=None):
    g = z_group if z_group is not None else dwg
    g.add(dwg.rect(
        insert=(x, y), size=(w, h),
        rx=rx, ry=rx,
        fill=fill, stroke=stroke, stroke_width=stroke_width
    ))

    lines = text.split("\n")
    total_h = (len(lines) - 1) * line_height
    start_y = y + h / 2 - total_h / 2 + 8

    for i, line in enumerate(lines):
        g.add(dwg.text(
            line,
            insert=(x + w / 2, start_y + i * line_height),
            text_anchor="middle",
            font_size=font_size,
            font_family="Arial",
            font_weight=weight,
            fill=text_color
        ))


def add_panel(x, y, w, h, title, z_group=None):
    g = z_group if z_group is not None else dwg
    # main panel rectangle
    g.add(dwg.rect(
        insert=(x, y), size=(w, h),
        rx=24, ry=24,
        fill=PANEL_FILL, stroke=STROKE, stroke_width=2.4
    ))
    # panel title
    lines = title.split("\n")
    for i, line in enumerate(lines):
        g.add(dwg.text(
            line,
            insert=(x + w / 2, y + 34 + i * 28),
            text_anchor="middle",
            font_size=24,
            font_family="Arial",
            font_weight="700",
            fill="#111111"
        ))


def add_arrow(x1, y1, x2, y2, dashed=False, label=None, label_dx=0, label_dy=0):
    line = dwg.line(
        start=(x1, y1), end=(x2, y2),
        stroke=DASH if dashed else STROKE,
        stroke_width=2.6,
        stroke_dasharray="8,7" if dashed else "none"
    )
    dwg.add(line)

    # Arrow head
    import math
    angle = math.atan2(y2 - y1, x2 - x1)
    ah = 14
    aw = 7
    p1 = (x2, y2)
    p2 = (
        x2 - ah * math.cos(angle) + aw * math.sin(angle),
        y2 - ah * math.sin(angle) - aw * math.cos(angle)
    )
    p3 = (
        x2 - ah * math.cos(angle) - aw * math.sin(angle),
        y2 - ah * math.sin(angle) + aw * math.cos(angle)
    )
    dwg.add(dwg.polygon(points=[p1, p2, p3], fill=DASH if dashed else STROKE))

    if label:
        lines = label.split("\n")
        box_w = 210
        box_h = 28 * len(lines) + 16
        mx, my = (x1 + x2) / 2 + label_dx, (y1 + y2) / 2 + label_dy
        add_box(
            mx - box_w / 2, my - box_h / 2, box_w, box_h, label,
            fill="#ffffff", stroke="#bbbbbb", stroke_width=1.3,
            rx=12, font_size=16, weight="500", line_height=24
        )


# ---------- Geometry ----------
shared_top = {
    "x": 500, "y": 58, "w": 400, "h": 86
}
shared_bottom = {
    "x": 470, "y": 556, "w": 460, "h": 86
}

left_panel = {
    "x": 110, "y": 108, "w": 520, "h": 430
}
right_panel = {
    "x": 770, "y": 108, "w": 520, "h": 430
}

# Internal boxes
obs_sub = {
    "x": 205, "y": 255, "w": 300, "h": 96
}
soil = {
    "x": 875, "y": 210, "w": 320, "h": 90
}
pred_risk = {
    "x": 875, "y": 345, "w": 320, "h": 105
}

# ---------- Layer 1: shared nodes (behind panels) ----------
add_box(
    shared_top["x"], shared_top["y"], shared_top["w"], shared_top["h"],
    "Drought indicators",
    fill=MAIN_FILL, stroke=STROKE, stroke_width=2.4, rx=22, font_size=28
)

add_box(
    shared_bottom["x"], shared_bottom["y"], shared_bottom["w"], shared_bottom["h"],
    "Residential property prices",
    fill=MAIN_FILL, stroke=STROKE, stroke_width=2.4, rx=22, font_size=28
)

# ---------- Layer 2: panel boxes (on top, partially covering shared nodes) ----------
add_panel(
    left_panel["x"], left_panel["y"], left_panel["w"], left_panel["h"],
    "Short panel\n(2016–2023)"
)

add_panel(
    right_panel["x"], right_panel["y"], right_panel["w"], right_panel["h"],
    "Long panel\n(2010–2024)"
)

# ---------- Layer 3: contents inside panels ----------
add_box(
    obs_sub["x"], obs_sub["y"], obs_sub["w"], obs_sub["h"],
    "Observed\nsubsidence",
    fill=MAIN_FILL, stroke=STROKE, stroke_width=2.2, rx=18, font_size=24
)

add_box(
    soil["x"], soil["y"], soil["w"], soil["h"],
    "Soil characteristics",
    fill=SIDE_FILL, stroke=SIDE_STROKE, stroke_width=2.0, rx=18, font_size=22
)

add_box(
    pred_risk["x"], pred_risk["y"], pred_risk["w"], pred_risk["h"],
    "Predicted\nsubsidence risk",
    fill=MAIN_FILL, stroke=STROKE, stroke_width=2.2, rx=18, font_size=24
)

# ---------- Arrows ----------
# Drought -> observed subsidence
add_arrow(
    610, 144,
    obs_sub["x"] + obs_sub["w"] / 2, obs_sub["y"]
)

# Drought -> predicted subsidence risk
add_arrow(
    790, 144,
    pred_risk["x"] + pred_risk["w"] / 2, pred_risk["y"]
)

# Soil -> predicted risk
add_arrow(
    soil["x"] + soil["w"] / 2, soil["y"] + soil["h"],
    pred_risk["x"] + pred_risk["w"] / 2, pred_risk["y"]
)

# Observed subsidence -> prices
add_arrow(
    obs_sub["x"] + obs_sub["w"] / 2, obs_sub["y"] + obs_sub["h"],
    610, shared_bottom["y"]
)

# Predicted risk -> prices
add_arrow(
    pred_risk["x"] + pred_risk["w"] / 2, pred_risk["y"] + pred_risk["h"],
    790, shared_bottom["y"]
)

# Observed subsidence -> predicted risk (dashed bridge)
add_arrow(
    obs_sub["x"] + obs_sub["w"], obs_sub["y"] + obs_sub["h"] / 2,
    pred_risk["x"], pred_risk["y"] + pred_risk["h"] / 2,
    dashed=True,
    label="Used to validate\nrisk proxy",
    label_dx=10,
    label_dy=-58
)

# ---------- Save ----------
dwg.save()
print("Saved: thesis_framework.svg")