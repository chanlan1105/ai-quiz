"""
Example: gate-level circuit (half adder) with labelled inputs and outputs.

schemdraw.logic gates are drawn in the ink colour with a white fill, scaled by 1.6, with 22 px
pin labels (A, B, S, C) so the names are in proportion to the gates. Inputs enter from the
left, outputs leave to the right, and fan-out points get a junction dot.
"""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "scripts"))
import figkit as fk  # noqa: E402

import schemdraw  # noqa: E402
import schemdraw.logic as logic  # noqa: E402

fk.setup()

LABEL = 22  # px; gate-level pin names read at ~40% of gate height, not the 13 px used in block diagrams

with schemdraw.Drawing(show=False) as d:
    # --- Gates --------------------------------------------------------------------------------
    xor = d.add(logic.Xor().scale(1.6).fill("#ffffff").at((4, 1.8)).anchor("in1"))
    gand = d.add(logic.And().scale(1.6).fill("#ffffff").at((4, -1.0)).anchor("in1"))

    # --- Inputs with fan-out to both gates ------------------------------------------------------
    a_y, b_y = xor.in1[1], xor.in2[1]
    d += fk.text("A", size=LABEL, mono=True, halign="right").at((0.3, a_y))
    d += fk.text("B", size=LABEL, mono=True, halign="right").at((0.3, b_y))
    d += fk.wire().at((0.5, a_y)).to(xor.in1)
    d += fk.wire().at((0.5, b_y)).to(xor.in2)
    for x_tap, y_tap, target in [(1.6, a_y, gand.in1), (2.6, b_y, gand.in2)]:
        d += fk.dot().at((x_tap, y_tap))
        d += fk.path([(x_tap, y_tap), (x_tap, target[1]), target], end_arrow=False)

    # --- Outputs ----------------------------------------------------------------------------------
    d += fk.arrow().at(xor.out).right(1.2)
    d += fk.text("S", size=LABEL, mono=True, halign="left").at((xor.out[0] + 1.35, xor.out[1]))
    d += fk.arrow().at(gand.out).right(1.2)
    d += fk.text("C", size=LABEL, mono=True, halign="left").at((gand.out[0] + 1.35, gand.out[1]))

    fk.save_figure(d, HERE / "logic_half_adder.svg", "Example — half adder")
