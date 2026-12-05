"""
House style for schemdraw figures used in the long-answer practice questions.

Import this module, call `setup()`, draw with schemdraw and the helpers below, then write the
file with `save_figure()`. The helpers reproduce the look of the hand-written figures: a slate
ink colour, blue registers, amber multiplexers, grey functional blocks, dashed orange control
signals and real <text> elements set in Segoe UI / Consolas.

Scale: one drawing unit is 36 SVG user units (px). Text sizes are in px, so a 13 px label next
to a 1.0 x 0.95 register matches the hand-written figures.
"""

from __future__ import annotations

import xml.etree.ElementTree as ET
from pathlib import Path

import schemdraw
import schemdraw.elements as elm
from schemdraw.segments import Segment, SegmentPoly, SegmentText

# --- Palette -------------------------------------------------------------------------------

INK = "#1f2937"            # wires, outlines and body text
MUTED = "#475569"          # secondary text (bus widths, legends)
SUBTLE = "#64748b"         # stage headings, column headers
GUIDE = "#94a3b8"          # dashed time guides, undriven bus lines
SEPARATOR = "#cbd5e1"      # stage separators, hatching
BAND = "#f8fafc"           # alternating stage background

REG_FILL, REG_STROKE = "#dbeafe", "#1d4ed8"        # registers, valid data on a bus
MUX_FILL, MUX_STROKE = "#fef3c7", "#a16207"        # multiplexers, highlighted bit fields
MUX_INDEX = "#78350f"                              # mux input numbers, flag names
BLOCK_FILL, BLOCK_STROKE = "#f1f5f9", "#334155"    # ALU, memory, register file, adder
CTRL = "#c2410c"                                   # control signals
ACCENT = "#0f766e"                                 # one emphasized path (e.g. forwarding)

FONT = "Segoe UI, Helvetica Neue, Arial, sans-serif"
MONO = "Consolas, Menlo, Courier New, monospace"

# schemdraw's timing diagram fills data states '3'..'9' with fixed colours; map them onto ours
TIMING_FILLS = {
    "#feffc2": REG_FILL,
    "#ffe2ba": MUX_FILL,
    "#abd9ff": "#e0e7ff",
    "#bdfbff": BLOCK_FILL,
    "#bdffcb": "#dcfce7",
    "#e3a5fa": "#f3e8ff",
    "#f7b7bd": "#fee2e2",
}

ARROW_W, ARROW_L = 0.2, 0.24
SVG_NS = "http://www.w3.org/2000/svg"


# --- Set-up --------------------------------------------------------------------------------

def setup(fontsize: float = 13, lw: float = 1.6) -> None:
    """
    Configures schemdraw for house-style SVG output.

    Parameters
    ----------
    fontsize : float, optional
        Default label size in px (the hand-written figures use 13).
    lw : float, optional
        Default stroke width for wires and outlines.

    Returns
    -------
    None
    """
    schemdraw.use("svg")
    # Path-mode text (the default when ziamath is installed) cannot be searched or edited
    schemdraw.svgconfig.text = "text"
    schemdraw.svgconfig.precision = 2
    schemdraw.config(font=FONT, fontsize=fontsize, lw=lw, color=INK, margin=0.4)
    _angle_timing_ends()


def _angle_timing_ends() -> None:
    """
    Makes a timing-diagram data block end in a straight angled point when the next state is
    high-impedance ('z'), like every other transition.

    schemdraw draws that one end as an exponential curve (and starts the following 'z' line
    where the curve finishes), while the left end of the block and the ends of 'x' blocks are
    straight angled edges. Safe to call more than once.

    Returns
    -------
    None
    """
    from schemdraw.logic import timingwaves as tw

    if getattr(tw.WaveV, "_house_angled", False):
        return
    verts_out, z_verts_in = tw.WaveV.verts_out, tw.Wavez.verts_in

    def data_out(self):
        if self.nlevel == "z":
            # Same point as the data -> 'x' end: tip on the mid-line, half a rise time out
            return [(self.xend, self.y0), (self.xend + self.rise / 2, self.yhalf), (self.xend, self.y1)]
        return verts_out(self)

    def z_in(self):
        if self.plevel == "V":
            return [(self.xrisehalf, self.yhalf)]  # start the mid-line at the block's tip
        return z_verts_in(self)

    tw.WaveV.verts_out, tw.Wavez.verts_in = data_out, z_in
    tw.WaveV._house_angled = True


