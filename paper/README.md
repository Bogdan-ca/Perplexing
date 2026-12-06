# Paper draft

IEEE conference template (`IEEEtran`), set in one column (`onecolumn` option in `main.tex`).

## Build

Overleaf: upload this folder (`main.tex`, `refs.bib`, `sections/`), set `main.tex` as the main document, compiler pdfLaTeX. `IEEEtran.cls` and `IEEEtran.bst` ship with Overleaf.

Locally: `latexmk -pdf main.tex`.

## Open items

- `\todo{...}` marks anything not yet known: results, participant count, hardware details, blockchain details, missing bibliography fields.
- `\citeneeded` marks a claim whose source is not in `docs/research_notes/`.

List them all:

```sh
grep -n -o -E '\\todo\{[^}]*\}|\\citeneeded' main.tex refs.bib sections/*.tex
```

## Rules

- No result number without a recording from the real band behind it.
- Figures go in `figures/`. A figure environment with a commented `\includegraphics` line is waiting for its file: put the file in `figures/`, uncomment the line and delete the placeholder box.
- Every citation must exist in `docs/research_notes/` (or the two report files), with its link.
