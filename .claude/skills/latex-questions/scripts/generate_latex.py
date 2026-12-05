"""Convert generated MCQ JSON and long-answer Markdown files into LaTeX documents."""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import unicodedata
from dataclasses import dataclass
from pathlib import Path


# --- Unicode and LaTeX escaping tables ---------------------------------------------------

UNICODE_TO_LATEX: dict[str, str] = {
    "\u00a7": r"\S{}",          # §
    "\u00b1": r"\ensuremath{\pm}",
    "\u00b5": r"\ensuremath{\mu}",
    "\u03bc": r"\ensuremath{\mu}",
    "\u00b7": r"\ensuremath{\cdot}",
    "\u00d7": r"\ensuremath{\times}",
    "\u00b9": r"\textsuperscript{1}",
    "\u00b2": r"\textsuperscript{2}",
    "\u00b3": r"\textsuperscript{3}",
    "\u2070": r"\textsuperscript{0}",
    "\u207a": r"\textsuperscript{+}",
    "\u207b": r"\textsuperscript{-}",
    "\u207f": r"\textsuperscript{n}",
    "\u1d49": r"\textsuperscript{e}",
    "\u2080": r"\textsubscript{0}",
    "\u2081": r"\textsubscript{1}",
    "\u2082": r"\textsubscript{2}",
    "\u2083": r"\textsubscript{3}",
    "\u2084": r"\textsubscript{4}",
    "\u2013": "--",             # en dash
    "\u2014": "---",            # em dash
    "\u2026": r"\ldots{}",      # ellipsis
    "\u2018": "`",
    "\u2019": "'",
    "\u201c": "``",
    "\u201d": "''",
    "\u2190": r"\ensuremath{\leftarrow}",
    "\u2191": r"\ensuremath{\uparrow}",
    "\u2192": r"\ensuremath{\rightarrow}",
    "\u2193": r"\ensuremath{\downarrow}",
    "\u21d4": r"\ensuremath{\Leftrightarrow}",
    "\u2212": r"\ensuremath{-}",
    "\u2227": r"\ensuremath{\land}",
    "\u2228": r"\ensuremath{\lor}",
    "\u2248": r"\ensuremath{\approx}",
    "\u2260": r"\ensuremath{\neq}",
    "\u2264": r"\ensuremath{\leq}",
    "\u2265": r"\ensuremath{\geq}",
    "\u2295": r"\ensuremath{\oplus}",
    "\u2714": r"\ensuremath{\checkmark}",
    "\u2718": r"\ensuremath{\times}",
    "\u2500": "-",              # ─
    "\u2502": "|",              # │
    "\u2514": "`--",            # └
    "\u2518": "--'",            # ┘
}

# Replacements for characters that NFKD cannot fold to ASCII, used inside code listings.
CODE_ASCII_FALLBACK: dict[str, str] = {
    "─": "-", "│": "|", "└": "`", "┘": "'",   # box drawing
    "→": "->", "←": "<-", "↑": "^", "↓": "v",  # arrows
    "⇔": "<=>", "−": "-", "×": "x", "·": ".",
    "±": "+/-", "≤": "<=", "≥": ">=", "≠": "!=",
    "⊕": "(+)", "…": "...", "✔": "v", "✘": "x",
}

LATEX_SPECIAL_CHARS: dict[str, str] = {
    "\\": r"\textbackslash{}",
    "{": r"\{",
    "}": r"\}",
    "$": r"\$",
    "&": r"\&",
    "%": r"\%",
    "#": r"\#",
    "_": r"\_",
    "^": r"\textasciicircum{}",
    "~": r"\textasciitilde{}",
}


# --- Data structures ---------------------------------------------------------------------

@dataclass(frozen=True)
class DocumentConfig:
    """
    Configuration for generating LaTeX exam documents.

    Attributes
    ----------
    course_title : str
        Course code and/or title displayed in the top-left header.
    semester : str
        Semester label (e.g., ``Winter 2027``) displayed in the top-right header.
    output_dir : Path
        Target directory where ``.tex`` files and converted figures are written.
    """

    course_title: str
    semester: str
    output_dir: Path


# --- Text escaping and inline Markdown conversion ----------------------------------------