# --- Building blocks -----------------------------------------------------------------------

class _Fixed(elm.Element):
    """
    Base for house shapes: never rotates with the drawing direction and leaves the
    drawing direction unchanged after placement.
    """

    def __init__(self, **kwargs) -> None:
        super().__init__(**kwargs)
        # Without this, a shape placed after a vertical wire is drawn rotated by 90 degrees
        self.params["theta"] = 0

    def _box(self, w: float, h: float, stroke: str, fill: str, radius: float) -> None:
        """
        Adds a rectangle with its left edge on x = 0, centred on y = 0, plus compass anchors.

        Parameters
        ----------
        w, h : float
            Width and height.
        stroke, fill : str
            Outline and fill colours.
        radius : float
            Corner radius.

        Returns
        -------
        None
        """
        self.segments.append(SegmentPoly([(0, h / 2), (w, h / 2), (w, -h / 2), (0, -h / 2)],
                                         cornerradius=radius, color=stroke, fill=fill, lw=1.6))
        self.anchors.update(W=(0, 0), E=(w, 0), N=(w / 2, h / 2), S=(w / 2, -h / 2), center=(w / 2, 0),
                            NW=(0, h / 2), NE=(w, h / 2), SW=(0, -h / 2), SE=(w, -h / 2))
        self.params["drop"] = (w, 0)


class Register(_Fixed):
    """
    Small rounded register box (RA, RZ, PC ...) with the name centred inside.

    Placed by its left-middle point. Anchors: `W`, `E`, `N`, `S`, `center` and corners.

    Parameters
    ----------
    name : str
        Register name.
    w : float, optional
        Box width (wider for names such as "PC-Temp").
    h : float, optional
        Box height.
    """

    def __init__(self, name: str, w: float = 1.0, h: float = 0.95, **kwargs) -> None:
        super().__init__(**kwargs)
        self._box(w, h, REG_STROKE, REG_FILL, 0.08)
        self.segments.append(SegmentText((w / 2, 0), name, align=("center", "center"), fontsize=13, color=INK))


class Block(_Fixed):
    """
    Grey functional block (register file, memory, adder) with an optional title.

    Placed by its left-middle point. Anchors: compass points and corners, plus any added
    with `pin()`.

    Parameters
    ----------
    w, h : float
        Block size.
    title : str, optional
        Text drawn inside the block.
    title_pos : str, optional
        "center" or "top".
    """

    def __init__(self, w: float, h: float, title: str = "", title_pos: str = "center", **kwargs) -> None:
        super().__init__(**kwargs)
        self.w, self.h = w, h
        self._box(w, h, BLOCK_STROKE, BLOCK_FILL, 0.1)
        if title:
            ty = h / 2 - 0.45 if title_pos == "top" else 0
            self.segments.append(SegmentText((w / 2, ty), title, align=("center", "center"), fontsize=13, color=INK))

    def pin(self, side: str, frac: float, label: str = "", name: str = "") -> "Block":
        """
        Adds an anchor (and optional inside label) at a fraction along one edge.

        Parameters
        ----------
        side : str
            "L", "R", "T" or "B".
        frac : float
            Position along the edge: 0 is the top (L/R) or left (T/B) end, 1 the other end.
        label : str, optional
            Small text drawn just inside the edge, e.g. "Address A".
        name : str, optional
            Anchor name; defaults to the label with spaces removed.

        Returns
        -------
        Block
            The same block, so calls can be chained before it is added.
        """
        w, h = self.w, self.h
        pos, align, inner = {
            "L": ((0, h / 2 - frac * h), ("left", "center"), (0.15, 0)),
            "R": ((w, h / 2 - frac * h), ("right", "center"), (-0.15, 0)),
            "T": ((frac * w, h / 2), ("center", "top"), (0, -0.15)),
            "B": ((frac * w, -h / 2), ("center", "bottom"), (0, 0.15)),
        }[side]
        self.anchors[name or label.replace(" ", "") or f"{side}{frac}"] = pos
        if label:
            self.segments.append(SegmentText((pos[0] + inner[0], pos[1] + inner[1]), label, align=align,
                                             fontsize=11, color=INK))
        return self


