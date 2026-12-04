"""preview: draw every slide of a .pptx as HTML, report text that does not fit, and take PNG pictures.

For machines without PowerPoint or LibreOffice. It reads the .pptx with python-pptx and draws text boxes,
shapes, tables, straight lines and pictures at their real positions. A headless Chrome or Edge then takes
one picture per slide. Charts, SmartArt, gradients and rotated shapes are not drawn (a chart shows as a
grey box). The widths of the letters are right only when the deck's fonts are installed, or are web fonts
this script knows (Inter, Space Grotesk) and the machine is online.

    python preview.py deck.pptx [output folder]     default folder: preview/ next to the deck

Writes slide-N.png (the pictures to look at and keep) and slide-N.html, all.html (by-products; delete or
ignore them), and prints a report: text boxes whose text is taller than the box, tables that grew past
their planned height, shapes that leave the page, and text drawn on top of other text or of a table.
The report cannot judge a slide that is merely crowded or lopsided: look at every picture.
A real renderer is still the final check: open the deck once in PowerPoint when one is at hand.
Set DECK_BROWSER to the path of a Chrome or Edge binary if none is found.
"""
import base64
import html
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from lxml import etree
from pptx import Presentation
from pptx.opc.constants import RELATIONSHIP_TYPE as RT

A = "http://schemas.openxmlformats.org/drawingml/2006/main"
P = "http://schemas.openxmlformats.org/presentationml/2006/main"
NS = {"a": A, "p": P}
EMU = 914400
WEB_FONTS = {"Inter": "Inter:wght@400;700", "Space Grotesk": "Space+Grotesk:wght@400;700"}
SCHEME_ALIAS = {"tx1": "dk1", "tx2": "dk2", "bg1": "lt1", "bg2": "lt2"}


def inch(v):
    return f"{int(v) / EMU:.4f}in"


class Theme:
    def __init__(self, prs):
        self.colors, self.major, self.minor = {}, "Calibri", "Calibri"
        try:
            root = etree.fromstring(prs.slide_master.part.part_related_by(RT.THEME).blob)
        except Exception:
            return
        for el in root.find(".//a:clrScheme", NS):
            child = el[0]
            self.colors[etree.QName(el).localname] = child.get("val") if child.tag == f"{{{A}}}srgbClr" else child.get("lastClr", "000000")
        for which in ("major", "minor"):
            latin = root.find(f".//a:{which}Font/a:latin", NS)
            if latin is not None and latin.get("typeface"):
                setattr(self, which, latin.get("typeface"))

    def color(self, parent):
        """The colour of the first solid fill found directly under parent, or None."""
        if parent is None:
            return None
        fill = parent.find("a:solidFill", NS)
        if fill is None:
            return None
        rgb = fill.find("a:srgbClr", NS)
        if rgb is not None:
            return rgb.get("val")
        sch = fill.find("a:schemeClr", NS)
        if sch is not None:
            return self.colors.get(SCHEME_ALIAS.get(sch.get("val"), sch.get("val")))
        return None

    def font(self, name, is_title):
        if not name:
            return self.major if is_title else self.minor
        return {"+mj-lt": self.major, "+mn-lt": self.minor}.get(name, name)


