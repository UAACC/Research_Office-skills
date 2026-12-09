"""deckkit: python-pptx helpers for the three house styles: "industrial", "academic" and "corporate".

A deck is one Python build script that imports this file, so every slide's text, table and
number has a single source. python-pptx is the only dependency:

    uv run --with python-pptx python build_deck.py

Typical use:

    import sys; sys.path.insert(0, "<skill>/scripts")
    from deckkit import Deck, INDUSTRIAL, label, sup

    d = Deck(INDUSTRIAL, title="Weekly report", steps=["Setting", "Results", "Analysis"])
    s = d.report_slide(2, ["Sentence title, line one,", "line two with the number 88.0"], "Source: ...")
    d.heading(s, d.x0, 1.74, d.w, "TABLE 1  ·  ACCURACY, %", sub="one pass per exam")
    d.table(s, d.x0, 2.08, [5.2, 2.3, 2.3, 2.33], rows, head=[...], tint=[2, 3])
    d.save("report.pptx")

All positions and sizes are in inches on a 13.333 x 7.5 page; font sizes are in points; colours
are six-digit hex strings without "#".

Text everywhere uses one small format ("runs"):
    "plain text"                                   one run in the default look
    ("text", {"bold": True, "color": "B3261E"})    one run with options: bold, color, size, font, sup, italic,
                                                   muted (True: the style's muted colour)
    ["a ", ("b", {"bold": True}), " c"]            several runs in one paragraph
A newline inside a text is a line break in the same paragraph.

Vertical layout without arithmetic: every helper returns the shape it made, and deck.below(shape, gap)
gives the y just under it. line_height(size) is the height of one line of text in inches.
"""
from dataclasses import dataclass
from pathlib import Path

from lxml import etree
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, MSO_AUTO_SIZE, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

PAGE_W, PAGE_H = 13.333, 7.5
BAND_H = 0.3            # the red band along the bottom edge of a corporate slide
NO_STYLE = "{2D5ABB26-0587-4C30-8999-92F81FD0307C}"  # PowerPoint's built-in "No Style, No Grid" table style


@dataclass(frozen=True)
class Style:
    name: str
    bg: str         # page
    ink: str        # body text
    muted: str      # qualifiers, footnotes, source line
    grey: str       # inactive breadcrumb steps, neutral series, arrows
    title: str      # slide titles
    label: str      # small caps labels above sections
    accent: str     # the one accent colour
    panel: str      # cards, panels, table header row
    hilite: str     # table rows the title is about
    line: str       # thin lines between table rows
    rule: str       # heavier line between groups of rows
    good: str
    warn: str
    bad: str
    head_font: str
    body_font: str
    margin: float   # left and right page margin
    head_fill: str = ""     # table header row; "" = the panel colour
    head_text: str = ""     # text of the table header row; "" = the label colour
    row_label: str = ""     # first column of a table; "" = the title colour
    band: str = ""          # fill of the slim band along the bottom edge (corporate style)
    bullet: str = "•"
    bullet_color: str = ""  # "" = the colour of the text
    radius: float = 0.06    # corner rounding of panels; 0 = square corners