class Mux(_Fixed):
    """
    Narrow trapezoidal multiplexer with numbered inputs on the left and one output.

    Placed by its `in0` input. Anchors: `in0` .. `in{n-1}` (top to bottom), `out`, `sel`
    (bottom edge) and `top`.

    Parameters
    ----------
    n : int, optional
        Number of data inputs (2 or more).
    name : str, optional
        Name drawn above the mux, e.g. "MuxB".
    pitch : float, optional
        Vertical spacing between inputs.
    width : float, optional
        Width of the trapezoid.
    """

    def __init__(self, n: int = 2, name: str = "", pitch: float = 0.85, width: float = 0.65, **kwargs) -> None:
        super().__init__(**kwargs)
        if n < 2:
            raise ValueError("A multiplexer needs at least two inputs.")

        # --- Outline: tall left edge, shorter right edge, input 0 at the local origin -----
        span = pitch * (n - 1)
        top, bot = pitch * 0.5, -span - pitch * 0.5
        inset = 0.28
        self.segments.append(SegmentPoly([(0, top), (width, top - inset), (width, bot + inset), (0, bot)],
                                         color=MUX_STROKE, fill=MUX_FILL, lw=1.6))

        # --- Numbered inputs -------------------------------------------------------------
        for i in range(n):
            y = -i * pitch
            self.anchors[f"in{i}"] = (0, y)
            self.segments.append(SegmentText((0.08, y), str(i), align=("left", "center"),
                                             fontsize=10, font=MONO, color=MUX_INDEX))

        mid = -span / 2
        self.anchors.update(out=(width, mid), sel=(width / 2, bot + inset / 2), top=(width / 2, top - inset / 2))
        if name:
            self.segments.append(SegmentText((width / 2, top + 0.12), name, align=("center", "bottom"),
                                             fontsize=11, color=INK))
        self.params["drop"] = (width, mid)


class Alu(_Fixed):
    """
    Notched ALU shape with inputs `inA` (upper) and `inB` (lower) and output `out`.

    Placed by its left-middle point (the notch). Anchors: `inA`, `inB`, `out`, `N`, `S`.

    Parameters
    ----------
    name : str, optional
        Text drawn inside, e.g. "ALU" or "+".
    h : float, optional
        Overall height.
    w : float, optional
        Overall width.
    """

    def __init__(self, name: str = "ALU", h: float = 4.4, w: float = 1.7, **kwargs) -> None:
        super().__init__(**kwargs)
        t, notch = h / 2, h * 0.11
        slope = h * 0.3
        self.segments.append(SegmentPoly(
            [(0, t), (w, t - slope), (w, -t + slope), (0, -t), (0, -notch), (w * 0.25, 0), (0, notch)],
            color=BLOCK_STROKE, fill=BLOCK_FILL, lw=1.6))
        self.segments.append(SegmentText((w * 0.62, 0), name, align=("center", "center"), fontsize=13, color=INK))
        self.anchors.update(inA=(0, t * 0.55), inB=(0, -t * 0.55), out=(w, 0),
                            N=(w / 2, t - slope / 2), S=(w / 2, -t + slope / 2))
        self.params["drop"] = (w, 0)