def text_frame_html(txBody, theme, fonts, is_title=False, default_size=18.0, default_color="000000"):
    """The paragraphs of a text body as HTML."""
    out = []
    for p in txBody.findall("a:p", NS):
        pPr = p.find("a:pPr", NS)
        css = []
        bullet = ""
        if pPr is not None:
            css.append("text-align:" + {"ctr": "center", "r": "right", "just": "justify"}.get(pPr.get("algn"), "left"))
            mar, ind = int(pPr.get("marL", 0)), int(pPr.get("indent", 0))
            if mar:
                css.append(f"margin-left:{inch(mar)}")
            if ind:
                css.append(f"text-indent:{inch(ind)}")
            pct = pPr.find("a:lnSpc/a:spcPct", NS)
            mult = int(pct.get("val")) / 100000 if pct is not None else 1.0
            css.append(f"line-height:{1.2 * mult:.3f}")
            aft = pPr.find("a:spcAft/a:spcPts", NS)
            if aft is not None:
                css.append(f"margin-bottom:{int(aft.get('val')) / 100}pt")
            bu = pPr.find("a:buChar", NS)
            if bu is not None:
                bullet = f'<span style="display:inline-block;width:{inch(-ind) if ind < 0 else "0.22in"};text-indent:0">{html.escape(bu.get("char"))}</span>'
        else:
            css.append("line-height:1.2")
        # One <div> per line: a line break starts a new one, so that each line takes its height from its own
        # font size, as in PowerPoint (a small second line under a large first one is a small line).
        lines, sizes = [[]], [None]
        for node in p:
            tag = etree.QName(node).localname
            if tag == "br":
                lines.append([])
                sizes.append(None)
            elif tag in ("r", "fld"):
                rPr = node.find("a:rPr", NS)
                t = node.find("a:t", NS)
                txt = html.escape(t.text or "") if t is not None else ""
                st = []
                size, color, name = default_size, default_color, None
                if rPr is not None:
                    if rPr.get("sz"):
                        size = int(rPr.get("sz")) / 100
                    if rPr.get("b") == "1":
                        st.append("font-weight:700")
                    if rPr.get("i") == "1":
                        st.append("font-style:italic")
                    color = theme.color(rPr) or color
                    latin = rPr.find("a:latin", NS)
                    name = latin.get("typeface") if latin is not None else None
                name = theme.font(name, is_title)
                fonts.add(name)
                sizes[-1] = max(sizes[-1] or 0, size)
                if rPr is not None and rPr.get("baseline") and int(rPr.get("baseline")) > 0:
                    st.append("vertical-align:super")
                    size = round(size * 0.65, 2)
                st += [f"font-size:{size}pt", f"color:#{color}", f"font-family:'{name}',Calibri,Arial,sans-serif"]
                lines[-1].append(f'<span style="{";".join(st)}">{txt}</span>')
        end = p.find("a:endParaRPr", NS)
        empty = int(end.get("sz")) / 100 if end is not None and end.get("sz") else default_size
        last = len(lines) - 1
        for k, parts in enumerate(lines):
            size = sizes[k] or next((z for z in sizes if z), empty)
            mine = [c for c in css if (k == 0 or not c.startswith("text-indent")) and (k == last or not c.startswith("margin-bottom"))]
            mine.append(f"font-size:{size}pt")
            inner = "".join(parts) or "&nbsp;"
            out.append(f'<div style="{";".join(mine)}">{bullet if k == 0 else ""}{inner}</div>')
    return "".join(out)


def body_css(bodyPr, defaults=(91440, 45720, 91440, 45720)):
    """Padding and vertical anchor of a text body."""
    ins = [int(bodyPr.get(k, d)) if bodyPr is not None else d for k, d in zip(("lIns", "tIns", "rIns", "bIns"), defaults)]
    anchor = (bodyPr.get("anchor") if bodyPr is not None else None) or "t"
    just = {"t": "flex-start", "ctr": "center", "b": "flex-end"}.get(anchor, "flex-start")
    return f"padding:{inch(ins[1])} {inch(ins[2])} {inch(ins[3])} {inch(ins[0])};justify-content:{just}"


def line_css(ln, theme):
    """CSS border value for an <a:ln>-like element, or None for no line."""
    if ln is None or ln.find("a:noFill", NS) is not None:
        return None
    color = theme.color(ln)
    if not color:
        return None
    return f"{max(int(ln.get('w', 12700)) / 12700, 0.5):.2f}pt solid #{color}"