def escape_latex_plain(text: str) -> str:
    """
    Escapes special LaTeX characters and maps unsupported Unicode symbols in plain text.

    Parameters
    ----------
    text : str
        Raw plain-text string outside math or verbatim environments.

    Returns
    -------
    str
        LaTeX-safe string ready for compilation with ``pdflatex``.
    """
    out: list[str] = []
    i = 0
    while i < len(text):
        ch = text[i]
        i += 1
        # Combining overline (e.g. B followed by U+0304): emit the macro after escaping, not before
        if ch.isascii() and ch.isalnum() and i < len(text) and text[i] == "\u0304":
            out.append(rf"\ensuremath{{\overline{{{ch}}}}}")
            i += 1
            continue
        if ch in UNICODE_TO_LATEX:
            out.append(UNICODE_TO_LATEX[ch])
        elif ch in LATEX_SPECIAL_CHARS:
            out.append(LATEX_SPECIAL_CHARS[ch])
        else:
            out.append(ch)
    return "".join(out)


def escape_texttt_content(code: str) -> str:
    """
    Escapes characters inside an inline ``\\texttt{...}`` span.

    Parameters
    ----------
    code : str
        Raw inline code string extracted from backticks.

    Returns
    -------
    str
        Escaped string safe inside ``\\texttt{...}``.
    """
    # Map arrows and symbols inside code spans to math/ASCII equivalents
    code_unicode: dict[str, str] = {
        "\u2190": r"\ensuremath{\leftarrow}",
        "\u2192": r"\ensuremath{\rightarrow}",
        "\u2212": "-",
        "\u00d7": r"\ensuremath{\times}",
        "\u2265": r"\ensuremath{\geq}",
        "\u2264": r"\ensuremath{\leq}",
        "\u2295": r"\ensuremath{\oplus}",
        "\u2013": "--",
        "\u2014": "---",
    }
    out: list[str] = []
    for ch in code:
        if ch in code_unicode:
            out.append(code_unicode[ch])
        elif ch in UNICODE_TO_LATEX:
            out.append(UNICODE_TO_LATEX[ch])
        elif ch in LATEX_SPECIAL_CHARS:
            out.append(LATEX_SPECIAL_CHARS[ch])
        else:
            out.append(ch)
    return "".join(out)


def ascii_code_line(line: str) -> str:
    """
    Makes one line of a ``lstlisting`` block pure ASCII for ``pdflatex``.

    Parameters
    ----------
    line : str
        Raw line of code from a fenced Markdown block.

    Returns
    -------
    str
        Line with non-ASCII characters replaced by ASCII equivalents.
    """
    out: list[str] = []
    for ch in line:
        if ord(ch) < 128:
            out.append(ch)
        elif ch in CODE_ASCII_FALLBACK:
            out.append(CODE_ASCII_FALLBACK[ch])
        else:
            # NFKD turns e.g. subscript digits into plain digits; drop anything left over
            folded = unicodedata.normalize("NFKD", ch).encode("ascii", "ignore").decode()
            out.append(folded or "?")
    return "".join(out)


def latex_item(text: str) -> str:
    """
    Formats the text of an ``\\item`` so a leading ``[`` is not read as an optional label.

    Parameters
    ----------
    text : str
        Already-converted LaTeX for the item body.

    Returns
    -------
    str
        ``\\item`` command followed by the body, safe when the body starts with ``[``.
    """
    prefix = "{}" if text.startswith("[") else ""
    return rf"\item {prefix}{text}"


def convert_inline_markdown(text: str) -> str:
    """
    Converts inline Markdown formatting (code, math, bold, italic, links) to LaTeX.

    Parameters
    ----------
    text : str
        Single line or paragraph of Markdown text.

    Returns
    -------
    str
        Converted LaTeX string with math and inline code preserved.
    """
    # --- Tokenise protected spans (inline code and math) first -------------------------
    # Protecting `...` and $...$ prevents bold/italic/escaping rules from corrupting them.
    tokens: list[str] = []

    def _stash_code(match: re.Match[str]) -> str:
        idx = len(tokens)
        tokens.append(r"\texttt{" + escape_texttt_content(match.group(1)) + "}")
        return f"\x00TOK{idx}\x00"

    def _stash_math(match: re.Match[str]) -> str:
        idx = len(tokens)
        tokens.append(match.group(0))
        return f"\x00TOK{idx}\x00"

    stashed = re.sub(r"`([^`]+)`", _stash_code, text)
    stashed = re.sub(r"\$(?!\s)([^$\n]+?)(?<!\s)\$", _stash_math, stashed)

    # --- Convert Markdown links, bold, and italic --------------------------------------
    def _stash_link(match: re.Match[str]) -> str:
        label = escape_latex_plain(match.group(1))
        url = match.group(2)
        idx = len(tokens)
        if url.startswith(("http://", "https://")):
            tokens.append(rf"\href{{{url}}}{{{label}}}")
        else:
            tokens.append(label)
        return f"\x00TOK{idx}\x00"

    stashed = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", _stash_link, stashed)

    return _render_stashed_segments(stashed, tokens)