# White page, navy serif titles, blue accent; green / amber / red only for result marks.
INDUSTRIAL = Style(
    name="industrial", bg="FFFFFF", ink="1E2329", muted="5B6573", grey="6B7280", title="1F3A5F", label="1F3A5F",
    accent="2A5DB0", panel="F2F5F9", hilite="E3ECF8", line="D5DAE1", rule="8A94A3",
    good="2E7D32", warn="9A6700", bad="B3261E", head_font="Cambria", body_font="Calibri", margin=0.6,
)
# Warm paper page, dark ink, one burnt-orange accent, a neutral grey-brown for comparison series.
ACADEMIC = Style(
    name="academic", bg="F6F3EC", ink="16202E", muted="4A5363", grey="A89F8F", title="16202E", label="A8460F",
    accent="A8460F", panel="ECE6DA", hilite="ECE6DA", line="D9D2C3", rule="A89F8F",
    good="2E7D32", warn="9A6700", bad="B3261E", head_font="Space Grotesk", body_font="Inter", margin=0.89,
)
# Cold and old-school: white page, the title in red, a slim red band along the bottom, black and greys,
# red as the only colour.
# Square corners, Arial, a dark table header. Red marks the one thing to look at; there is no green or amber.
CORPORATE = Style(
    name="corporate", bg="FFFFFF", ink="1A1A1A", muted="595959", grey="8C8C8C", title="C7000B", label="C7000B",
    accent="C7000B", panel="F2F2F2", hilite="F2F2F2", line="BFBFBF", rule="595959",
    good="1A1A1A", warn="1A1A1A", bad="C7000B", head_font="Arial", body_font="Arial", margin=0.5,
    head_fill="404040", head_text="FFFFFF", row_label="1A1A1A", band="C7000B", bullet="■", bullet_color="C7000B",
    radius=0.0,
)
# Text colours for boxes filled with the academic ink or accent colour.
ON_DARK = {"head": "F3EFE7", "sub": "B9C2CF"}
ON_ACCENT = {"head": "FFF9F2", "sub": "F8E9DD"}


def rgb(hexstr):
    return RGBColor.from_string(hexstr)


def sup(text):
    """A superscript run, for footnote marks."""
    return (text, {"sup": True})


def label(main, sub=None, main_size=None, sub_size=10.5, sub_color=None, **main_opt):
    """A two-line cell: a name (or a number) with a small muted qualifier under it.
    main_opt: run options for the first line, e.g. color=..., bold=True, to mark a result."""
    opt = dict(main_opt)
    if main_size:
        opt["size"] = main_size
    runs = [(main + ("\n" if sub else ""), opt)]
    if sub:
        runs.append((sub, {"bold": False, "size": sub_size, **({"color": sub_color} if sub_color else {"muted": True})}))
    return runs


def line_height(size, spacing=1.05):
    """Height in inches of one line of text at the given point size (PowerPoint's single spacing is about 1.2 em)."""
    return size * 1.2 * spacing / 72


