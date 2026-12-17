"""Make main-ieee.tex, an IEEE conference version of the paper, from main.tex.

main.tex stays the only source of the text: edit it, then run
    python3 paper/ieee.py && (cd paper && tectonic -X compile main-ieee.tex)
Only the frame changes (class, authors, keywords, acknowledgements, reference style).
Every replacement must match exactly once, so a change to main.tex that breaks one fails loudly.
"""
import re
from pathlib import Path

HERE = Path(__file__).parent
src = (HERE / "main.tex").read_text()


def once(text, old, new):
    assert text.count(old) == 1, f"expected one match for: {old[:60]!r}"
    return text.replace(old, new)


# Preamble: everything up to \begin{document} becomes the IEEE preamble.
body = src[src.index("\\begin{document}"):]
preamble = r"""% GENERATED from main.tex by ieee.py: do not edit; edit main.tex and rerun.
% IEEE conference version of the Twɛn paper (IEEEtran, conference mode).
\documentclass[conference]{IEEEtran}
\usepackage{fontspec}
\setmainfont{texgyretermes}[Extension=.otf, UprightFont=*-regular, BoldFont=*-bold, ItalicFont=*-italic, BoldItalicFont=*-bolditalic]
\newfontfamily\epsfont{LinLibertine_R}[Extension=.otf]
\usepackage{newunicodechar}
\newunicodechar{ɛ}{{\epsfont ɛ}}
\usepackage{graphicx}
\usepackage{booktabs}
\usepackage{amsmath}
\usepackage{xcolor}
\usepackage{array}
\usepackage{url}
\usepackage{cite}
\newcommand{\todo}[1]{\textcolor{red}{\textbf{[TODO: #1]}}}
\newcommand{\Description}[1]{}
\emergencystretch=1.5em
\tracinglostchars=2

"""

# Authors: six \author + \affiliation pairs become one IEEE author block.
names = re.findall(r"\\author\{([^}]*)\}\n\\affiliation\{[^\n]*\}\n", body)
assert len(names) == 6, names
body = re.sub(r"(\\author\{[^}]*\}\n\\affiliation\{[^\n]*\}\n)+", lambda m: (
    "\\author{\\IEEEauthorblockN{" + ", ".join(names) + "}\n"
    "\\IEEEauthorblockA{Nyansapo Systems, Ashesi University, Berekuso, Ghana}}\n"), body, count=1)
body = once(body, "\\renewcommand{\\shortauthors}{Boadi et al.}\n", "")

# Abstract and keywords go after \maketitle in IEEEtran; the ACM subject codes have no IEEE place.
abstract = re.search(r"\\begin\{abstract\}.*?\\end\{abstract\}\n", body, re.S).group(0)
body = once(body, abstract, "")
body = re.sub(r"\\ccsdesc\[\d+\]\{[^\n]*\}\n", "", body)
kw = re.search(r"\\keywords\{([^}]*)\}\n", body)
body = once(body, kw.group(0), "")
body = once(body, "\\maketitle\n", "\\maketitle\n\n" + abstract + "\n\\begin{IEEEkeywords}\n" + kw.group(1) + "\n\\end{IEEEkeywords}\n")

body = once(body, "\\begin{acks}", "\\section*{Acknowledgment}")
body = once(body, "\\end{acks}", "")
body = once(body, "\\bibliographystyle{ACM-Reference-Format}", "\\bibliographystyle{IEEEtran}")

(HERE / "main-ieee.tex").write_text(preamble + body)
print("wrote", HERE / "main-ieee.tex")
