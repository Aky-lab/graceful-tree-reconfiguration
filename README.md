# Reconfiguring gracefully labeled trees with a unit-edge exchange

[Manuscript (PDF)](paper.pdf) · [LaTeX source](paper.tex) · [Constructive verifier](verify.py) · [Changelog](CHANGELOG.md)

Every acyclic choice of one edge of each length above a cutoff extends to a graceful tree on the fixed ranks. All its completions are connected by moves that can replace the unit edge and at most one other edge while preserving the prescribed edges. The seven-vertex example shows why the second exchange can be needed when long edges are fixed.

## Reproduce

Build the note with pdfLaTeX and replay the exhaustive check with Python 3.8 or later, using only the standard library.

~~~sh
pdflatex -halt-on-error paper.tex
pdflatex -halt-on-error paper.tex
python verify.py 8
~~~

Each output row gives the maximum edge length, number of labeled trees, and total moves from the star to all targets. The last line is `8 4020 26286`. The verifier enumerates factorially many edge selections. Section 2 gives the proof for arbitrary order.