def _render_stashed_segments(stashed: str, tokens: list[str]) -> str:
    """
    Renders bold, italic, and plain text segments while resolving stashed tokens.

    Parameters
    ----------
    stashed : str
        Text containing ``\\x00TOK<n>\\x00`` placeholders.
    tokens : list[str]
        Stashed LaTeX replacements indexed by placeholder number.

    Returns
    -------
    str
        Rendered LaTeX string.
    """
    # Split around stashed tokens, bold, and italic markers to escape plain segments only
    pattern = re.compile(r"(\x00TOK\d+\x00|\*\*[^*]+\*\*|\*[^*]+\*)")
    parts: list[str] = []
    pos = 0
    for match in pattern.finditer(stashed):
        if match.start() > pos:
            parts.append(escape_latex_plain(stashed[pos:match.start()]))
        segment = match.group(0)
        if segment.startswith("\x00TOK"):
            idx = int(segment[4:-1])
            parts.append(tokens[idx])
        elif segment.startswith("**") and segment.endswith("**"):
            inner = _render_stashed_segments(segment[2:-2], tokens)
            parts.append(r"\textbf{" + inner + "}")
        elif segment.startswith("*") and segment.endswith("*"):
            inner = _render_stashed_segments(segment[1:-1], tokens)
            parts.append(r"\textit{" + inner + "}")
        pos = match.end()

    if pos < len(stashed):
        parts.append(escape_latex_plain(stashed[pos:]))

    return "".join(parts)


# --- Shared preamble builder -------------------------------------------------------------

def build_preamble(config: DocumentConfig, include_tables_and_code: bool = False) -> str:
    """
    Builds the shared LaTeX preamble with ``fancyhdr`` header and footer settings.

    Parameters
    ----------
    config : DocumentConfig
        Document metadata (course title and semester).
    include_tables_and_code : bool, optional
        Whether to load packages for tables, figures, and code listings, by default False.

    Returns
    -------
    str
        Complete LaTeX preamble ending at ``\\begin{document}``.
    """
    course_tex = escape_latex_plain(config.course_title)
    semester_tex = escape_latex_plain(config.semester)

    extra_packages = ""
    if include_tables_and_code:
        extra_packages = (
            "\\usepackage{booktabs}\n"
            "\\usepackage{array}\n"
            "\\usepackage{tabularx}\n"
            "\\usepackage{graphicx}\n"
            "\\usepackage{listings}\n"
            "\\usepackage{xcolor}\n"
            "\\lstset{\n"
            "    basicstyle=\\ttfamily\\small,\n"
            "    breaklines=true,\n"
            "    frame=single,\n"
            "    rulecolor=\\color{black!25},\n"
            "    backgroundcolor=\\color{black!3},\n"
            "    xleftmargin=0.5em,\n"
            "    xrightmargin=0.5em,\n"
            "    aboveskip=0.6em,\n"
            "    belowskip=0.6em\n"
            "}\n"
        )

    return (
        "\\documentclass[11pt,letterpaper]{article}\n"
        "\\usepackage[utf8]{inputenc}\n"
        "\\usepackage[T1]{fontenc}\n"
        "\\usepackage[margin=0.85in, headheight=14pt]{geometry}\n"
        "\\usepackage{amsmath, amssymb}\n"
        "\\usepackage{enumitem}\n"
        "\\usepackage{fancyhdr}\n"
        "\\usepackage{needspace}\n"
        "\\usepackage{parskip}\n"
        f"{extra_packages}"
        "\\usepackage[hidelinks]{hyperref}\n"
        "\n"
        "\\pagestyle{fancy}\n"
        "\\fancyhf{}\n"
        f"\\lhead{{{course_tex}}}\n"
        f"\\rhead{{{semester_tex}}}\n"
        "\\cfoot{\\thepage}\n"
        "\\renewcommand{\\headrulewidth}{0.4pt}\n"
        "\n"
        "\\begin{document}\n"
        "\\thispagestyle{fancy}\n"
    )