class BusWidth(_Fixed):
    """
    Slash-and-number marker showing the width of a horizontal bus, placed on the wire.

    Parameters
    ----------
    n : int or str
        Bus width.
    """

    def __init__(self, n: int | str, **kwargs) -> None:
        super().__init__(**kwargs)
        self.segments.append(Segment([(-0.1, -0.22), (0.1, 0.22)], color=INK, lw=1.4))
        self.segments.append(SegmentText((0, 0.32), str(n), align=("center", "bottom"), fontsize=10,
                                         font=MONO, color=MUTED))
        self.params["drop"] = (0, 0)


# --- Wires and labels ----------------------------------------------------------------------

def wire() -> elm.Line:
    """
    Returns a plain wire segment in the ink colour.

    Returns
    -------
    schemdraw.elements.Line
        The unplaced line; chain `.at()`, `.to()`, `.right()` etc.
    """
    return elm.Line().color(INK)


def arrow(color: str = INK) -> elm.Arrow:
    """
    Returns a straight wire that ends in the house-style arrowhead.

    Parameters
    ----------
    color : str, optional
        Stroke colour.

    Returns
    -------
    schemdraw.elements.Arrow
        The unplaced arrow.
    """
    return elm.Arrow(arrowwidth=ARROW_W, arrowlength=ARROW_L).color(color)


def routed(shape: str, k: float = 1, color: str = INK, end_arrow: bool = True, lw: float = 1.6) -> elm.Wire:
    """
    Returns an orthogonally routed wire with an optional arrowhead at the destination.

    Parameters
    ----------
    shape : str
        schemdraw Wire shape: '-|' (across then up/down), '|-', 'n' and 'c' (U-shapes whose
        leg length is `k`), 'z' and 'N'.
    k : float, optional
        Leg length for 'n', 'c' and 'z'. Negative values flip the side.
    color : str, optional
        Stroke colour (ACCENT for an emphasized path).
    end_arrow : bool, optional
        Draw an arrowhead at the destination.
    lw : float, optional
        Stroke width (2.2 for an emphasized path).

    Returns
    -------
    schemdraw.elements.Wire
        The unplaced wire; finish with `.at(a).to(b)`.
    """
    w = elm.Wire(shape, k=k, arrow="->" if end_arrow else None).color(color).linewidth(lw)
    w.params["arrowwidth"], w.params["arrowlength"] = ARROW_W, ARROW_L
    return w


def path(points: list[tuple[float, float]], color: str = INK, end_arrow: bool = True, lw: float = 1.6) -> elm.Element:
    """
    Returns a polyline through explicit points, for routes the Wire shapes cannot express.

    Parameters
    ----------
    points : list of tuple of float
        Absolute points, start to end. Anchors such as `ra.E` can be used directly.
    color : str, optional
        Stroke colour.
    end_arrow : bool, optional
        Draw an arrowhead at the last point.
    lw : float, optional
        Stroke width.

    Returns
    -------
    schemdraw.elements.Element
        Element ready to add to the drawing.
    """
    e = _Fixed()
    e.segments.append(Segment([tuple(p) for p in points], color=color, lw=lw, arrow="->" if end_arrow else None,
                              arrowwidth=ARROW_W, arrowlength=ARROW_L))
    e.params["drop"] = (0, 0)
    # Points are absolute, so place the element at the origin
    return e.at((0, 0))