def shape_html(el, theme, fonts, ox=0, oy=0):
    tag = etree.QName(el).localname
    if tag == "grpSp":  # a group: draw its members (their own positions; no scaling)
        return "".join(shape_html(c, theme, fonts, ox, oy) for c in el)
    xfrm = el.find(".//a:xfrm", NS) if tag != "graphicFrame" else el.find("p:xfrm", NS)
    if xfrm is None or xfrm.find("a:off", NS) is None:
        return ""
    off, ext = xfrm.find("a:off", NS), xfrm.find("a:ext", NS)
    x, y, w, h = int(off.get("x")) + ox, int(off.get("y")) + oy, int(ext.get("cx")), int(ext.get("cy"))
    cNvPr = el.find(".//p:cNvPr", NS)
    name = html.escape(cNvPr.get("name", "")) if cNvPr is not None else ""
    pos = f"left:{inch(x)};top:{inch(y)};width:{inch(w)};height:{inch(h)}"

    if tag == "pic":
        return f'<img class="sh" data-name="{name}" style="{pos}" src="{el.get("_data", "")}">'

    if tag == "cxnSp":
        ln = el.find("p:spPr/a:ln", NS)
        color = theme.color(ln) or "5B6573"
        width = int(ln.get("w", 12700)) / 12700 if ln is not None else 1
        x1, y1, x2, y2 = x, y, x + w, y + h
        if xfrm.get("flipH") == "1":
            x1, x2 = x2, x1
        if xfrm.get("flipV") == "1":
            y1, y2 = y2, y1
        head = ln is not None and ln.find("a:tailEnd", NS) is not None
        px = lambda v: f"{int(v) / EMU * 96:.2f}"
        marker = (f'<defs><marker id="m{id(el)}" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto">'
                  f'<path d="M0,0 L8,4 L0,8 z" fill="#{color}"/></marker></defs>') if head else ""
        end = f' marker-end="url(#m{id(el)})"' if head else ""
        return (f'<svg class="ln" data-name="{name}">{marker}<line x1="{px(x1)}" y1="{px(y1)}" x2="{px(x2)}" y2="{px(y2)}" '
                f'stroke="#{color}" stroke-width="{width * 96 / 72:.2f}"{end}/></svg>')

    if tag == "graphicFrame":
        tbl = el.find(".//a:tbl", NS)
        if tbl is None:
            return f'<div class="sh chart" data-name="{name}" style="{pos}">chart or object: not drawn in this preview</div>'
        cols = "".join(f'<col style="width:{inch(c.get("w"))}">' for c in tbl.findall("a:tblGrid/a:gridCol", NS))
        rows, planned = [], 0
        for tr in tbl.findall("a:tr", NS):
            planned += int(tr.get("h"))
            cells = []
            for tc in tr.findall("a:tc", NS):
                if tc.get("hMerge") == "1" or tc.get("vMerge") == "1":
                    continue
                tcPr = tc.find("a:tcPr", NS)
                css = ["vertical-align:" + {"ctr": "middle", "b": "bottom"}.get(tcPr.get("anchor") if tcPr is not None else None, "top")]
                if tcPr is not None:
                    pad = [int(tcPr.get(k, d)) for k, d in (("marT", 45720), ("marR", 91440), ("marB", 45720), ("marL", 91440))]
                    css.append("padding:" + " ".join(inch(v) for v in pad))
                    fill = theme.color(tcPr)
                    if fill:
                        css.append(f"background:#{fill}")
                    for side, key in (("left", "lnL"), ("right", "lnR"), ("top", "lnT"), ("bottom", "lnB")):
                        b = line_css(tcPr.find(f"a:{key}", NS), theme)
                        if b:
                            css.append(f"border-{side}:{b}")
                span = "".join(f' {k}="{tc.get(a)}"' for k, a in (("colspan", "gridSpan"), ("rowspan", "rowSpan")) if tc.get(a))
                inner = text_frame_html(tc.find("a:txBody", NS), theme, fonts) if tc.find("a:txBody", NS) is not None else ""
                cells.append(f'<td{span} style="{";".join(css)}">{inner}</td>')
            rows.append(f'<tr style="height:{inch(tr.get("h"))}">{"".join(cells)}</tr>')
        return (f'<table class="sh" data-name="{name}" data-planned="{planned / EMU * 96:.1f}" '
                f'style="left:{inch(x)};top:{inch(y)};width:{inch(w)}"><colgroup>{cols}</colgroup>{"".join(rows)}</table>')

    if tag != "sp":
        return ""
    spPr = el.find("p:spPr", NS)
    css = [pos]
    fill = theme.color(spPr)
    if fill:
        css.append(f"background:#{fill}")
    border = line_css(spPr.find("a:ln", NS), theme) if spPr is not None else None
    if border:
        css.append(f"border:{border};box-sizing:border-box")
    geom = spPr.find("a:prstGeom", NS) if spPr is not None else None
    prst = geom.get("prst") if geom is not None else "rect"
    if prst == "roundRect":
        gd = geom.find("a:avLst/a:gd", NS)
        adj = int(gd.get("fmla").split()[-1]) if gd is not None else 16667
        css.append(f"border-radius:{min(w, h) * adj / 100000 / EMU:.4f}in")
    elif prst == "ellipse":
        css.append("border-radius:50%")
    txBody = el.find("p:txBody", NS)
    inner, fit = "", ""
    if txBody is not None and "".join(txBody.itertext()).strip():
        is_title = el.find("p:nvSpPr/p:nvPr/p:ph", NS) is not None
        inner = f'<div class="tf" style="{body_css(txBody.find("a:bodyPr", NS))}"><div class="tx">{text_frame_html(txBody, theme, fonts, is_title)}</div></div>'
        fit = " fit"
    return f'<div class="sh{fit}" data-name="{name}" style="{";".join(css)}">{inner}</div>'


