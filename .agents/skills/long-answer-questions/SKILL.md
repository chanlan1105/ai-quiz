---
name: long-answer-questions
description: Write long-answer (multi-part, analysis-style) practice or exam questions with worked solutions from the course content of any undergraduate computer or electrical engineering course — circuits and electronics, signals and systems, physics and electromagnetics, digital logic and computer architecture, embedded systems, software and algorithms, networks, or engineering design. Covers choosing topics, building each question around one scenario, phrasing parts, not giving away answers or stating fundamentals students must know, deciding when a figure is warranted, marking open-ended design questions, and the questions.md / solutions.md format. Use when asked to create, extend, review or de-hint long-answer, short-answer-with-working, or problem-set questions from lecture notes, slides or textbook chapters.
---

# Long-answer questions from course content

The goal is questions that make a student **reason** about why a system behaves as it does: a circuit, a physical setup, a signal, a program, a protocol or a design. The student should not be able to answer by recalling a slide, and the stem must not do the reasoning for them. Each question is built around one concrete scenario, such as a circuit, a code fragment, a waveform, a field geometry, a data structure or a design brief. Its parts move from working something out, to explaining it, to changing it.

## 1. Workflow

1. **Read the source material in full.** Read every lecture, chapter or module in scope (convert PDFs first if needed). List the concepts, the worked examples, and the exact names, symbols, sign conventions and parameters the course uses: variable names, reference directions, units, signal names, register or API names, notation. Questions must use the course's vocabulary and conventions, not another textbook's. If past exams, assignments or tutorials are available, read them too, so the format, mark values and difficulty match what the course sets.
2. **Characterize the course.** Decide which kinds of reasoning it actually assesses (§2.1), since that shapes the scenarios and deliverables. Most courses mix two or three.
3. **Plan the set.** Unless the course's own exams suggest otherwise, aim for 6–8 questions of 14–18 marks each, each drawing on 1–3 lectures. Together they should cover the course roughly in proportion to its weight. Make a table: question, topic, lectures, central scenario, and the misconception or insight it targets.
4. **Design each question** around a scenario that has something non-obvious in it (§2). Write the parts (§3), apply the information rules (§4) and decide on figures (§5).
5. **Solve every part yourself before finalizing** and verify it (§7). If a part has two defensible answers, fix the wording or add a genuine assumption. Open-ended design parts are the exception: give them a rubric instead (§7).
6. **Write the solutions** in a separate file (§7).
7. **Run the review checklist** (§8) on every question, including the alt text, captions, titles and table of contents.

## 2. What makes a good scenario

### 2.1 Kinds of reasoning

| Course flavour | Typical deliverables | Good scenario material |
|---|---|---|
| **Analytical / physics-heavy** (EM, devices, signals, control) | Derivation, numerical result with units, sketch of a field or response, limiting-case argument | A geometry or system with one feature that breaks the textbook symmetry or regime |
| **Circuits and electronics** | Node voltages, operating point, transfer function, waveform sketch, component choice | A circuit where a device changes region, a load breaks an ideal assumption, or a component is missing |
| **Digital and computer systems** | Trace, timing or pipeline diagram, encoding, cycle count, hit rate | A datapath, code fragment or access pattern that hits a hazard, collision or edge case |
| **Software and algorithms** | Trace, complexity bound, invariant, failing input, corrected code, test case | Code or a data structure with a subtle bug, worst-case input or concurrency issue |
| **Engineering design** | Requirements, justified choice between options, trade-off analysis, risk or failure mode, test plan | A short brief with conflicting constraints (cost, power, safety, schedule, users) and no single right answer |

### 2.2 Patterns

Pick scenarios where the obvious answer is wrong, incomplete or depends on a detail:

| Pattern | Examples |
|---|---|
| **Can this system do X?** | Can the datapath in the figure execute each instruction in one pass? Can this op-amp stage drive an 8 Ω load? |
| **Find and explain the bug** | A polling loop that tests the wrong register. A binary search that loops forever on two elements. A shared counter that is updated without a lock. |
| **Trace, then change one thing** | Draw the pipeline diagram, then add a forwarding path. Find the step response of the RC circuit, then double C. |
| **Compute, then interpret** | Work out the cache hit rate, then explain the pattern. Compute the skin depth at 60 Hz and 1 GHz, then explain what it means for conductor design. |
| **Misconception probe** | A student adds the magnitudes of two phasor voltages. A student uses `BMI` for signed less-than. For which cases is this wrong, and why? |
| **What if we removed / rewired it?** | What happens if the flyback diode is removed? If the emitter resistor is shorted? If the `volatile` qualifier is dropped? |
| **Design change and its cost** | What would you add to support this, and what would it cost in cycle time, area, power, bandwidth or memory? |
| **Compare methods or policies** | LRU vs random replacement on a cyclic pattern. Quicksort vs mergesort on nearly sorted input. Stop-and-wait vs sliding window on a long link. |
| **Limits of a model** | When does the lumped-element model fail for this trace length? When does the small-signal model stop holding? Is floating-point addition associative? |
| **Limiting cases** | What does the filter do as ω → 0 and ω → ∞? What happens to the field as the gap shrinks to zero? |
| **Trade-off under constraints** | Choose between two sensor architectures for the given budget, power and accuracy targets, and justify the choice against each constraint. |

Good scenarios are small enough to work by hand. Choose concrete values that **exercise the interesting case**, for example operands that overflow, a bias point near saturation, addresses that collide in the cache, an input that triggers the worst case, a frequency near resonance, or a constraint that rules out the obvious design. Include one control case that behaves normally.

## 3. Structure and phrasing

### Shape of a question

- **4–5 lettered parts**, each worth 2–5 marks. Parts escalate: work out → explain why → modify or extend → predict a failure / generalize / weigh a trade-off.
- Later parts may build on the scenario of earlier ones, but must stay answerable by a student who got an earlier part wrong. If a later part needs an earlier numerical result, either give a value to use ("If you could not find R_th, use 2 kΩ"), or make it clear that marks follow from correct method applied to the student's own value. Never let a later part's wording reveal an earlier part's answer.
- Use numbered sub-parts (1., 2., 3.) only when one part has several distinct deliverables.
- Each part states its deliverable: a diagram, a derivation, a value with units, a sketch with labelled axes, an encoding, corrected code, a justified choice. Ask for the *kind* of answer, never its content.

### Phrasing rules

- Plain, direct sentences, with one task per sentence. Lead with a command verb: *Work out, Derive, Trace, Draw, Sketch, Give, Explain, Compare, Show, Identify, Estimate, Propose, Justify.*
- Prefer open questions to ones that presuppose the answer: "Could any forwarding path remove this stall? Explain." **not** "Explain why no forwarding path can remove this stall."
- "Explain" means *why*, so ask for the mechanism, not a restatement.
- State the scenario's specific facts once, at the top of the question, before part (a): parameters, initial conditions, component values, timings, inputs.
- State **assumptions** only where the course genuinely leaves a choice: ideal vs non-ideal components, initial state, rounding mode, steady state reached, which approximation applies. Where the course already fixes a convention, refer to it ("Use the sign convention from Lecture 3") rather than restating it.
- For numerical parts, state the units expected only where they are not obvious. Expect answers with units and a sensible number of significant figures.
- Marks go in italics at the end of the part: `*(4 marks)*`.
- Code appears as the student would see it on an exam: fenced with the course's language tag (`c`, `python`, `java`, `verilog`, `armasm`, …), and with no explanatory comments that give away its behaviour.
- Use the course's names and symbols for everything. Use Markdown tables for operand lists, parameters, component values, requirements and formats. Use LaTeX math (`$…$`) for equations in the stem only where the scenario itself needs one, for example a given input signal or a non-standard device law.

## 4. Don't give it away

The stem provides **mundane facts** a student would otherwise have to look up or memorize. It never provides **fundamental knowledge** the course expects them to know, and it never states a **conclusion** the student is meant to reach.

Where the line sits depends on the course. Maxwell's equations are fundamental in an EM course but could reasonably be given in a design course that only applies them. A datasheet value is always mundane. When unsure, check what the course's own exams or formula sheet provide.

### Provide (mundane, scenario-specific)

- Physical constants and material properties (ε_r, resistivity, mobility), unless the course requires memorizing them
- Component values, device parameters (β, V_T, V_th, k′), datasheet figures
- Memory-mapped addresses, bit positions, register layouts, field sizes of a non-standard format
- Signatures of library functions or APIs that are not themselves taught
- Parameter values: delays, sizes, frequencies, input values, ASCII codes, link rates
- Requirements, constraints and stakeholder needs in a design brief
- The specific circuit, geometry, datapath or wiring under discussion (as a figure)
- Genuine assumptions (see §3)

### Don't provide (fundamental: the student must know it)

