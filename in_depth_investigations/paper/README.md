# Paper draft

`draft.tex` is a complete PRX-style manuscript draft built from the exact
finite-size investigations in this repository. It deliberately labels the
current evidence as a mechanism study rather than claiming scalability,
break-even error correction, or quantum advantage.

## Compile

From this directory, use a TeX distribution with RevTeX 4.2:

```powershell
pdflatex draft.tex
bibtex draft
pdflatex draft.tex
pdflatex draft.tex
```

The bibliography is read from `../literature/references.bib`; figures are
read directly from the experiment directories. A TeX engine is not bundled in
the current workspace, so the source is checked here but the PDF must be
compiled in a TeX-enabled environment.

Run the local structural check with:

```powershell
python validate_source.py
```

It validates citation keys, labels and references, figure paths, environment
nesting, and a simple brace balance. It does not replace compilation.

## Before submission

- Replace the author, affiliation, acknowledgments, and remaining red `TODO`
  placeholders.
- Rerun all experiments from a clean environment and freeze dependencies.
- Replace ideal feedback with a device-level error and latency model.
- Add scaling in both qubit number and stored-memory number.
- Reassess the target journal after the adversarial review gates in
  `../reviews/RED_TEAM_REVIEW.md` are satisfied.