CSS = """html,body{margin:0;padding:0}
.slide{position:relative;overflow:hidden;font-family:Calibri,Arial,sans-serif}
.sh{position:absolute;margin:0}
.tf{display:flex;flex-direction:column;height:100%;box-sizing:border-box}
.ln{position:absolute;left:0;top:0;width:100%;height:100%;overflow:visible}
table.sh{border-collapse:collapse;table-layout:fixed}
td{overflow:hidden;word-wrap:break-word}
.tx div,td div{white-space:pre-wrap}
.chart{background:#E9ECF0;color:#5B6573;font-size:11pt;display:flex;align-items:center;justify-content:center}"""
CHECK = """<pre id="report"></pre><script>
const out=[];document.querySelectorAll('.slide').forEach((s,i)=>{const n='slide '+(i+1)+': ';
  const W=s.clientWidth,H=s.clientHeight,r0=s.getBoundingClientRect();
  s.querySelectorAll('.sh').forEach(e=>{const r=e.getBoundingClientRect(),nm=e.dataset.name||e.tagName;
    if(r.left-r0.left<-1||r.top-r0.top<-1||r.right-r0.left>W+1||r.bottom-r0.top>H+1)out.push(n+'"'+nm+'" leaves the page');
    if(e.classList.contains('fit')){const t=e.querySelector('.tx');const tf=e.querySelector('.tf');const cs=getComputedStyle(tf);
      const room=tf.clientHeight-parseFloat(cs.paddingTop)-parseFloat(cs.paddingBottom);
      if(t&&t.offsetHeight>room+2)out.push(n+'text of "'+nm+'" is '+Math.round(t.offsetHeight-room)+'px taller than its box');}
    if(e.tagName==='TABLE'&&e.offsetHeight>parseFloat(e.dataset.planned)+2)out.push(n+'table "'+nm+'" is '+Math.round(e.offsetHeight-parseFloat(e.dataset.planned))+'px taller than planned: a cell wraps');});
  // text drawn on top of other text or of a table: the ink of each text box against the others
  const inks=[];s.querySelectorAll('.sh.fit, table.sh').forEach(e=>{let l=1e9,t=1e9,r=-1e9,b=-1e9;
    const parts=e.tagName==='TABLE'?[e]:e.querySelectorAll('span');
    parts.forEach(p=>{for(const q of p.getClientRects()){if(q.width<1||q.height<1)continue;l=Math.min(l,q.left);t=Math.min(t,q.top);r=Math.max(r,q.right);b=Math.max(b,q.bottom);}});
    if(r>l)inks.push({nm:e.dataset.name||e.tagName,l,t,r,b});});
  for(let a=0;a<inks.length;a++)for(let c=a+1;c<inks.length;c++){const A=inks[a],B=inks[c];
    const w=Math.min(A.r,B.r)-Math.max(A.l,B.l),h=Math.min(A.b,B.b)-Math.max(A.t,B.t);
    if(w>3&&h>3)out.push(n+'"'+A.nm+'" and "'+B.nm+'" overlap by '+Math.round(w)+' x '+Math.round(h)+'px');}
  // the body must stay clear of the source line at the bottom
  const src=inks.find(k=>k.nm==='Source');
  if(src)inks.forEach(k=>{if(k!==src&&k.nm!=='Page number'&&k.t<src.t&&k.b>src.t-8&&Math.min(k.r,src.r)-Math.max(k.l,src.l)>3)out.push(n+'"'+k.nm+'" ends '+Math.round(src.t-k.b)+'px above the source line: leave more room');});});
document.getElementById('report').textContent='REPORT_BEGIN\\n'+(out.join('\\n')||'no overflow')+'\\nREPORT_END';</script>"""


