"""
Example: synchronous bus read as a timing diagram, with t0/t1/t2 guides.

Uses schemdraw's WaveJSON TimingDiagram. One wave character = one half clock period here, so
edges can fall on either clock edge. Character width = 2 * yheight * hscale drawing units.
"""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "scripts"))
import figkit as fk  # noqa: E402

import schemdraw  # noqa: E402
import schemdraw.logic as logic  # noqa: E402

fk.setup()

YHEIGHT, HSCALE, RISE = 0.7, 2.4, 0.2
CHAR = 2 * YHEIGHT * HSCALE     # width of one wave character

waves = {
    "signal": [
        {"name": "CLK", "wave": "0101"},
        {"name": "ADDR", "wave": "x3.x", "data": ["address"]},
        {"name": "DATA", "wave": "z.3z", "data": ["data"]},
    ],
    "config": {"hscale": HSCALE},
}

with schemdraw.Drawing(show=False) as d:
    td = d.add(logic.TimingDiagram(waves, yheight=YHEIGHT, ygap=0.6, risetime=RISE, grid=False,
                                   namecolor=fk.INK, fontsize=14, datafontsize=13))
    bottom = td.get_bbox(transform=True).ymin - 0.3

    # --- Time guides at the clock edges the question refers to ------------------------------
    # An edge starts at its character boundary and takes RISE to finish, so its middle is RISE / 2 later
    for i, x in enumerate([k * CHAR + RISE / 2 for k in (1, 2, 3)]):
        d += fk.guide(x, bottom, YHEIGHT + 0.35)
        d += fk.text(f"$t_{i}$", size=15).at((x, YHEIGHT + 0.65))

    fk.save_figure(d, HERE / "timing_bus_read.svg", "Example — synchronous bus read", bold={"CLK", "ADDR", "DATA"})