def hvh(start: tuple[float, float], end: tuple[float, float], x_turn: float | None = None,
        color: str = INK, end_arrow: bool = True, lw: float = 1.6) -> elm.Element:
    """
    Returns a right-angled across / up-or-down / across route, so the wire leaves and enters
    horizontally. (schemdraw's own 'z' shape draws its middle leg diagonally.)

    Parameters
    ----------
    start, end : tuple of float
        Absolute end points, typically anchors such as `mux.out` and `alu.inB`.
    x_turn : float, optional
        x position of the vertical leg; defaults to halfway between the end points.
    color : str, optional
        Stroke colour.
    end_arrow : bool, optional
        Draw an arrowhead at `end`.
    lw : float, optional
        Stroke width.

    Returns
    -------
    schemdraw.elements.Element
        Element ready to add to the drawing.
    """
    xt = (start[0] + end[0]) / 2 if x_turn is None else x_turn
    return path([start, (xt, start[1]), (xt, end[1]), end], color=color, end_arrow=end_arrow, lw=lw)


def dot(color: str = INK) -> elm.Dot:
    """
    Returns a small junction dot for wire fan-out.

    Parameters
    ----------
    color : str, optional
        Dot colour (match the wire).

    Returns
    -------
    schemdraw.elements.Dot
        The unplaced dot.
    """
    return elm.Dot(radius=0.09).color(color).fill(color)


def control(name: str, length: float = 0.45, direction: str = "down") -> elm.Line:
    """
    Returns a dashed orange control-signal stub labelled with the signal name.

    Parameters
    ----------
    name : str
        Control signal, e.g. "B_select".
    length : float, optional
        Stub length.
    direction : str, optional
        "down" (label below) or "up" (label above).

    Returns
    -------
    schemdraw.elements.Line
        The unplaced stub; place it with `.at(mux.sel)`.
    """
    line = elm.Line().color(CTRL).linestyle("--").linewidth(1.2)
    if direction == "down":
        return line.down(length).label(name, loc="end", fontsize=11, font=MONO, color=CTRL,
                                       halign="center", valign="top", ofst=0.1)
    return line.up(length).label(name, loc="end", fontsize=11, font=MONO, color=CTRL,
                                 halign="center", valign="bottom", ofst=0.1)


def text(label: str, size: float = 13, color: str = INK, mono: bool = False,
         halign: str = "center", valign: str = "center") -> elm.Label:
    """
    Returns a free-standing text label.

    Parameters
    ----------
    label : str
        Text to draw. Subscripts use schemdraw math syntax, e.g. "$t_0$".
    size : float, optional
        Font size in px.
    color : str, optional
        Text colour.
    mono : bool, optional
        Use the monospace stack (signal names, bit fields, addresses, IR fields).
    halign, valign : str, optional
        Alignment relative to the `.at()` point.

    Returns
    -------
    schemdraw.elements.Label
        The unplaced label.
    """
    return elm.Label().label(label, fontsize=size, color=color, font=MONO if mono else FONT,
                             halign=halign, valign=valign)


def band(x0: float, y0: float, x1: float, y1: float, fill: str = BAND) -> elm.Rect:
    """
    Returns a borderless background rectangle, e.g. for alternating pipeline stages.

    Parameters
    ----------
    x0, y0, x1, y1 : float
        Opposite corners in drawing units.
    fill : str, optional
        Fill colour.

    Returns
    -------
    schemdraw.elements.Rect
        The rectangle, drawn underneath everything else. Add bands first.
    """
    return elm.Rect((x0, y0), (x1, y1), fill=fill, lw=0).color(fill).zorder(0)


def separator(x: float, y0: float, y1: float) -> elm.Line:
    """
    Returns a vertical dashed separator between pipeline stages.

    Parameters
    ----------
    x : float
        Horizontal position.
    y0, y1 : float
        Vertical extent.

    Returns
    -------
    schemdraw.elements.Line
        The dashed line.
    """
    return elm.Line().at((x, y0)).to((x, y1)).color(SEPARATOR).linestyle("--").linewidth(1).zorder(0)