# --- MCQ generation ----------------------------------------------------------------------

def generate_mcq_latex(mcq_path: Path, config: DocumentConfig) -> Path:
    """
    Converts an MCQ ``questions.json`` file into a formatted LaTeX document.

    Parameters
    ----------
    mcq_path : Path
        Path to the JSON file containing MCQ objects.
    config : DocumentConfig
        Document metadata and output directory.

    Returns
    -------
    Path
        Path to the generated ``mcq.tex`` file.

    Raises
    ------
    FileNotFoundError
        If ``mcq_path`` does not exist.
    ValueError
        If the JSON structure is not a list of valid question objects.
    """
    if not mcq_path.exists():
        raise FileNotFoundError(f"MCQ JSON file not found: {mcq_path}")

    with mcq_path.open("r", encoding="utf-8") as handle:
        questions = json.load(handle)

    if not isinstance(questions, list):
        raise ValueError("MCQ JSON root must be a list of question objects.")

    # --- Build questions section -------------------------------------------------------
    lines: list[str] = [
        build_preamble(config, include_tables_and_code=False),
        r"\section{Multiple choice questions}",
        "",
    ]

    for idx, item in enumerate(questions, start=1):
        question_tex = convert_inline_markdown(str(item["question"]))
        answers = item["answers"]
        lines.append(r"\needspace{6\baselineskip}")
        lines.append(rf"\noindent\textbf{{Question {idx}:}} {question_tex}")
        lines.append(r"\begin{enumerate}[label=(\alph*), nosep, leftmargin=2em]")
        for ans in answers:
            lines.append("    " + latex_item(convert_inline_markdown(str(ans))))
        lines.append(r"\end{enumerate}")
        lines.append(r"\vspace{0.5em}")
        lines.append("")

    # --- Build solutions section on a separate page ------------------------------------
    lines.append(r"\newpage")
    lines.append(r"\section{Solutions}")
    lines.append("")

    for idx, item in enumerate(questions, start=1):
        question_tex = convert_inline_markdown(str(item["question"]))
        answers = item["answers"]
        correct_idx = int(item["correct"])
        if not 0 <= correct_idx < len(answers):
            raise ValueError(f"Question {idx} has out-of-range correct index {correct_idx}.")

        letter = chr(ord("a") + correct_idx)
        correct_tex = convert_inline_markdown(str(answers[correct_idx]))

        lines.append(r"\needspace{4\baselineskip}")
        lines.append(rf"\noindent\textbf{{Question {idx}:}} {question_tex}")
        lines.append("")
        lines.append(rf"\noindent({letter}) {correct_tex}")

        explanation = str(item.get("explanation", "")).strip()
        if explanation:
            lines.append("")
            lines.append(rf"\noindent {convert_inline_markdown(explanation)}")

        lines.append(r"\vspace{0.5em}")
        lines.append("")

    lines.append(r"\end{document}")
    lines.append("")

    config.output_dir.mkdir(parents=True, exist_ok=True)
    out_path = config.output_dir / "mcq.tex"
    out_path.write_text("\n".join(lines), encoding="utf-8")
    return out_path


# --- Long-answer Markdown to LaTeX conversion --------------------------------------------

