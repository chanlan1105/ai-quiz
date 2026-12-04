"""
Example: two-terminal analog circuit (RC low-pass) using schemdraw's standard elements.

Standard elements already follow the ink colour set by `fk.setup()`; only labels need care.
"""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "scripts"))
import figkit as fk  # noqa: E402

import schemdraw  # noqa: E402
import schemdraw.elements as elm  # noqa: E402

fk.setup()

with schemdraw.Drawing(show=False) as d:
    # Label locations are relative to the element direction: for an upward element "top" is its left side
    src = d.add(elm.SourceV().up().label("$V_{in}$", loc="top"))
    d += elm.Resistor().right().label("R = 1 kΩ")
    d += fk.dot()
    d.push()
    d += elm.Capacitor().down().label("C = 100 nF", loc="bottom")
    d += elm.Line().left().to(src.start)
    d += elm.Ground().at(src.start)
    d.pop()
    d += elm.Line().right(1.5)
    d += elm.Dot(open=True).label("$V_{out}$", loc="right")

    fk.save_figure(d, HERE / "analog_rc.svg", "Example — RC low-pass filter")