class Deck:
    def __init__(self, style, title="", steps=None):
        """steps: the section names of the breadcrumb (industrial style); one slide can belong to each."""
        self.style = style
        self.steps = steps or []
        self.x0 = style.margin
        self.w = PAGE_W - 2 * style.margin
        self.prs = Presentation()
        self.prs.slide_width = Inches(PAGE_W)
        self.prs.slide_height = Inches(PAGE_H)
        self.prs.core_properties.title = title
        bg = self.prs.slide_master.background.fill
        bg.solid()
        bg.fore_color.rgb = rgb(style.bg)

    # ---- text -----------------------------------------------------------------
    def _add_runs(self, p, runs, size, color, font=None, bold=False):
        st = self.style
        if isinstance(runs, (str, tuple)):
            runs = [runs]
        for run in runs:
            text, opt = (run, {}) if isinstance(run, str) else run
            for i, part in enumerate(text.split("\n")):
                if i:
                    p.add_line_break()
                if not part:
                    continue
                r = p.add_run()
                r.text = part
                f = r.font
                f.name = opt.get("font", font or st.body_font)
                f.size = Pt(opt.get("size") or size)
                f.bold = opt.get("bold", bold)
                if opt.get("italic"):
                    f.italic = True
                f.color.rgb = rgb(st.muted if opt.get("muted") or opt.get("_muted") else opt.get("color", color))
                if opt.get("sup"):
                    r._r.get_or_add_rPr().set("baseline", "30000")

    def text(self, slide, x, y, w, h, paras, size=14, color=None, font=None, bold=False, anchor="top",
             align="left", space_after=0, line_spacing=1.05, name=None, bullets=False):
        """A text box without internal padding. paras: a list of paragraphs, each in the runs format.
        bullets=True gives every paragraph a bullet with a hanging indent."""
        tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
        if name:
            tb.name = name
        tf = tb.text_frame
        tf.word_wrap = True
        tf.vertical_anchor = {"top": MSO_ANCHOR.TOP, "middle": MSO_ANCHOR.MIDDLE, "bottom": MSO_ANCHOR.BOTTOM}[anchor]
        for side in ("left", "right", "top", "bottom"):
            setattr(tf, f"margin_{side}", 0)
        for i, para in enumerate(paras):
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            p.alignment = {"left": PP_ALIGN.LEFT, "center": PP_ALIGN.CENTER, "right": PP_ALIGN.RIGHT}[align]
            p.space_after = Pt(space_after)
            p.line_spacing = line_spacing
            if bullets:
                pPr = p._p.get_or_add_pPr()
                pPr.set("marL", str(Inches(0.22)))
                pPr.set("indent", str(-Inches(0.22)))
                if self.style.bullet_color:
                    etree.SubElement(etree.SubElement(pPr, qn("a:buClr")), qn("a:srgbClr")).set("val", self.style.bullet_color)
                etree.SubElement(pPr, qn("a:buFont")).set("typeface", "Arial")
                etree.SubElement(pPr, qn("a:buChar")).set("char", self.style.bullet)
            self._add_runs(p, para, size, color or self.style.ink, font, bold)
        return tb

    def heading(self, slide, x, y, w, text, sub=None):
        """The small caps label above a section, table or chart. sub: a muted qualifier on the same line."""
        st = self.style
        runs = [(text, {"bold": True, "color": st.label})]
        if isinstance(sub, str):
            runs.append(("        " + sub, {}))
        elif sub:
            runs.extend(sub)
        size = 11 if st.name == "industrial" else 12
        return self.text(slide, x, y, w, 0.28, [runs], size=size, color=st.muted, name=f"Heading: {text}")

    def bullets(self, slide, x, y, w, items, h=None, size=15, space_after=6):
        """Short phrases, one per bullet. The story belongs in the speaker notes, not here.
        h: the box height; left out, it is the height of the items at one line each, so that the preview
        reports a bullet that wraps."""
        if h is None:
            h = len(items) * (line_height(size) + space_after / 72)
        return self.text(slide, x, y, w, h, items, size=size, space_after=space_after, bullets=True, name="Bullets")

    def footnotes(self, slide, y, lines, size=10.5):
        """Small muted lines under a table: what a mark means, a total, the verdict. The box is as tall as
        the lines at one line each, so the preview reports a line that wraps. Continue under it with
        deck.below(box, gap)."""
        h = len(lines) * (line_height(size) + 3 / 72)
        return self.text(slide, self.x0, y, self.w, h, lines, size=size, color=self.style.muted,
                         space_after=3, name="Table notes")

    @staticmethod
    def below(shape, gap=0.0):
        """The y, in inches, just under a shape made by any helper (for a table: under its planned height)."""
        return (shape.top + shape.height) / 914400 + gap

    # ---- shapes ---------------------------------------------------------------
    def panel(self, slide, x, y, w, h, fill=None, name="Panel", radius=None):
        """A filled rectangle without an outline. Use it where the box itself means something: a node of a
        diagram, a group that belongs together. Do not put one behind a sentence or a list to dress it up.
        Rounded by the style's radius; square in the corporate style."""
        radius = self.style.radius if radius is None else radius
        if self.style.radius == 0:
            radius = 0
        kind = MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE
        shp = slide.shapes.add_shape(kind, Inches(x), Inches(y), Inches(w), Inches(h))
        shp.name = name
        if radius:
            shp.adjustments[0] = radius
        shp.fill.solid()
        shp.fill.fore_color.rgb = rgb(fill or self.style.panel)
        shp.line.fill.background()
        shp.shadow.inherit = False
        return shp

    def stat(self, slide, x, y, w, big, caption, color=None, size=28):
        """A headline number in the title font with a small qualifier under it."""
        st = self.style
        self.text(slide, x, y, w, 0.55, [[(big, {"font": st.head_font, "bold": True, "size": size,
                                                 "color": color or st.row_label or st.title})]], name=f"Stat: {big}")
        self.text(slide, x, y + 0.57, w, 0.5, [caption], size=12.5, color=st.muted, name=f"Stat label: {big}")

    def key_message(self, slide, x, y, w, message, sub=None, tag="KEY MESSAGE", size=20, boxed=False, h=None):
        """The one sentence the audience should keep: a small caps tag and the sentence in the title font,
        set directly on the page. sub: (text, colour) for a short qualifier under it.
        boxed=True puts a panel behind it. Leave it off: a box around text reads as filler (see SKILL.md)."""
        st = self.style
        pad = 0.23 if boxed else 0.0
        if boxed:
            self.panel(slide, x, y, w, h or 1.9, name="Key message panel")
            y += 0.14
        self.text(slide, x + pad, y, w - 2 * pad, 0.3, [[(tag, {"bold": True, "color": st.accent})]], size=11,
                  name="Key message label")
        paras = [[(message, {"font": st.head_font, "bold": True, "size": size, "color": st.row_label or st.title})]]
        if sub:
            paras.append([(sub[0], {"bold": True, "size": 13, "color": sub[1]})])
        lines = 2 + (1 if sub else 0)
        return self.text(slide, x + pad, y + 0.34, w - 2 * pad, lines * line_height(size) + 0.2, paras, space_after=6,
                         name="Key message")

    def flow(self, slide, x, y, w, h, steps, size=13, fill=None):
        """A row of boxes joined by arrows: the steps of a loop or a pipeline."""
        st = self.style
        gap = 0.32
        bw = (w - gap * (len(steps) - 1)) / len(steps)
        for i, step in enumerate(steps):
            bx = x + i * (bw + gap)
            self.panel(slide, bx, y, bw, h, fill=fill, name=f"Flow box {i + 1}", radius=0.1)
            self.text(slide, bx + 0.06, y, bw - 0.12, h, [step], size=size, anchor="middle", align="center",
                      name=f"Flow step {i + 1}")
            if i < len(steps) - 1:
                self.text(slide, bx + bw, y, gap, h, [("→", {"color": st.grey})], size=16, anchor="middle",
                          align="center", name=f"Flow arrow {i + 1}")

    def arrow(self, slide, x1, y1, x2, y2, color=None, pt=1.25, head=True):
        """A thin straight line from (x1, y1) to (x2, y2), with an arrow head at the end."""
        ln = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
        ln.name = "Arrow" if head else "Line"
        ln.line.color.rgb = rgb(color or self.style.muted)
        ln.line.width = Pt(pt)
        if head:
            etree.SubElement(ln.line._get_or_add_ln(), qn("a:tailEnd")).set("type", "triangle")
        return ln

    def picture(self, slide, path, x, y, w=None, h=None, name=None):
        """A figure: a screenshot of the product, the paper's real equation, a diagram. Give w or h, not both."""
        pic = slide.shapes.add_picture(str(path), Inches(x), Inches(y), Inches(w) if w else None, Inches(h) if h else None)
        if name:
            pic.name = name
        return pic

    # ---- table ----------------------------------------------------------------
    def table(self, slide, x, y, col_w, rows, head=None, size=14, head_size=12, row_h=0.4, head_h=0.42,
              tint=(), plain=(), rule_after=(), left_cols=1, top_rule=False, merges=(), name="Table",
              pad=0.1):
        """A table with horizontal lines only; the header row sits on the panel colour.

        rows        list of rows; a cell is in the runs format (see label() for two-line cells)
        head        the header row, or None
        tint        indices of the data rows on the highlight colour (the rows the title is about)
        plain       indices of secondary rows: first cell in regular muted type instead of bold
        rule_after  indices of data rows followed by a heavier line, to separate groups
        left_cols   how many leading columns are left-aligned; the rest are centred
        merges      [(row, col, row2, col2, fill)]: merge a block of data cells (indices among the data
                    rows) and fill it; the block's text is the content of its top-left cell
        """
        st = self.style
        all_rows = ([head] if head else []) + list(rows)
        heights = ([head_h] if head else []) + [row_h] * len(rows)
        gf = slide.shapes.add_table(len(all_rows), len(col_w), Inches(x), Inches(y), Inches(sum(col_w)),
                                    Inches(sum(heights)))
        gf.name = name
        tbl = gf.table
        tbl.first_row = False
        tbl.horz_banding = False
        tbl._tbl.tblPr.find(qn("a:tableStyleId")).text = NO_STYLE
        for j, cw in enumerate(col_w):
            tbl.columns[j].width = Inches(cw)
        thin, group = (st.line, 0.75), (st.rule, 1.25)
        off = 1 if head else 0
        block_fill = {}
        for r1, c1, r2, c2, fill in merges:
            for r in range(r1, r2 + 1):
                for c in range(c1, c2 + 1):
                    block_fill[(r, c)] = fill or st.panel
        last = len(all_rows) - 1
        for i, row in enumerate(all_rows):
            tbl.rows[i].height = Inches(heights[i])
            is_head = head is not None and i == 0
            d = i - off
            top = (thin if top_rule else None) if i == 0 else thin
            bottom = thin
            if not is_head and d in rule_after and i != last:
                bottom = group
            if not is_head and d > 0 and (d - 1) in rule_after:
                top = group
            for j in range(len(col_w)):
                content = row[j] if j < len(row) else ""
                shade = (st.head_fill or st.panel) if is_head else block_fill.get((d, j)) or (st.hilite if d in tint else None)
                cell = tbl.cell(i, j)
                tcPr = cell._tc.get_or_add_tcPr()
                for child in list(tcPr):
                    tcPr.remove(child)
                for tag, spec in (("lnL", None), ("lnR", None), ("lnT", top), ("lnB", bottom)):
                    _border(tcPr, tag, spec)
                if shade:
                    etree.SubElement(etree.SubElement(tcPr, qn("a:solidFill")), qn("a:srgbClr")).set("val", shade)
                else:
                    etree.SubElement(tcPr, qn("a:noFill"))
                cell.margin_left = cell.margin_right = Inches(pad)
                cell.margin_top = cell.margin_bottom = Inches(0.03)
                cell.vertical_anchor = MSO_ANCHOR.MIDDLE
                tf = cell.text_frame
                tf.word_wrap = True
                p = tf.paragraphs[0]
                in_block = (d, j) in block_fill
                p.alignment = PP_ALIGN.CENTER if in_block or j >= left_cols else PP_ALIGN.LEFT
                p.line_spacing = 1.0
                if is_head:
                    color, bold, fs = st.head_text or st.label, True, head_size
                    if st.head_fill:  # a dark header row: the small second line must stay readable
                        content = [(r, {}) if isinstance(r, str) else r for r in ([content] if isinstance(content, (str, tuple)) else content)]
                        content = [(t, {**o, "muted": False, "color": "D9D9D9"} if o.get("muted") else o) for t, o in content]
                elif j == 0 and not in_block:
                    color, bold, fs = (st.muted, False, size) if d in plain else (st.row_label or st.title, True, size)
                else:
                    color, bold, fs = st.ink, False, size
                self._add_runs(p, content, fs, color, bold=bold)
        for r1, c1, r2, c2, _ in merges:
            tbl.cell(r1 + off, c1).merge(tbl.cell(r2 + off, c2))
        return gf

    # result marks for table cells
    def good(self, t, bold=False):
        return (t, {"color": self.style.good, "bold": bold})

    def bad(self, t, bold=True):
        return (t, {"color": self.style.bad, "bold": bold})

    def warn(self, t, bold=True):
        return (t, {"color": self.style.warn, "bold": bold})

    def dim(self, t):
        return (t, {"color": self.style.muted, "bold": False})

    def key(self, t, **opt):
        """The cell to look at, in the accent colour and bold. In the corporate style this is the only mark."""
        return (t, {"color": self.style.accent, "bold": True, **opt})

    # ---- slides ---------------------------------------------------------------
    def _title_slide(self):
        s = self.prs.slides.add_slide(self.prs.slide_layouts[5])  # "Title Only": keeps a real title for the outline
        for ph in list(s.placeholders):
            if ph.placeholder_format.type is not None and ph != s.shapes.title:
                ph._element.getparent().remove(ph._element)
        return s

    def _set_title(self, s, y, h, lines, size):
        st = self.style
        t = s.shapes.title
        t.left, t.top, t.width, t.height = Inches(self.x0), Inches(y), Inches(self.w), Inches(h)
        tf = t.text_frame
        tf.word_wrap = True
        tf.auto_size = MSO_AUTO_SIZE.NONE
        tf.vertical_anchor = MSO_ANCHOR.TOP
        for side in ("left", "right", "top", "bottom"):
            setattr(tf, f"margin_{side}", 0)
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.LEFT
        p.line_spacing = 1.0
        self._add_runs(p, "\n".join(lines), size, st.title, font=st.head_font, bold=True)

    def report_slide(self, step, title_lines, source):
        """Industrial frame: breadcrumb, a two-line sentence title, a source line and the page number.
        step: 1-based index into the deck's steps. The body starts at y = 1.72 and ends at 6.9."""
        st = self.style
        s = self._title_slide()
        self._set_title(s, 0.62, 1.0, title_lines, 27)
        crumbs = []
        for i, nm in enumerate(self.steps):
            cur = i + 1 == step
            crumbs.append((f"{i + 1}  {nm}", {"bold": cur, "color": st.title if cur else st.grey}))
            if i < len(self.steps) - 1:
                crumbs.append(("    →    ", {"color": "A0A7B2"}))
        if crumbs:
            self.text(s, self.x0, 0.28, self.w, 0.3, [crumbs], size=11, name="Breadcrumb")
        self.text(s, self.x0, 7.02, 11.4, 0.3, [source], size=9, color=st.muted, name="Source")
        self.text(s, PAGE_W - self.x0 - 0.6, 7.02, 0.6, 0.3, [str(len(self.prs.slides))], size=10, color=st.muted,
                  align="right", name="Page number")
        return s

    def corporate_slide(self, title_lines, source="", takeaway=None):
        """Corporate frame: the title in red on the white page, an optional one-line takeaway under it, the
        source line in grey, and a slim red band along the bottom edge that carries the page number in white.
        Returns (slide, y) where y is where the body starts; the body ends at 6.8."""
        st = self.style
        s = self._title_slide()
        band = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, Inches(PAGE_H - BAND_H), Inches(PAGE_W), Inches(BAND_H))
        band.name = "Bottom band"
        band.fill.solid()
        band.fill.fore_color.rgb = rgb(st.band)
        band.line.fill.background()
        band.shadow.inherit = False
        s.shapes._spTree.remove(band._element)       # behind the page number
        s.shapes._spTree.insert(2, band._element)
        two = len(title_lines) > 1
        self._set_title(s, 0.22 if two else 0.38, 0.75 if two else 0.45, title_lines, 21 if two else 25)
        y = 1.08
        if takeaway:
            self.text(s, self.x0, y, self.w, 0.36, [takeaway], size=17, bold=True, name="Takeaway")
            y += 0.56
        if source:
            self.text(s, self.x0, 6.9, self.w, 0.2, [source], size=9, color=st.grey, name="Source")
        self.text(s, PAGE_W - self.x0 - 0.6, PAGE_H - BAND_H, 0.6, BAND_H, [str(len(self.prs.slides))], size=10,
                  color=st.bg, bold=True, align="right", anchor="middle", name="Page number")
        return s, y

    def poster_slide(self, kicker, title, thesis, title_size=32):
        """Academic frame: an accent caps kicker, a big topic title and a one-line thesis.
        thesis: runs; make the first half bold ink and leave the second half in the muted default.
        Returns (slide, y) where y is where the body starts. No footer, no page number."""
        st = self.style
        s = self._title_slide()
        self.text(s, self.x0, 0.89, self.w, 0.26, [[(kicker.upper(), {"bold": True, "color": st.accent})]], size=12,
                  name="Kicker")
        th = 0.9 if title_size >= 44 else 0.52
        self._set_title(s, 1.18, th, [title], title_size)
        ty = 1.18 + th + 0.08
        self.text(s, self.x0, ty, self.w, 0.34, [thesis], size=16, color=st.muted, name="Thesis")
        return s, ty + 0.5

    # ---- academic pieces --------------------------------------------------------
    def card(self, slide, x, y, w, head, sub, h=0.85):
        """A panel with a bold heading and one muted line: one strength, one contribution."""
        st = self.style
        self.panel(slide, x, y, w, h, name=f"Card: {head}")
        self.text(slide, x + 0.17, y + 0.14, w - 0.3, 0.32, [[(head, {"font": st.head_font, "bold": True})]], size=16,
                  name=f"Card head: {head}")
        self.text(slide, x + 0.17, y + 0.45, w - 0.3, 0.28, [sub], size=13, color=st.muted, name=f"Card text: {head}")

    def timeline(self, slide, x, y, rows, w=6.7, step=0.725):
        """Rows of (when, what, detail) beside a thin vertical line; pass a 4th item True for the current row."""
        st = self.style
        self.arrow(slide, x + 0.01, y, x + 0.01, y + step * len(rows) - 0.18, color=st.grey, pt=1, head=False)
        for i, row in enumerate(rows):
            when, what, detail = row[:3]
            now = len(row) > 3 and row[3]
            ry = y + i * step
            self.text(slide, x + 0.25, ry + 0.05, 1.1, 0.22, [[(when, {"bold": True, "color": st.accent})]], size=12,
                      name=f"When: {when}")
            self.text(slide, x + 1.46, ry, w - 1.46, 0.32,
                      [[(what, {"font": st.head_font, "bold": True, "color": st.accent if now else st.ink})]], size=16,
                      name=f"What: {what}")
            self.text(slide, x + 1.46, ry + 0.31, w - 1.46, 0.28, [detail], size=13, color=st.muted,
                      name=f"Detail: {what}")

    def box(self, slide, x, y, w, head, sub, kind="plain", h=0.67):
        """A node of a mechanism drawing. kind: "dark" (the teacher, the baseline system), "ours" (accent)
        or "plain" (a step)."""
        st = self.style
        fill = {"dark": st.ink, "ours": st.accent, "plain": st.panel}[kind]
        tc = {"dark": ON_DARK, "ours": ON_ACCENT, "plain": {"head": st.ink, "sub": st.muted}}[kind]
        self.panel(slide, x, y, w, h, fill=fill, name=f"Box: {head}", radius=0.12)
        self.text(slide, x + 0.15, y + 0.09, w - 0.25, 0.27, [[(head, {"font": st.head_font, "bold": True,
                                                                       "color": tc["head"]})]], size=14,
                  name=f"Box head: {head}")
        self.text(slide, x + 0.15, y + 0.35, w - 0.25, 0.25, [[(sub, {"color": tc["sub"]})]], size=12,
                  name=f"Box text: {head}")

    def bars(self, slide, x, y, w, title, series, vmax=None, vmin=0.0, bar_h=0.15, step=0.21, size=12, names=None,
             name_w=0.0):
        """Horizontal bars with the value at the bar end, for one metric.
        series: [(value_text, value, kind)] with kind "dark", "neutral" or "ours" (accent, bold value).
        Thin by default (academic). For a figure that fills a slide, raise bar_h, step and size, and give
        names (one label per bar, drawn left of the bars in a column name_w wide).
        vmin: the value where the bars start; say on the slide when it is not 0."""
        st = self.style
        if title:
            self.text(slide, x, y, w, 0.26, [[(title, {"bold": True})]], size=12, name=f"Bars: {title}")
            y += 0.28
        vmax = vmax or max(v for _, v, _ in series)
        room = w - name_w - 0.09 * size  # leave space for the value text
        x0 = x + name_w
        for i, (txt, v, kind) in enumerate(series):
            by = y + i * step
            if names:
                self.text(slide, x, by, name_w - 0.15, bar_h, [names[i]], size=size, anchor="middle",
                          name=f"Bar name {i + 1}")
            bw = max(0.05, room * (v - vmin) / (vmax - vmin))
            col = {"dark": st.ink, "neutral": st.grey, "ours": st.accent}[kind]
            bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x0), Inches(by), Inches(bw), Inches(bar_h))
            bar.name = f"Bar: {title} {i + 1}"
            bar.fill.solid()
            bar.fill.fore_color.rgb = rgb(col)
            bar.line.fill.background()
            bar.shadow.inherit = False
            ours = kind == "ours"
            self.text(slide, x0 + bw + 0.08, by + bar_h / 2 - line_height(size) / 2 - 0.01, 0.085 * size, line_height(size) + 0.02,
                      [[(txt, {"bold": ours, "color": st.accent if ours else st.muted})]], size=size,
                      name=f"Bar value: {title} {i + 1}")

    def legend(self, slide, x, y, items):
        """Small colour squares with labels, for the bars. items: [(label, kind)]. Returns the end x."""
        st = self.style
        for text, kind in items:
            col = {"dark": st.ink, "neutral": st.grey, "ours": st.accent}[kind]
            sq = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y + 0.04), Inches(0.15), Inches(0.15))
            sq.name = f"Legend mark: {text}"
            sq.fill.solid()
            sq.fill.fore_color.rgb = rgb(col)
            sq.line.fill.background()
            sq.shadow.inherit = False
            tw = 0.085 * len(text) + 0.25
            self.text(slide, x + 0.24, y, tw, 0.26, [text], size=12, color=st.muted, name=f"Legend: {text}")
            x += 0.24 + tw
        return x

    def takeaway(self, slide, y, bold, tail=""):
        """The closing line of an academic slide: one bold sentence and a muted tail."""
        return self.text(slide, self.x0, y, self.w, 0.3, [[(bold, {"bold": True, "color": self.style.ink}), tail]],
                         size=13, color=self.style.muted, name="Takeaway")

    # ---- output ---------------------------------------------------------------
    def save(self, path):
        """Writes the deck. Refuses while the file is open in PowerPoint, so hand edits are not overwritten."""
        path = Path(path)
        lock = path.with_name("~$" + path.name)
        if lock.exists():
            raise SystemExit(f"{path.name} is open in PowerPoint. Close it first: this script overwrites the file, "
                             "including any edits made by hand.")
        self.prs.save(str(path))
        print("wrote", path)


def _border(tcPr, tag, spec):
    ln = etree.SubElement(tcPr, qn(f"a:{tag}"))
    if spec is None:
        ln.set("w", "0")
        etree.SubElement(ln, qn("a:noFill"))
        return
    color, pt = spec
    ln.set("w", str(int(pt * 12700)))
    ln.set("cap", "flat")
    ln.set("cmpd", "sng")
    ln.set("algn", "ctr")
    etree.SubElement(etree.SubElement(ln, qn("a:solidFill")), qn("a:srgbClr")).set("val", color)
    etree.SubElement(ln, qn("a:prstDash")).set("val", "solid")