- **Governing equations and laws the course teaches**: Gauss's law, KCL with the course's sign convention, the MOSFET saturation equation, the convolution sum, flag equations, hit-rate formulas
- **Standard results**: the time constant of an RC circuit, the gain of an inverting amplifier, the complexity of a standard algorithm, the Nyquist rate
- **Device, protocol and language behaviour**: "the diode is off when reverse biased", "reading DATA clears the status flag", "the receiver discards out-of-order segments", "`malloc` does not zero memory"
- **Derivable structure**: address-field splits when the cache parameters are given, the order of a system from its circuit, the recurrence for a given recursive function
- **Standard conventions and methods**: which method to use (superposition, Thévenin, the master theorem), what is saved on an interrupt. Refer to "the course's conventions" instead.
- **Capability facts the question is testing**: "the register file has two read ports" in a question about which instructions fit, or "the op-amp output saturates at ±12 V" in a question about clipping. (Give the supply rails and let the student reason about it.)

### Don't presuppose (stating the conclusion)

| Gives it away | Better |
|---|---|
| "Explain why the transistor **is** in saturation." | "In which region is the transistor operating? Justify your answer." |
| "`I3` still stalls even though a forwarding path exists. Explain…" | "Explain any stall that remains." |
| "The result would be **wrong**, not just late. Explain why." | "What value would `I2` use, and why?" |
| "In two of the cases, the student's method gives the wrong answer." | "A student adds the phasor magnitudes. For which cases is this wrong, and why?" |
| "Explain why this algorithm degrades to O(n²) on sorted input." | "How does the running time behave on sorted input? Explain." |
| "Explain why LRU is the worst possible policy here." | "Explain how well LRU suits this access pattern." |
| "Show that the field inside the conductor is zero." | Acceptable *only* when the derivation itself is the skill being tested. Otherwise: "Find the field inside the conductor." |
| "Identify the **four** failure modes." | "Identify the failure modes of this design." (Put the expected count in the marking scheme.) |
| "Explain why Option B is better for this client." | "Recommend one option for this client and justify it against each requirement." |
| "(Hint: consider what happens at resonance…)" | Delete it. |

"Show that X = …" questions give the answer away by design. Use them only when the derivation is the deliverable and students need the result for a later part. Even then, prefer "Find X" with a fallback value in the later part.

Also check the places hints hide:
- **Titles**: "When adding 1 stops working", "The missing flyback diode" or "lost keystrokes" give the answer away. Use the topic, such as "Floating-point addition and rounding" or "Inductive load switching".
- **Topic or keyword lines** under a heading ("load-use hazard", "Miller effect") name the concept being tested. Leave them out. The lecture numbers in the overview table are enough.
- **Figure annotations, captions and alt text** (§5).
- **Parameter lists** that only make sense for one answer path, such as giving only the values needed for one method.
- **Sub-part ordering** that walks the student through the reasoning step by step. Combine steps where the sequencing itself is the skill being tested.

**Self-test for every sentence:** *Could a student who has not learned this concept answer the part from this sentence alone? Does the sentence state something the student is meant to work out?* If either answer is yes, cut or rephrase it.

## 5. When to include a figure

**Include a figure when:**
- The question is about **reading a structure**: a circuit, a geometry, datapath wiring, a register layout, a state machine, a system block diagram, a data structure.
- The question gives **measured or plotted data** to interpret, such as a Bode plot, an I–V curve, a scope capture or a profiling chart.
- Relationships are **spatial or temporal** and would take a paragraph to describe, such as a charge configuration, a keystroke timeline or a bus cycle.
- Describing it in text would itself leak hints (a sentence explaining the wiring tends to explain its consequences).
- Several parts refer to the same structure.

**Don't include a figure when:**
- It would just restate a table (operand lists, parameters, requirements). Use a Markdown table.
- The question is a pure computation from given numbers.
- The figure would **be the answer**: the response the student must sketch, the forwarding path they must add, the field lines they must draw, the FSM they must design.
- It only decorates.

**Number figures in order** (`Figure 3 — Amplifier stage`) and refer to them by number in the stem.

**Producing figures:** generate figures from code so they can be edited, and save them as SVG in `figures/` with the generator scripts in `figures/src/`. Use the `schemdraw-figures` skill for circuits, gate logic, datapaths, block diagrams and timing diagrams. Use matplotlib for plots of data or responses (following the `dataviz` skill), and Graphviz or similar for state machines, graphs and trees. Match the styling across all figures in one set.

### What a figure contains

