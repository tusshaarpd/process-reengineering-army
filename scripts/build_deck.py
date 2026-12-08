"""Build a clean, top-tier-consulting-style 16:9 PowerPoint deck from a JSON slide spec.

Usage:
    python build_deck.py deck.json -o deck.pptx [--strict]

Every slide has an action title (the "so what" as a full sentence), an optional tracker
(section label), a source line and a page number. Supported slide types:
    title, section, exec_summary, bullets, columns, kpi, chart, waterfall, table,
    matrix_2x2, issue_tree, roadmap
See examples/sample-deck.json for every type. Text supports **bold** spans.
The script also lints the deck (title length, missing sources, too many bullets)
and exits 1 on lint problems when --strict is given.
"""
import argparse, json, re, sys
from pathlib import Path

from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION, XL_LABEL_POSITION, XL_TICK_LABEL_POSITION
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches, Pt

# ---------- design system ----------
FONT = "Arial"
NAVY = RGBColor(0x0B, 0x25, 0x45)
ACCENT = RGBColor(0x00, 0x8C, 0x8C)
ACCENT_LIGHT = RGBColor(0xD9, 0xF0, 0xEF)
GREEN = RGBColor(0x2E, 0x8B, 0x57)
RED = RGBColor(0xC0, 0x39, 0x2B)
AMBER = RGBColor(0xE6, 0x9B, 0x00)
DARK = RGBColor(0x1F, 0x29, 0x33)
GREY = RGBColor(0x6B, 0x75, 0x80)
MID = RGBColor(0xB0, 0xB7, 0xC3)
LIGHT = RGBColor(0xF2, 0xF4, 0xF7)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
SERIES = [NAVY, ACCENT, RGBColor(0x8D, 0xA9, 0xC4), MID, RGBColor(0x5C, 0x6B, 0x7A)]
STATUS = {"confirmed": GREEN, "rejected": RED, "open": AMBER, "partly": AMBER}

W, H = Inches(13.333), Inches(7.5)
LM = Inches(0.55)                 # left margin
CW = W - 2 * LM                   # content width
TOP = Inches(1.55)                # content top (below title)
BOTTOM = Inches(6.85)             # content bottom (above source)

warnings = []


def emu(*vals):
    """PowerPoint rejects fractional EMU values, so round every length."""
    return [int(round(v)) for v in vals]


def rgb(hexstr):
    hexstr = hexstr.lstrip("#")
    return RGBColor(int(hexstr[0:2], 16), int(hexstr[2:4], 16), int(hexstr[4:6], 16))


def add_runs(p, txt, size, color, bold=False, italic=False):
    """Write txt into paragraph p, turning **x** into bold runs."""
    for i, part in enumerate(re.split(r"\*\*", str(txt))):
        if not part:
            continue
        r = p.add_run()
        r.text = part
        f = r.font
        f.name, f.size, f.color.rgb = FONT, Pt(size), color
        f.bold = bold or (i % 2 == 1)
        f.italic = italic


