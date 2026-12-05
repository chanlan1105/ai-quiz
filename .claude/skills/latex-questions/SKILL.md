---
name: "latex-questions"
description: "Converts generated MCQs (questions.json) and long-answer questions (questions.md, solutions.md) into formatted LaTeX documents and PDFs under tex/. Use on invocation only."
---

# LaTeX Export for MCQs and Long-Answer Questions

Convert generated multiple-choice questions (`questions.json`) and long-answer questions (`questions.md`, `solutions.md`) into two separate, print-ready LaTeX documents and PDFs under `tex/`.

## 1. Gather required inputs

Before generating, confirm:
1. **Course title** for the top-left header (e.g., `ECSE 324: Computer Organization`).
2. **Semester** for the top-right header (e.g., `Winter 2027`, `Fall 2026`).
3. **Input paths**:
   - MCQ JSON file (e.g., `out/<course>/mcq/questions.json`)
   - Long-answer Markdown files (e.g., `out/<course>/long_answer/questions.md` and `solutions.md`)
4. **Output directory**: defaults to `<course_dir>/tex/` (or `tex/` at the workspace root when no course folder is used).

## 2. Generate the `.tex` files

Run the bundled converter script from the workspace root:

```powershell
python .agents/skills/latex-questions/scripts/generate_latex.py `
    --course "<Course Title>" `
    --semester "<Semester>" `
    --output-dir "<output_dir>/tex" `
    --mcq "<path/to/questions.json>" `
    --long-questions "<path/to/questions.md>" `
    --long-solutions "<path/to/solutions.md>"
```

You may pass `--mcq` alone, `--long-questions` (with optional `--long-solutions`) alone, or both together.

### Document structure

Both documents use `fancyhdr` with the course title on the left (`\lhead`), the semester on the right (`\rhead`), and the page number centred at the bottom (`\cfoot{\thepage}`).

- **MCQs (`tex/mcq.tex` -> `tex/mcq.pdf`)**:
  - Starts with `\section{Multiple choice questions}`.
  - Each question is formatted as `\textbf{Question X:} Question text` followed by `(a)`, `(b)`, ... choices.
  - Solutions begin on a new page at the very end (`\newpage \section{Solutions}`), showing `\textbf{Question X:} Question text`, `(c) This is the correct answer`, and the explanation (if present).
- **Long-answer questions (`tex/long_answer.tex` -> `tex/long_answer.pdf`)**:
  - Separate document formatted with `booktabs`/`tabularx` tables, `listings` code blocks, math, and figures.
  - Each question (`## Question N ...`) starts on its own page (`\clearpage` before its heading), except the first, which shares page 1 with the intro and summary table.
  - No horizontal rules are drawn; the `---` separators in `questions.md` are dropped.
  - Solutions (when `--long-solutions` is provided) are appended on a new page at the very end. They are not split per question and keep the same heading flow, with horizontal rules also dropped.

### Figures

`pdflatex` cannot embed `.svg` files directly. `generate_latex.py` automatically:
- Copies `.pdf`/`.png`/`.jpg` figures (or sibling `.pdf`/`.png` files next to an `.svg`) into `tex/figures/`.
- Converts `.svg` figures to `.pdf` if `inkscape` or `rsvg-convert` is on `PATH`.
- Falls back to a framed `[Figure: ...]` placeholder box if no SVG converter is available, so the document still compiles cleanly.

## 3. Compile to PDF

Run `pdflatex` twice inside `tex/` so page numbers and cross-references settle:

```powershell
pdflatex -interaction=nonstopmode -output-directory="<output_dir>/tex" "<output_dir>/tex/mcq.tex"
pdflatex -interaction=nonstopmode -output-directory="<output_dir>/tex" "<output_dir>/tex/mcq.tex"
pdflatex -interaction=nonstopmode -output-directory="<output_dir>/tex" "<output_dir>/tex/long_answer.tex"
pdflatex -interaction=nonstopmode -output-directory="<output_dir>/tex" "<output_dir>/tex/long_answer.tex"
```

Note: On Windows, MiKTeX may require running outside the terminal sandbox (`BypassSandbox: true`) to access its registry/package database.
