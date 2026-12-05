"""
Example: execute stage of a pipelined datapath with a forwarding path.

Shows registers, a 3-input mux, the ALU, a control signal, stage bands and one emphasized
(ACCENT) route. Run it from any directory; the SVG is written next to this file.
"""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "scripts"))
import figkit as fk  # noqa: E402

import schemdraw  # noqa: E402

fk.setup()

with schemdraw.Drawing(show=False) as d:
    # --- Stage bands and headings (added first so they sit underneath) ---------------------
    d += fk.band(0, -5.2, 5.0, 3.4)
    d += fk.band(13.4, -5.2, 18.0, 3.4)
    d += fk.separator(5.0, -5.2, 3.4)
    d += fk.separator(13.4, -5.2, 3.4)
    d += fk.text("STAGE 2", size=12, color=fk.SUBTLE).at((2.5, -5.7))
    d += fk.text("STAGE 3 · EXECUTE", size=12, color=fk.SUBTLE).at((9.2, -5.7))
    d += fk.text("STAGE 4", size=12, color=fk.SUBTLE).at((15.7, -5.7))

    # --- Register file and pipeline registers ----------------------------------------------
    rf = d.add(fk.Block(3.0, 5.0, "Register file").pin("R", 0.25, "Out A").pin("R", 0.75, "Out B").at((0.5, -0.5)))
    ra = d.add(fk.Register("RA").at((4.5, rf.OutA[1])))
    rb = d.add(fk.Register("RB").at((4.5, rf.OutB[1])))
    d += fk.arrow().at(rf.OutA).to(ra.W)
    d += fk.arrow().at(rf.OutB).to(rb.W)

    # --- Operand muxes, ALU and RZ ------------------------------------------------------------
    # Place each mux so the input it receives from a register lines up with that register
    mux_a = d.add(fk.Mux(2, name="MuxA").at((7.2, ra.E[1] + 0.85)))
    mux_b = d.add(fk.Mux(3, name="MuxB").at((7.2, rb.W[1])))
    alu = d.add(fk.Alu().at((9.6, -0.5)))
    rz = d.add(fk.Register("RZ").at((12.9, -0.5)))

    d += fk.arrow().at(ra.E).to(mux_a.in1)
    d += fk.arrow().at(rb.E).to(mux_b.in0)
    d += fk.text("Immediate", mono=True, halign="right").at((5.9, mux_b.in1[1]))
    d += fk.arrow().at((6.2, mux_b.in1[1])).to(mux_b.in1)
    # Right-angled routes so the wires enter the ALU horizontally
    d += fk.hvh(mux_a.out, alu.inA)
    d += fk.hvh(mux_b.out, alu.inB)
    d += fk.control("ALU_op", direction="up").at(alu.N)
    d += fk.arrow().at(alu.out).to(rz.W)
    d += fk.arrow().at(rz.E).right(3.0)
    d += fk.text("to Stage 4", halign="left").at((17.1, rz.E[1]))

    # --- Forwarding path from RZ (the one thing this figure is about) -----------------------
    tap = (14.6, rz.E[1])
    d += fk.dot(fk.ACCENT).at(tap)
    d += fk.path([tap, (14.6, 3.1), (6.6, 3.1), (6.6, mux_a.in0[1]), mux_a.in0], color=fk.ACCENT, lw=2.2)
    d += fk.path([tap, (14.6, -4.8), (6.6, -4.8), (6.6, mux_b.in2[1]), mux_b.in2], color=fk.ACCENT, lw=2.2)

    fk.save_figure(d, HERE / "datapath_slice.svg", "Example — forwarding hardware",
                   bold={"RA", "RB", "RZ", "ALU", "Register file", "MuxA", "MuxB"})