def guide(x: float, y0: float, y1: float) -> elm.Line:
    """
    Returns a vertical dotted time guide for timing diagrams (t0, t1 ...).

    Parameters
    ----------
    x : float
        Horizontal position.
    y0, y1 : float
        Vertical extent.

    Returns
    -------
    schemdraw.elements.Line
        The guide line.
    """
    return elm.Line().at((x, y0)).to((x, y1)).color(GUIDE).linestyle(":").linewidth(1).zorder(0)


# --- Saving and clean-up -------------------------------------------------------------------

def _local(tag: str) -> str:
    """
    Removes the namespace from an ElementTree tag.

    Parameters
    ----------
    tag : str
        Tag such as '{http://www.w3.org/2000/svg}text'.

    Returns
    -------
    str
        The local tag name.
    """
    return tag.rsplit("}", 1)[-1]


def save_figure(drawing: schemdraw.Drawing, path: str | Path, title: str,
                bold: set[str] | None = None, background: str = "#ffffff") -> Path:
    """
    Renders a drawing to SVG and rewrites it to match the hand-written figures.

    The clean-up adds a <title> and ARIA role, a white background, pixel dimensions equal to
    the viewBox, semibold weight on chosen labels and house colours on timing-diagram fills
    and hatching. It also removes duplicate <defs> and the invalid style values schemdraw emits.

    Parameters
    ----------
    drawing : schemdraw.Drawing
        Finished drawing (call inside the `with` block, after the last element).
    path : str or Path
        Output .svg path.
    title : str
        Figure title, e.g. "Figure 3 — Device registers (8-bit)".
    bold : set of str, optional
        Exact label strings to set in semibold (block, register and mux names).
    background : str, optional
        Background colour; "none" for transparent.

    Returns
    -------
    Path
        The written file.
    """
    ET.register_namespace("", SVG_NS)
    ET.register_namespace("xlink", "http://www.w3.org/1999/xlink")
    raw = drawing.get_imagedata("svg").decode("utf-8")

    # --- Fix style strings schemdraw emits --------------------------------------------------
    # A solid line is written as 'stroke-dasharray:-', which browsers reject
    raw = raw.replace("stroke-dasharray:-;", "")
    raw = raw.replace("stroke:black; stroke-width:.5", f"stroke:{SEPARATOR}; stroke-width:1")
    for old, new in TIMING_FILLS.items():
        raw = raw.replace(f"fill:{old}", f"fill:{new}")
    root = ET.fromstring(raw)

    # --- Size, title and background ---------------------------------------------------------
    vx, vy, vw, vh = (float(v) for v in root.get("viewBox").split())
    root.set("width", f"{vw:.0f}")
    root.set("height", f"{vh:.0f}")
    root.set("role", "img")
    root.set("aria-labelledby", "title")
    title_el = ET.Element(f"{{{SVG_NS}}}title", id="title")
    title_el.text = title
    root.insert(0, title_el)
    if background != "none":
        root.insert(1, ET.Element(f"{{{SVG_NS}}}rect", x=f"{vx}", y=f"{vy}", width=f"{vw}", height=f"{vh}",
                                  fill=background))

    # --- Keep one copy of each pattern and give hatching a light fill -------------------------
    seen: set[str] = set()
    for parent in list(root.iter()):
        for child in list(parent):
            if _local(child.tag) != "pattern":
                continue
            if child.get("id") in seen:
                parent.remove(child)
                continue
            seen.add(child.get("id"))
            child.insert(0, ET.Element(f"{{{SVG_NS}}}rect", width="4", height="4", fill=BLOCK_FILL))
    for parent in list(root.iter()):
        for child in list(parent):
            if _local(child.tag) == "defs" and len(child) == 0:
                parent.remove(child)

    # --- Text weight ------------------------------------------------------------------------
    for el in root.iter():
        if _local(el.tag) == "text" and "".join(el.itertext()).strip() in (bold or set()):
            el.set("font-weight", "600")

    out = Path(path)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(ET.tostring(root, encoding="unicode") + "\n", encoding="utf-8")
    return out