def find_browser():
    cands = [os.environ.get("DECK_BROWSER"),
             r"C:\Program Files\Google\Chrome\Application\chrome.exe",
             r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
             r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
             r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
             "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
             "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge"]
    cands += [shutil.which(n) for n in ("google-chrome", "chromium", "chromium-browser", "microsoft-edge", "chrome")]
    return next((c for c in cands if c and Path(c).exists()), None)


def main():
    deck = Path(sys.argv[1]).resolve()
    out = Path(sys.argv[2]).resolve() if len(sys.argv) > 2 else deck.parent / "preview"
    out.mkdir(parents=True, exist_ok=True)
    prs = Presentation(str(deck))
    theme = Theme(prs)
    W, H = prs.slide_width, prs.slide_height
    bg = "FFFFFF"
    try:
        fill = prs.slide_master.background.fill
        if fill.type == 1:
            bg = str(fill.fore_color.rgb)
    except Exception:
        pass
    fonts, pages = set(), []
    for slide in prs.slides:
        for pic in slide.shapes._spTree.iter(f"{{{P}}}pic"):  # hand the image bytes to shape_html
            rid = pic.find(".//a:blip", NS).get("{http://schemas.openxmlformats.org/officeDocument/2006/relationships}embed")
            part = slide.part.related_part(rid)
            pic.set("_data", f"data:{part.content_type};base64,{base64.b64encode(part.blob).decode()}")
        body = "".join(shape_html(el, theme, fonts) for el in slide.shapes._spTree)
        pages.append(f'<div class="slide" style="width:{inch(W)};height:{inch(H)};background:#{bg}">{body}</div>')
    web = [WEB_FONTS[f] for f in sorted(fonts) if f in WEB_FONTS]
    link = f'<link href="https://fonts.googleapis.com/css2?{"&".join("family=" + f for f in web)}&display=swap" rel="stylesheet">' if web else ""
    page = lambda body, check: f'<!doctype html><html><head><meta charset="utf-8">{link}<style>{CSS}</style></head><body>{body}{CHECK if check else ""}</body></html>'
    for i, body in enumerate(pages, 1):
        (out / f"slide-{i}.html").write_text(page(body, False), encoding="utf-8")
    (out / "all.html").write_text(page("\n".join(pages), True), encoding="utf-8")
    print(f"{len(pages)} slides -> {out}")
    print("fonts used:", ", ".join(sorted(fonts)))

    browser = find_browser()
    if not browser:
        print("No Chrome or Edge found: wrote the HTML only. Open all.html in a browser, or set DECK_BROWSER.")
        return
    # The browser's profile and temporary files go into the output folder and are removed at the end,
    # so nothing is left in the system's temp folder.
    prof = Path(tempfile.mkdtemp(prefix=".browser-", dir=out))
    env = {**os.environ, "TEMP": str(prof), "TMP": str(prof), "TMPDIR": str(prof)}
    base = [browser, "--headless=new", "--disable-gpu", "--no-first-run", f"--user-data-dir={prof / 'profile'}"]
    try:
        dom = subprocess.run(base + ["--virtual-time-budget=5000", "--dump-dom", (out / "all.html").as_uri()],
                             capture_output=True, timeout=120, env=env).stdout.decode("utf-8", "replace")
        found = re.search(r'<pre id="report">REPORT_BEGIN(.*?)REPORT_END</pre>', dom, re.S)
        rep = html.unescape(found.group(1)).strip() if found else "report not found"
        print("=== overflow ===")
        print(rep)
        wpx, hpx = round(W / EMU * 96), round(H / EMU * 96)
        for i in range(1, len(pages) + 1):
            png = out / f"slide-{i}.png"
            png.unlink(missing_ok=True)
            subprocess.run(base + ["--hide-scrollbars", "--force-device-scale-factor=1.5", f"--window-size={wpx},{hpx}",
                                   "--virtual-time-budget=5000", f"--screenshot={png}", (out / f"slide-{i}.html").as_uri()],
                           capture_output=True, timeout=120, env=env)
            print("picture:", png if png.exists() else f"FAILED for slide {i}")
    finally:
        shutil.rmtree(prof, ignore_errors=True)


if __name__ == "__main__":
    main()