def prepare_figure_asset(img_rel_path: str, source_dir: Path, tex_dir: Path) -> str | None:
    """
    Prepares an image figure for LaTeX inclusion by copying or converting SVGs to PDF.

    Parameters
    ----------
    img_rel_path : str
        Relative path to the image referenced in Markdown.
    source_dir : Path
        Directory containing the source Markdown file.
    tex_dir : Path
        Output ``tex/`` directory where the ``.tex`` file resides.

    Returns
    -------
    str | None
        Relative path from ``tex_dir`` to a LaTeX-compatible image, or ``None`` if unavailable.
    """
    src_path = (source_dir / img_rel_path).resolve()
    if not src_path.exists():
        return None

    figures_out = tex_dir / "figures"
    figures_out.mkdir(parents=True, exist_ok=True)

    # Non-SVG images (PDF, PNG, JPG) can be copied directly
    if src_path.suffix.lower() != ".svg":
        dest = figures_out / src_path.name
        shutil.copy2(src_path, dest)
        return f"figures/{src_path.name}"

    # Prefer an existing sibling PDF/PNG if already generated
    for ext in (".pdf", ".png"):
        sibling = src_path.with_suffix(ext)
        if sibling.exists():
            dest = figures_out / sibling.name
            shutil.copy2(sibling, dest)
            return f"figures/{sibling.name}"

    pdf_dest = figures_out / f"{src_path.stem}.pdf"

    # Reuse a PDF converted on an earlier run, as long as it is not older than the SVG source
    if pdf_dest.exists() and pdf_dest.stat().st_mtime >= src_path.stat().st_mtime:
        return f"figures/{pdf_dest.name}"

    # Try available CLI converters (Inkscape or rsvg-convert)
    inkscape = shutil.which("inkscape")
    if inkscape:
        result = subprocess.run(
            [inkscape, str(src_path), "--export-type=pdf", f"--export-filename={pdf_dest}"],
            capture_output=True,
            check=False,
        )
        if result.returncode == 0 and pdf_dest.exists():
            return f"figures/{pdf_dest.name}"

    rsvg = shutil.which("rsvg-convert")
    if rsvg:
        result = subprocess.run(
            [rsvg, "-f", "pdf", "-o", str(pdf_dest), str(src_path)],
            capture_output=True,
            check=False,
        )
        if result.returncode == 0 and pdf_dest.exists():
            return f"figures/{pdf_dest.name}"

    # No converter worked, so the caller will insert a placeholder box instead
    print(
        f"Warning: could not convert {src_path.name} to PDF (install Inkscape or rsvg-convert, "
        f"or place {src_path.stem}.pdf in {figures_out}). Using a placeholder.",
    )
    return None


def convert_markdown_table(table_lines: list[str]) -> list[str]:
    """
    Converts a Markdown pipe table into a LaTeX ``tabular`` block using ``booktabs``.

    Parameters
    ----------
    table_lines : list[str]
        Consecutive Markdown lines starting with ``|``.

    Returns
    -------
    list[str]
        LaTeX lines for the formatted table.
    """
    rows: list[list[str]] = []
    for raw_line in table_lines:
        stripped = raw_line.strip().strip("|")
        cells = [c.strip() for c in stripped.split("|")]
        # Skip the Markdown alignment separator row (e.g. |---|---|)
        if all(re.fullmatch(r":?-{2,}:?", c) for c in cells if c):
            continue
        rows.append(cells)

    if not rows:
        return []

    num_cols = max(len(r) for r in rows)
    col_widths = [
        max((len(r[c]) if c < len(r) else 0) for r in rows)
        for c in range(num_cols)
    ]
    use_tabularx = any(w > 24 for w in col_widths)
    col_spec = " ".join("X" if w > 24 else "l" for w in col_widths)
    env_name = "tabularx" if use_tabularx else "tabular"
    env_open = rf"\begin{{tabularx}}{{\linewidth}}{{{col_spec}}}" if use_tabularx else rf"\begin{{tabular}}{{{col_spec}}}"

    out: list[str] = [
        r"\begin{center}",
        r"\small",
        env_open,
        r"\toprule",
    ]
    for row_idx, row in enumerate(rows):
        padded = row + [""] * (num_cols - len(row))
        formatted_cells = [convert_inline_markdown(c) for c in padded]
        out.append(" & ".join(formatted_cells) + r" \\")
        if row_idx == 0:
            out.append(r"\midrule")

    out.extend([
        r"\bottomrule",
        rf"\end{{{env_name}}}",
        r"\end{center}",
    ])
    return out