def text(slide, x, y, w, h, lines, size=14, color=DARK, bold=False, italic=False,
         align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, space_after=4):
    tb = slide.shapes.add_textbox(*emu(x, y, w, h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = Inches(0.05)
    tf.margin_top = tf.margin_bottom = Inches(0.03)
    if not isinstance(lines, list):
        lines = [lines]
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.space_after = Pt(space_after)
        add_runs(p, line, size, color, bold, italic)
    return tb


def bullets(slide, x, y, w, h, items, size=16):
    """items: strings, or {"text":..., "sub":[...]} for a second level."""
    tb = slide.shapes.add_textbox(*emu(x, y, w, h))
    tf = tb.text_frame
    tf.word_wrap = True
    first = True
    for it in items:
        main, subs = (it, []) if isinstance(it, str) else (it.get("text", ""), it.get("sub", []))
        for level, line in [(0, main)] + [(1, s) for s in subs]:
            p = tf.paragraphs[0] if first else tf.add_paragraph()
            first = False
            p.space_after = Pt(8 if level == 0 else 4)
            mark, indent = ("■  ", "") if level == 0 else ("–  ", "      ")
            r = p.add_run()
            r.text = indent + mark
            r.font.name, r.font.size = FONT, Pt(size - 6 if level == 0 else size - 2)
            r.font.color.rgb = ACCENT if level == 0 else GREY
            add_runs(p, line, size if level == 0 else size - 2, DARK if level == 0 else GREY)
            if len(str(line).split()) > 25:
                warnings.append(f"bullet over 25 words: '{str(line)[:50]}...'")
    if len(items) > 6:
        warnings.append(f"{len(items)} bullets on one slide (max 6)")
    return tb


def rect(slide, x, y, w, h, fill=None, line=None, shape=MSO_SHAPE.RECTANGLE):
    s = slide.shapes.add_shape(shape, *emu(x, y, w, h))
    if fill is None:
        s.fill.background()
    else:
        s.fill.solid()
        s.fill.fore_color.rgb = fill
    if line is None:
        s.line.fill.background()
    else:
        s.line.color.rgb = line
        s.line.width = Pt(1)
    s.shadow.inherit = False
    return s


def box_text(shape, lines, size=12, color=DARK, bold=False, align=PP_ALIGN.CENTER):
    tf = shape.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_left = tf.margin_right = Inches(0.08)
    if not isinstance(lines, list):
        lines = [lines]
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        add_runs(p, line, size, color, bold)


def line(slide, x1, y1, x2, y2, color=MID, width=1.0, kind=MSO_CONNECTOR.STRAIGHT):
    c = slide.shapes.add_connector(kind, *emu(x1, y1, x2, y2))
    c.line.color.rgb = color
    c.line.width = Pt(width)
    return c


# ---------- frame shared by content slides ----------
def frame(prs, spec, meta, page):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    title = spec.get("title", "")
    if not title:
        warnings.append(f"slide {page}: missing action title")
    elif len(title) > 120 or len(title.split()) > 22:
        warnings.append(f"slide {page}: action title too long ({len(title.split())} words, keep to 2 lines)")
    if spec.get("tracker"):
        text(s, LM, Inches(0.2), CW, Inches(0.3), spec["tracker"].upper(), size=10, color=ACCENT, bold=True)
    text(s, LM, Inches(0.45), CW, Inches(0.95), title, size=24, color=NAVY, bold=True, anchor=MSO_ANCHOR.BOTTOM)
    line(s, LM, Inches(1.42), LM + CW, Inches(1.42), color=NAVY, width=1.25)
    src = spec.get("source")
    if src:
        text(s, LM, Inches(6.95), Inches(10.5), Inches(0.4), "Source: " + src, size=9, color=GREY)
    elif spec["type"] in ("chart", "waterfall", "table", "kpi"):
        warnings.append(f"slide {page}: data slide without a source")
    foot = meta.get("footer", "")
    text(s, Inches(7.8), Inches(6.95), W - LM - Inches(7.8), Inches(0.4), f"{foot}   |   {page}" if foot else str(page),
         size=9, color=GREY, align=PP_ALIGN.RIGHT)
    if spec.get("sticker"):
        st = rect(s, W - LM - Inches(1.9), Inches(0.12), Inches(1.9), Inches(0.32), fill=None, line=GREY)
        box_text(st, spec["sticker"].upper(), size=9, color=GREY, bold=True)
    return s


def est_height(items, width, size):
    """Rough height of a bullet list: characters per line from width and font size."""
    per_line = max(int(width / Pt(size) * 1.9), 10)
    lines = 0
    for it in items:
        main, subs = (it, []) if isinstance(it, str) else (it.get("text", ""), it.get("sub", []))
        for s_ in [main] + list(subs):
            lines += -(-len(re.sub(r"\*\*", "", str(s_))) // per_line)
    return int(Pt(size) * 1.45 * lines + Pt(10) * len(items))


def takeaway_panel(s, x, y, w, h, heading, items):
    h = min(h, Inches(0.85) + est_height(items, w - Inches(0.35), 13))
    rect(s, x, y, w, h, fill=LIGHT)
    rect(s, x, y, Inches(0.08), h, fill=ACCENT)
    text(s, x + Inches(0.2), y + Inches(0.15), w - Inches(0.3), Inches(0.4), heading, size=13, color=NAVY, bold=True)
    bullets(s, x + Inches(0.2), y + Inches(0.6), w - Inches(0.35), h - Inches(0.7), items, size=13)


def unit_label(s, spec, x, y, w):
    if spec.get("unit"):
        text(s, x, y, w, Inches(0.3), spec["unit"], size=11, color=GREY, italic=True)


# ---------- slide types ----------
def s_title(prs, spec, meta, page):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    rect(s, 0, 0, W, H, fill=NAVY)
    rect(s, LM, Inches(2.55), Inches(1.2), Inches(0.08), fill=ACCENT)
    text(s, LM, Inches(2.8), Inches(11.5), Inches(1.6), spec.get("title", ""), size=36, color=WHITE, bold=True)
    text(s, LM, Inches(4.35), Inches(11.5), Inches(0.9), spec.get("subtitle", ""), size=18, color=MID)
    text(s, LM, Inches(6.4), Inches(11.5), Inches(0.6),
         [x for x in (spec.get("date"), meta.get("confidentiality")) if x], size=11, color=MID)


def s_section(prs, spec, meta, page):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    rect(s, 0, 0, Inches(0.35), H, fill=ACCENT)
    if spec.get("number"):
        text(s, LM + Inches(0.3), Inches(2.4), Inches(3), Inches(1.0), str(spec["number"]), size=54, color=ACCENT, bold=True)
    text(s, LM + Inches(0.3), Inches(3.4), Inches(11), Inches(1.2), spec.get("title", ""), size=32, color=NAVY, bold=True)
    if spec.get("subtitle"):
        text(s, LM + Inches(0.3), Inches(4.5), Inches(11), Inches(0.8), spec["subtitle"], size=16, color=GREY)


def s_exec_summary(prs, spec, meta, page):
    s = frame(prs, spec, meta, page)
    y = TOP + Inches(0.05)
    if spec.get("governing_thought"):
        b = rect(s, LM, y, CW, Inches(0.75), fill=ACCENT_LIGHT)
        rect(s, LM, y, Inches(0.08), Inches(0.75), fill=ACCENT)
        box_text(b, spec["governing_thought"], size=15, color=NAVY, bold=True, align=PP_ALIGN.LEFT)
        b.text_frame.margin_left = Inches(0.25)
        y += Inches(0.95)
    points = spec.get("points", [])
    if len(points) > 5:
        warnings.append(f"slide {page}: exec summary has {len(points)} points (max 5)")
    row_h = (BOTTOM - y) / max(len(points), 1)
    for i, pt in enumerate(points):
        yy = y + row_h * i
        c = rect(s, LM, yy + Inches(0.05), Inches(0.42), Inches(0.42), fill=NAVY, shape=MSO_SHAPE.OVAL)
        box_text(c, str(i + 1), size=13, color=WHITE, bold=True)
        text(s, LM + Inches(0.6), yy, Inches(4.2), row_h, pt.get("headline", ""), size=14, color=NAVY, bold=True)
        text(s, LM + Inches(5.0), yy, CW - Inches(5.0), row_h, pt.get("support", []), size=12, color=DARK, space_after=3)
        if i < len(points) - 1:
            line(s, LM + Inches(0.6), yy + row_h - Inches(0.08), LM + CW, yy + row_h - Inches(0.08), color=LIGHT)


def s_bullets(prs, spec, meta, page):
    s = frame(prs, spec, meta, page)
    if spec.get("takeaways"):
        bullets(s, LM, TOP + Inches(0.1), Inches(7.9), BOTTOM - TOP, spec.get("bullets", []))
        takeaway_panel(s, LM + Inches(8.3), TOP + Inches(0.1), CW - Inches(8.3), BOTTOM - TOP - Inches(0.1),
                       spec.get("takeaway_heading", "So what"), spec["takeaways"])
    else:
        bullets(s, LM, TOP + Inches(0.1), CW, BOTTOM - TOP, spec.get("bullets", []))


def s_columns(prs, spec, meta, page):
    s = frame(prs, spec, meta, page)
    cols = spec.get("columns", [])
    gap = Inches(0.3)
    cw = (CW - gap * (len(cols) - 1)) / max(len(cols), 1)
    body_h = min(BOTTOM - TOP - Inches(0.7),
                 Inches(0.45) + max([est_height(c.get("bullets", []), cw - Inches(0.24), 13) for c in cols] or [0]))
    for i, col in enumerate(cols):
        x = LM + (cw + gap) * i
        hb = rect(s, x, TOP + Inches(0.1), cw, Inches(0.6), fill=NAVY if not col.get("highlight") else ACCENT)
        box_text(hb, col.get("heading", ""), size=14, color=WHITE, bold=True)
        rect(s, x, TOP + Inches(0.7), cw, body_h, fill=LIGHT if not col.get("highlight") else ACCENT_LIGHT)
        if col.get("bottom_line"):
            text(s, x, TOP + Inches(0.8) + body_h, cw, Inches(0.6), col["bottom_line"], size=13, color=NAVY, bold=True)
        bullets(s, x + Inches(0.12), TOP + Inches(0.85), cw - Inches(0.24), BOTTOM - TOP - Inches(0.9),
                col.get("bullets", []), size=13)


def s_kpi(prs, spec, meta, page):
    s = frame(prs, spec, meta, page)
    items = spec.get("items", [])
    gap = Inches(0.3)
    kw = (CW - gap * (len(items) - 1)) / max(len(items), 1)
    for i, k in enumerate(items):
        x = LM + (kw + gap) * i
        rect(s, x, TOP + Inches(0.2), kw, Inches(2.2), fill=LIGHT)
        rect(s, x, TOP + Inches(0.2), kw, Inches(0.07), fill=ACCENT)
        text(s, x, TOP + Inches(0.45), kw, Inches(0.9), k.get("value", ""), size=36, color=NAVY, bold=True, align=PP_ALIGN.CENTER)
        text(s, x + Inches(0.1), TOP + Inches(1.35), kw - Inches(0.2), Inches(0.6), k.get("label", ""), size=13, color=DARK, align=PP_ALIGN.CENTER)
        if k.get("delta"):
            col = GREEN if str(k["delta"]).startswith("+") else RED if str(k["delta"]).startswith("-") else GREY
            if k.get("good") is not None:
                col = GREEN if k["good"] else RED
            text(s, x, TOP + Inches(1.85), kw, Inches(0.4), k["delta"], size=12, color=col, bold=True, align=PP_ALIGN.CENTER)
    if spec.get("bullets"):
        bullets(s, LM, TOP + Inches(2.7), CW, BOTTOM - TOP - Inches(2.7), spec["bullets"], size=15)


CHART_TYPES = {
    "column": XL_CHART_TYPE.COLUMN_CLUSTERED, "bar": XL_CHART_TYPE.BAR_CLUSTERED,
    "stacked": XL_CHART_TYPE.COLUMN_STACKED, "stacked100": XL_CHART_TYPE.COLUMN_STACKED_100,
    "stacked_bar": XL_CHART_TYPE.BAR_STACKED, "line": XL_CHART_TYPE.LINE_MARKERS,
}


def style_chart(ch, multi, fmt):
    ch.font.name, ch.font.size = FONT, Pt(11)
    ch.has_title = False
    ch.has_legend = multi
    if multi:
        ch.legend.position = XL_LEGEND_POSITION.TOP
        ch.legend.include_in_layout = False
        ch.legend.font.size = Pt(11)
    va = ch.value_axis
    va.has_major_gridlines = False
    va.visible = False
    ca = ch.category_axis
    ca.tick_labels.font.size = Pt(11)
    ca.tick_labels.font.color.rgb = DARK
    ca.format.line.color.rgb = MID
    ca.has_major_gridlines = False
    plot = ch.plots[0]
    plot.has_data_labels = True
    dl = plot.data_labels
    dl.number_format, dl.number_format_is_linked = fmt, False
    dl.font.size = Pt(10)
    dl.font.color.rgb = DARK
    return plot


def s_chart(prs, spec, meta, page):
    s = frame(prs, spec, meta, page)
    kind = spec.get("chart", "column")
    cd = CategoryChartData()
    cd.categories = spec["categories"]
    for ser in spec["series"]:
        cd.add_series(ser["name"], ser["values"])
    has_panel = bool(spec.get("takeaways"))
    cw = Inches(8.1) if has_panel else CW
    unit_label(s, spec, LM, TOP, cw)
    gf = s.shapes.add_chart(CHART_TYPES[kind], *emu(LM, TOP + Inches(0.3), cw, BOTTOM - TOP - Inches(0.35)), cd)
    ch = gf.chart
    plot = style_chart(ch, len(spec["series"]) > 1, spec.get("number_format", "#,##0"))
    if kind in ("bar", "stacked_bar"):
        ch.category_axis.reverse_order = True  # first category on top, as people read
    if kind in ("column", "bar", "stacked", "stacked_bar", "stacked100"):
        plot.gap_width = 60
        if kind.startswith("stacked"):
            plot.overlap = 100
            plot.data_labels.position = XL_LABEL_POSITION.CENTER
        else:
            plot.data_labels.position = XL_LABEL_POSITION.OUTSIDE_END
    for i, ser in enumerate(plot.series):
        color = rgb(spec["series"][i]["color"]) if spec["series"][i].get("color") else SERIES[i % len(SERIES)]
        if kind == "line":
            ser.format.line.color.rgb = color
            ser.format.line.width = Pt(2.5)
            ser.smooth = False
        if spec["series"][i].get("labels") is False:  # e.g. a flat target or buffer line
            ser.data_labels.show_value = False
        else:
            ser.format.fill.solid()
            ser.format.fill.fore_color.rgb = color
    hl = spec.get("highlight")  # index or list of category indexes to colour accent (single series)
    if hl is not None and kind != "line":
        hl = hl if isinstance(hl, list) else [hl]
        ser = plot.series[0]
        for j in range(len(spec["categories"])):
            pt = ser.points[j]
            pt.format.fill.solid()
            pt.format.fill.fore_color.rgb = ACCENT if j in hl else MID
    if has_panel:
        takeaway_panel(s, LM + Inches(8.4), TOP + Inches(0.1), CW - Inches(8.4), BOTTOM - TOP - Inches(0.1),
                       spec.get("takeaway_heading", "So what"), spec["takeaways"])


def s_waterfall(prs, spec, meta, page):
    """items: [{"label":..., "value": n, "total": true?}]. Totals are absolute levels, other items
    are deltas. Works across zero (e.g. an EBITDA bridge from a loss to a profit)."""
    s = frame(prs, spec, meta, page)
    dec = int(spec.get("decimals", 0))
    fmt = lambda v: f"{abs(v):,.{dec}f}"
    cats, segs = [], []
    running = 0.0
    for it in spec["items"]:
        v = float(it["value"])
        cats.append(it["label"])
        if it.get("total"):
            lo, hi, color, lab = min(0, v), max(0, v), "tot", ("-" if v < 0 else "") + fmt(v)
            running = v
        else:
            lo, hi = sorted((running, running + v))
            color, lab = ("up", "+" + fmt(v)) if v >= 0 else ("down", "-" + fmt(v))
            running += v
        segs.append((lo, hi, color, lab))
    names = ["base_pos", "base_neg"] + [f"{d}_{c}" for c in ("up", "down", "tot") for d in ("pos", "neg")]
    cols = {n: [None] * len(segs) for n in names}
    label_at = []
    for i, (lo, hi, c, lab) in enumerate(segs):
        if lo >= 0:
            cols["base_pos"][i] = lo if lo else None
            cols[f"pos_{c}"][i] = hi - lo
            label_at.append(f"pos_{c}")
        elif hi <= 0:
            cols["base_neg"][i] = hi if hi else None
            cols[f"neg_{c}"][i] = lo - hi
            label_at.append(f"neg_{c}")
        else:
            cols[f"pos_{c}"][i] = hi
            cols[f"neg_{c}"][i] = lo
            label_at.append(f"pos_{c}" if hi >= -lo else f"neg_{c}")
    cd = CategoryChartData()
    cd.categories = cats
    for n in names:
        cd.add_series(n, cols[n])
    has_panel = bool(spec.get("takeaways"))
    cw = Inches(8.1) if has_panel else CW
    unit_label(s, spec, LM, TOP, cw)
    ch = s.shapes.add_chart(XL_CHART_TYPE.COLUMN_STACKED, *emu(LM, TOP + Inches(0.3), cw,
                            BOTTOM - TOP - Inches(0.35)), cd).chart
    plot = style_chart(ch, False, "#,##0")
    plot.has_data_labels = False
    plot.gap_width, plot.overlap = 50, 100
    ch.category_axis.tick_label_position = XL_TICK_LABEL_POSITION.LOW
    good_down = spec.get("good_direction") == "down"  # e.g. cost, FTE or days going down is good
    palette = {"up": RED if good_down else GREEN, "down": GREEN if good_down else RED, "tot": NAVY}
    for n, ser in zip(names, plot.series):
        if n.startswith("base"):
            ser.format.fill.background()
            ser.format.line.fill.background()
            continue
        ser.format.fill.solid()
        ser.format.fill.fore_color.rgb = palette[n.split("_")[1]]
        ser.invert_if_negative = False
    for i, (lo, hi, c, lab) in enumerate(segs):
        ser = plot.series[names.index(label_at[i])]
        dl = ser.points[i].data_label
        dl.position = XL_LABEL_POSITION.INSIDE_END if c == "tot" else XL_LABEL_POSITION.CENTER
        tf = dl.text_frame
        tf.text = lab
        r = tf.paragraphs[0].runs[0]
        r.font.size, r.font.bold, r.font.name = Pt(11), True, FONT
        r.font.color.rgb = WHITE
    if has_panel:
        takeaway_panel(s, LM + Inches(8.4), TOP + Inches(0.1), CW - Inches(8.4), BOTTOM - TOP - Inches(0.1),
                       spec.get("takeaway_heading", "So what"), spec["takeaways"])


def s_table(prs, spec, meta, page):
    s = frame(prs, spec, meta, page)
    head, rows = spec["headers"], spec["rows"]
    has_panel = bool(spec.get("takeaways"))
    tw = Inches(8.4) if has_panel else CW
    unit_label(s, spec, LM, TOP, tw)
    row_h = Inches(0.55) if len(rows) <= 6 else Inches(0.42) if len(rows) <= 9 else Inches(0.34)
    tbl = s.shapes.add_table(len(rows) + 1, len(head), *emu(LM, TOP + Inches(0.35), tw,
                             row_h * (len(rows) + 1))).table
    widths = spec.get("col_widths")
    if widths:
        tot = sum(widths)
        for i, wv in enumerate(widths):
            tbl.columns[i].width = int(round(tw * wv / tot))
    hl = set(spec.get("highlight_rows", []))
    left = set(spec.get("left_cols", [])) | {0}
    for r in range(len(rows) + 1):
        tbl.rows[r].height = row_h
        for c in range(len(head)):
            cell = tbl.cell(r, c)
            val = head[c] if r == 0 else rows[r - 1][c]
            cell.fill.solid()
            if r == 0:
                cell.fill.fore_color.rgb = NAVY
            elif (r - 1) in hl:
                cell.fill.fore_color.rgb = ACCENT_LIGHT
            else:
                cell.fill.fore_color.rgb = WHITE if r % 2 else LIGHT
            cell.margin_left = cell.margin_right = Inches(0.08)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            tf = cell.text_frame
            tf.word_wrap = True
            p = tf.paragraphs[0]
            p.alignment = PP_ALIGN.LEFT if c in left else PP_ALIGN.CENTER
            add_runs(p, val, 12 if r else 12, WHITE if r == 0 else DARK, bold=(r == 0 or (r - 1) in hl))
    if has_panel:
        takeaway_panel(s, LM + Inches(8.7), TOP + Inches(0.1), CW - Inches(8.7), BOTTOM - TOP - Inches(0.1),
                       spec.get("takeaway_heading", "So what"), spec["takeaways"])


def s_matrix(prs, spec, meta, page):
    s = frame(prs, spec, meta, page)
    x0, y0, mw, mh = LM + Inches(0.6), TOP + Inches(0.2), Inches(7.2), Inches(4.7)
    rect(s, x0, y0, mw, mh, fill=None, line=MID)
    line(s, x0 + mw / 2, y0, x0 + mw / 2, y0 + mh, color=MID)
    line(s, x0, y0 + mh / 2, x0 + mw, y0 + mh / 2, color=MID)
    q = spec.get("quadrants", ["", "", "", ""])  # TL, TR, BL, BR
    pos = [(x0, y0), (x0 + mw / 2, y0), (x0, y0 + mh / 2), (x0 + mw / 2, y0 + mh / 2)]
    for (qx, qy), label in zip(pos, q):
        text(s, qx + Inches(0.1), qy + Inches(0.08), mw / 2 - Inches(0.2), Inches(0.4), label, size=11, color=GREY, bold=True)
    text(s, x0, y0 + mh + Inches(0.08), mw, Inches(0.35), spec.get("x_label", "") + "  →", size=12, color=DARK, bold=True, align=PP_ALIGN.CENTER)
    yl = text(s, x0 - Inches(2.75), y0 + mh / 2 - Inches(0.2), mh, Inches(0.4), spec.get("y_label", "") + "  →", size=12, color=DARK, bold=True, align=PP_ALIGN.CENTER)
    yl.rotation = 270
    yl.left, yl.top, yl.width = emu(x0 - Inches(0.45) - mh / 2, y0 + mh / 2 - Inches(0.2), mh)
    for it in spec.get("items", []):
        d = Inches(0.22 + 0.25 * float(it.get("size", 0.5)))
        cx = x0 + int(mw * float(it["x"])) - d // 2
        cy = y0 + int(mh * (1 - float(it["y"]))) - d // 2
        rect(s, cx, cy, d, d, fill=ACCENT if it.get("highlight") else NAVY, shape=MSO_SHAPE.OVAL)
        text(s, cx + d + Inches(0.03), cy + d // 2 - Inches(0.15), Inches(2.0), Inches(0.3), it["label"], size=11, color=DARK)
    if spec.get("takeaways"):
        takeaway_panel(s, LM + Inches(8.4), TOP + Inches(0.1), CW - Inches(8.4), BOTTOM - TOP - Inches(0.1),
                       spec.get("takeaway_heading", "So what"), spec["takeaways"])


def s_issue_tree(prs, spec, meta, page):
    s = frame(prs, spec, meta, page)
    branches = spec.get("branches", [])
    leaves = [(bi, lf) for bi, b in enumerate(branches) for lf in (b.get("children") or [""])]
    n = max(len(leaves), 1)
    legend = any(b.get("status") for b in branches)
    area_top, area_h = TOP + Inches(0.1), BOTTOM - TOP - Inches(0.1) - (Inches(0.35) if legend else 0)
    slot = area_h / n
    rx, rw, bx, bw, lx, lw = LM, Inches(2.6), LM + Inches(3.1), Inches(3.7), LM + Inches(7.3), CW - Inches(7.3)
    root = rect(s, rx, area_top + area_h / 2 - Inches(0.6), rw, Inches(1.2), fill=NAVY)
    box_text(root, spec.get("root", ""), size=13, color=WHITE, bold=True)
    leaf_i = 0
    for bi, b in enumerate(branches):
        kids = b.get("children") or [""]
        top = area_top + slot * leaf_i
        bh = min(slot * len(kids) - Inches(0.1), Inches(1.1))
        by = top + (slot * len(kids)) / 2 - bh / 2
        bshape = rect(s, bx, by, bw, bh, fill=LIGHT, line=None)
        rect(s, bx, by, Inches(0.07), bh, fill=STATUS.get(b.get("status", ""), ACCENT))
        box_text(bshape, b.get("text", ""), size=12, color=NAVY, bold=True)
        line(s, rx + rw, root.top + root.height // 2, bx, by + bh / 2, kind=MSO_CONNECTOR.ELBOW)
        for k in kids:
            if k:
                ly = area_top + slot * leaf_i
                lh = min(slot - Inches(0.08), Inches(0.75))
                lyc = ly + slot / 2 - lh / 2
                ls = rect(s, lx, lyc, lw, lh, fill=None, line=MID)
                label = k if isinstance(k, str) else k.get("text", "")
                box_text(ls, label, size=11, color=DARK, align=PP_ALIGN.LEFT)
                if not isinstance(k, str) and k.get("status"):
                    rect(s, lx + lw - Inches(0.18), lyc + Inches(0.08), Inches(0.12), Inches(0.12),
                         fill=STATUS.get(k["status"], GREY), shape=MSO_SHAPE.OVAL)
                line(s, bx + bw, by + bh / 2, lx, lyc + lh / 2, kind=MSO_CONNECTOR.ELBOW)
            leaf_i += 1
    if legend:
        text(s, LM, BOTTOM - Inches(0.28), CW, Inches(0.3),
             "Hypothesis status:  green = confirmed   amber = open / partly   red = rejected", size=9, color=GREY)


def s_roadmap(prs, spec, meta, page):
    s = frame(prs, spec, meta, page)
    phases, streams = spec["phases"], spec["workstreams"]
    namew = Inches(2.4)
    pw = (CW - namew) / len(phases)
    for i, ph in enumerate(phases):
        hb = rect(s, LM + namew + pw * i + Inches(0.03), TOP + Inches(0.1), pw - Inches(0.06), Inches(0.5), fill=NAVY)
        box_text(hb, ph, size=12, color=WHITE, bold=True)
    rh = (BOTTOM - TOP - Inches(0.75)) / max(len(streams), 1)
    for r, ws in enumerate(streams):
        y = TOP + Inches(0.7) + rh * r
        rect(s, LM, y, CW, rh - Inches(0.06), fill=LIGHT if r % 2 == 0 else None)
        text(s, LM + Inches(0.1), y, namew - Inches(0.2), rh, ws["name"], size=12, color=NAVY, bold=True, anchor=MSO_ANCHOR.MIDDLE)
        items = ws.get("items", [])
        ih = min((rh - Inches(0.15)) / max(len(items), 1), Inches(0.5))
        top_pad = (rh - Inches(0.06) - ih * len(items)) / 2
        for j, it in enumerate(items):
            x1 = LM + namew + pw * it["start"] + Inches(0.06)
            x2 = LM + namew + pw * (it["end"] + 1) - Inches(0.06)
            bar = rect(s, x1, y + top_pad + ih * j, x2 - x1, ih - Inches(0.06),
                       fill=ACCENT if it.get("milestone") else rgb("8DA9C4"), shape=MSO_SHAPE.ROUNDED_RECTANGLE)
            box_text(bar, it["text"], size=10, color=WHITE if it.get("milestone") else DARK, bold=bool(it.get("milestone")))


BUILDERS = {
    "title": s_title, "section": s_section, "exec_summary": s_exec_summary, "bullets": s_bullets,
    "columns": s_columns, "kpi": s_kpi, "chart": s_chart, "waterfall": s_waterfall, "table": s_table,
    "matrix_2x2": s_matrix, "issue_tree": s_issue_tree, "roadmap": s_roadmap,
}


def build(spec, out):
    prs = Presentation()
    prs.slide_width, prs.slide_height = W, H
    meta = spec.get("meta", {})
    for i, sl in enumerate(spec["slides"], start=1):
        kind = sl.get("type")
        if kind not in BUILDERS:
            raise SystemExit(f"slide {i}: unknown type '{kind}'. Use one of {sorted(BUILDERS)}")
        BUILDERS[kind](prs, sl, meta, i)
    prs.save(out)
    return len(spec["slides"])


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("spec")
    ap.add_argument("-o", "--out")
    ap.add_argument("--strict", action="store_true", help="exit 1 if the lint finds problems")
    a = ap.parse_args()
    spec = json.loads(Path(a.spec).read_text(encoding="utf-8"))
    out = a.out or str(Path(a.spec).with_suffix(".pptx"))
    n = build(spec, out)
    print(f"Built {n} slides -> {out}")
    if warnings:
        print("LINT:")
        for w in warnings:
            print(" -", w)
        if a.strict:
            sys.exit(1)
    else:
        print("LINT: clean")