The figure provides facts a student would otherwise have to look up (component values, wiring, dimensions, addresses, bit positions, which signal feeds which input). It must **not** do the reasoning for them.

**Include:**
- The components the question refers to, and enough of their surroundings to trace a path.
- Names and symbols exactly as the course uses them.
- Values, reference directions and polarities the course would mark on a diagram, axis labels and units, mux input numbers, bus widths, time markers.

**Leave out** (students are expected to know these, or would be handed the answer):
- Equations, operating regions, or logic for outputs.
- Derived quantities (a node voltage, a time constant, a corner frequency) the student is asked to find.
- Timing budgets or constraints marked on a waveform.
- Captions that describe behaviour ("diode conducts", "slave drives data", "virtual ground", "return address").
- Capacity or limit notes that the question tests.
- Anything the question asks the student to add, find or draw.
- Explanatory subtitles under headings.

Alt text and captions follow the same rule: describe what is drawn, never why it matters.

## 6. File format

`questions.md`:

```markdown
# <COURSE> — Long-Answer Practice Questions

These questions are based on Lectures A–B. Each one gives you a figure or a scenario and asks you to reason about **why** the system behaves as it does. Where a question states an assumption, use it, even if another textbook uses a different convention.

Worked solutions are in [solutions.md](solutions.md).

| # | Topic | Lectures | Marks |
|---|---|---|---|
| 1 | <neutral topic title> | 2–3 | 16 |

---

## Question 1 — <Neutral topic title> (16 marks)

<Scenario: one or two short paragraphs with the specific facts and any genuine assumptions.>

![<What is drawn, no conclusions.>](figures/fig1-name.svg)

*Figure 1 — <Caption>*

**(a)** <Task.> *(4 marks)*

**(b)** <Task.> *(4 marks)*
  1. <Sub-task.>
  2. <Sub-task.>

---
```

Use whatever unit the course is organized by (lectures, chapters, modules, weeks) in the intro and the overview table. `solutions.md` mirrors the structure (§7).

## 7. Solutions

- Use the same question numbers and titles. Put each part's **result in its heading**: `### (b) Direct-mapped hit rate: 0 / 128 = **0 %**`, `### (c) τ = 4.7 ms; v_C(10 ms) = **4.4 V**`, `### (d) Recommend Option B`.
- Show the working: derivations step by step, tables for traces and register transfers, pipeline or timing diagrams as Markdown tables, sketches described with their key features (intercepts, asymptotes, slopes, break points).
- Explain *why* in a short paragraph after the working. That paragraph is what the question was really asking for.
- Cite where the fact comes from (`(Lecture 7, slide 13)`, `(Ch. 4, eq. 4.12)`). Where the solution goes beyond the course material, flag it with a **Note**.
- **Verify** every closed-form or numerical answer, and say how it was checked:
  - numerical results: a short script (Python with NumPy/SymPy)
  - circuits: a SPICE or circuit simulation
  - code: run it, including the failing input and the control case
  - digital and architecture: a simulator or a hand trace checked by script
  - physics: dimensional analysis, limiting cases and an order-of-magnitude check
- **Open-ended and design parts** have no single answer. Give a model answer, then a short rubric listing what earns the marks (for example: "names a constraint the choice violates, 1 mark; quantifies the trade-off, 2 marks; justification is consistent with the stated requirements, 1 mark"), and note other answers that would get full marks.
- The marking expectations that the stem deliberately leaves out ("two reasons", "four failure modes", "must mention the units") belong here.

## 8. Review checklist

For each question:
- [ ] The scenario contains an interesting case and a control case; values are chosen deliberately.
- [ ] Every part has one clear deliverable and a mark value; the parts total the question marks.
- [ ] No sentence states an equation, law, standard result, convention or behaviour the course expects students to know.
- [ ] No sentence presupposes a conclusion (whether something works, which region it is in, how many there are, which option is best).
- [ ] No hints, parenthetical nudges, "your answer should…", keyword lines or answer-revealing titles.
- [ ] Code has no comments that explain its behaviour.
- [ ] Figures, captions and alt text show structure and given data only, and nothing the student is asked to produce.
- [ ] Facts that are given are mundane and scenario-specific (values, constants, layouts, requirements).
- [ ] Each part is answerable from the stem plus course knowledge, even if an earlier part was answered wrongly.
- [ ] The solution exists, numbers are verified (and the method is stated), and the wording admits exactly one defensible answer, or the part is open-ended and has a rubric.
- [ ] Names, symbols, units and sign conventions match the course.