def convert_markdown_body(
    md_text: str,
    source_dir: Path,
    tex_dir: Path,
    is_solutions: bool = False,
    page_break_per_question: bool = False,
) -> list[str]:
    """
    Converts a Markdown document body (questions or solutions) into LaTeX lines.

    Horizontal rules (``---``) are dropped; they are only used as separators between
    questions in these generated files.

    Parameters
    ----------
    md_text : str
        Full Markdown source text.
    source_dir : Path
        Directory containing the Markdown file (for resolving relative figure paths).
    tex_dir : Path
        Output ``tex/`` directory.
    is_solutions : bool, optional
        Whether this document is the solutions section, by default False.
    page_break_per_question : bool, optional
        Whether each ``## Question ...`` heading after the first starts on a new page, by default False.
        The first question follows any preceding intro text on the same page.

    Returns
    -------
    list[str]
        Converted LaTeX body lines.
    """
    raw_lines = md_text.splitlines()
    out: list[str] = []
    idx = 0
    in_itemize = False
    in_enumerate = False
    # The first question shares page 1 with the document intro, so only later questions break.
    question_seen = False

    def _close_lists() -> None:
        nonlocal in_itemize, in_enumerate
        if in_enumerate:
            out.append(r"\end{enumerate}")
            in_enumerate = False
        if in_itemize:
            out.append(r"\end{itemize}")
            in_itemize = False

    while idx < len(raw_lines):
        line = raw_lines[idx]
        stripped = line.strip()

        # --- Fenced code blocks --------------------------------------------------------
        if stripped.startswith("```"):
            _close_lists()
            code_lines: list[str] = []
            idx += 1
            while idx < len(raw_lines) and not raw_lines[idx].strip().startswith("```"):
                code_lines.append(raw_lines[idx])
                idx += 1
            out.append(r"\begin{lstlisting}")
            out.extend(ascii_code_line(code_line) for code_line in code_lines)
            out.append(r"\end{lstlisting}")
            idx += 1
            continue

        # --- Markdown tables -----------------------------------------------------------
        if stripped.startswith("|") and "|" in stripped[1:]:
            _close_lists()
            table_lines: list[str] = []
            while idx < len(raw_lines) and raw_lines[idx].strip().startswith("|"):
                table_lines.append(raw_lines[idx])
                idx += 1
            out.extend(convert_markdown_table(table_lines))
            continue

        # --- Headings ------------------------------------------------------------------
        if stripped.startswith("# "):
            _close_lists()
            title_text = convert_inline_markdown(stripped[2:].strip())
            section_title = "Solutions" if is_solutions else title_text
            out.append(rf"\section*{{{section_title}}}")
            idx += 1
            continue

        if stripped.startswith("## "):
            _close_lists()
            raw_heading = stripped[3:].strip()
            heading = convert_inline_markdown(raw_heading)
            if raw_heading.startswith("Question"):
                if page_break_per_question and question_seen:
                    out.append(r"\clearpage")
                question_seen = True
            out.append(r"\needspace{6\baselineskip}")
            out.append(rf"\subsection*{{{heading}}}")
            idx += 1
            continue

        if stripped.startswith("### "):
            _close_lists()
            heading = convert_inline_markdown(stripped[4:].strip())
            out.append(r"\needspace{4\baselineskip}")
            out.append(rf"\subsubsection*{{{heading}}}")
            idx += 1
            continue

        # --- Horizontal rules (dropped: no lines between questions) --------------------
        if re.fullmatch(r"-{3,}", stripped):
            _close_lists()
            idx += 1
            continue

        # --- Images and optional figure captions ---------------------------------------
        # Greedy alt text so captions containing brackets (e.g. A[7:0]) still match
        img_match = re.fullmatch(r"!\[(.*)\]\(([^)]+)\)", stripped)
        if img_match:
            _close_lists()
            alt_text, rel_path = img_match.group(1), img_match.group(2)
            asset_rel = prepare_figure_asset(rel_path, source_dir, tex_dir)

            # Check whether the next non-empty line is an italic caption (*Figure X — ...*)
            caption_text: str | None = None
            lookahead = idx + 1
            while lookahead < len(raw_lines) and not raw_lines[lookahead].strip():
                lookahead += 1
            if lookahead < len(raw_lines):
                cap_match = re.fullmatch(r"\*([^*]+)\*", raw_lines[lookahead].strip())
                if cap_match and cap_match.group(1).lower().startswith("figure"):
                    caption_text = convert_inline_markdown(cap_match.group(1))
                    idx = lookahead

            out.append(r"\begin{center}")
            if asset_rel is not None:
                out.append(rf"\includegraphics[width=0.9\linewidth]{{{asset_rel}}}")
            else:
                safe_alt = escape_latex_plain(alt_text or rel_path)
                out.append(rf"\fbox{{\parbox{{0.85\linewidth}}{{\small\textit{{[Figure: {safe_alt}]}}}}}}")
            if caption_text:
                out.append(rf"\par\smallskip\textit{{{caption_text}}}")
            out.append(r"\end{center}")
            idx += 1
            continue

        # --- Lists (bulleted and numbered sub-parts) -----------------------------------
        bullet_match = re.match(r"^\s*[\*\-]\s+(.*)$", line)
        if bullet_match:
            if in_enumerate:
                out.append(r"\end{enumerate}")
                in_enumerate = False
            if not in_itemize:
                out.append(r"\begin{itemize}[leftmargin=1.5em]")
                in_itemize = True
            out.append("    " + latex_item(convert_inline_markdown(bullet_match.group(1).strip())))
            idx += 1
            continue

        num_match = re.match(r"^\s*\d+\.\s+(.*)$", line)
        if num_match:
            if in_itemize:
                out.append(r"\end{itemize}")
                in_itemize = False
            if not in_enumerate:
                out.append(r"\begin{enumerate}[leftmargin=2em]")
                in_enumerate = True
            out.append("    " + latex_item(convert_inline_markdown(num_match.group(1).strip())))
            idx += 1
            continue

        # --- Blank lines and regular paragraphs ----------------------------------------
        if not stripped:
            _close_lists()
            out.append("")
            idx += 1
            continue

        _close_lists()
        out.append(convert_inline_markdown(stripped))
        idx += 1

    _close_lists()
    return out


def generate_long_answer_latex(
    questions_path: Path,
    solutions_path: Path | None,
    config: DocumentConfig,
) -> Path:
    """
    Converts long-answer Markdown questions and optional solutions into a LaTeX document.

    Parameters
    ----------
    questions_path : Path
        Path to ``questions.md``.
    solutions_path : Path | None
        Optional path to ``solutions.md``; when provided, appended after ``\\newpage``.
    config : DocumentConfig
        Document metadata and output directory.

    Returns
    -------
    Path
        Path to the generated ``long_answer.tex`` file.

    Raises
    ------
    FileNotFoundError
        If ``questions_path`` does not exist.
    """
    if not questions_path.exists():
        raise FileNotFoundError(f"Long-answer questions file not found: {questions_path}")

    config.output_dir.mkdir(parents=True, exist_ok=True)
    lines: list[str] = [build_preamble(config, include_tables_and_code=True)]

    q_text = questions_path.read_text(encoding="utf-8")
    lines.extend(
        convert_markdown_body(
            q_text,
            questions_path.parent,
            config.output_dir,
            is_solutions=False,
            page_break_per_question=True,
        )
    )

    if solutions_path is not None and solutions_path.exists():
        lines.append("")
        lines.append(r"\newpage")
        s_text = solutions_path.read_text(encoding="utf-8")
        lines.extend(convert_markdown_body(s_text, solutions_path.parent, config.output_dir, is_solutions=True))

    lines.append("")
    lines.append(r"\end{document}")
    lines.append("")

    out_path = config.output_dir / "long_answer.tex"
    out_path.write_text("\n".join(lines), encoding="utf-8")
    return out_path


# --- CLI entry point ---------------------------------------------------------------------

def main() -> None:
    """
    Parses CLI arguments and generates the requested LaTeX documents.
    """
    parser = argparse.ArgumentParser(description="Convert MCQ JSON and long-answer Markdown to LaTeX.")
    parser.add_argument("--course", required=True, help="Course title for top-left header.")
    parser.add_argument("--semester", required=True, help="Semester for top-right header (e.g., 'Winter 2027').")
    parser.add_argument("--output-dir", type=Path, default=Path("tex"), help="Output directory for .tex files (default: tex/).")
    parser.add_argument("--mcq", type=Path, default=None, help="Path to MCQ questions.json.")
    parser.add_argument("--long-questions", type=Path, default=None, help="Path to long-answer questions.md.")
    parser.add_argument("--long-solutions", type=Path, default=None, help="Path to long-answer solutions.md.")

    args = parser.parse_args()
    if args.mcq is None and args.long_questions is None:
        parser.error("Provide at least one of --mcq or --long-questions.")

    config = DocumentConfig(
        course_title=args.course,
        semester=args.semester,
        output_dir=args.output_dir,
    )

    if args.mcq is not None:
        mcq_tex = generate_mcq_latex(args.mcq, config)
        print(f"Generated {mcq_tex}")

    if args.long_questions is not None:
        long_tex = generate_long_answer_latex(args.long_questions, args.long_solutions, config)
        print(f"Generated {long_tex}")


if __name__ == "__main__":
    main()
