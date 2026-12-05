# Haldia multi-index paper: IEEE version re-typeset in the LCZ-paper style

Content: Das, Prasad & Maravi, *Advanced Multi-Spectral Biophysical Index Analysis for Cross-Sensor Landsat
TM/ETM+/OLI-TIRS Monitoring of Urban-Environmental Landscape Transformation* (IEEE conference version).
Style: the Bhopal LCZ paper (Maravi, Prasad & Das).

| Path | What |
|---|---|
| `Haldia_MultiIndex_Paper_LCZ_style.docx` | Output: 13 pages, 25 editable equations, 3 figures, 15 references |
| `scripts/build_figures.py` | Reassembles Figs 1–3 from the original image tiles (layout unchanged) |
| `scripts/build_paper.py` | Writes the content into the LCZ document's own formatting |
| `source/` | The IEEE paper (content) and the LCZ paper (style reference); tile layout JSON |

Rebuild: `python3 scripts/build_figures.py && python3 scripts/build_paper.py`

## Changes (style only; the wording is unchanged)
- Single column A4 layout, Times New Roman, LCZ title, author-footnote, abstract, keyword, heading, caption and reference formats.
- Headings: Roman/capital IEEE headings changed to `1. Introduction`, `2.1. Study area` and so on.
- Equations: rebuilt from broken text and images as native Word equations, numbered (1)–(25). The VCI/TCI definition is kept unnumbered, as in the original.
- Citations: IEEE [n] changed to APA author–year, with an alphabetical APA reference list. Bibliographic details are exactly as given.
- Figures: the GCI map row (on the next page in the source) is restored as the last row of Fig. 1. In-text "Figure n" became "Fig. n".
- Removed: IEEE page-1 copyright line, "Dr." title, and an empty page left over from the PDF-to-Word conversion.

## Author checks (yellow in the docx)
1. Corresponding author not stated in the IEEE version: set to Bikash Das (first author). The e-mail prefix `ressch.` also needs confirming.
2. References. A web search shows these problems:
   - Wrong details: [7] SADA-Net (real: Wang et al. 2022, JSTARS); [10] all-sky GPP (closest match: Chen & Zhang 2024, JSTARS); [11] revisit-rate paper (real: Myers et al. 2021, maize yield); [12] TSAVI (real: Baret, Guyot & Major 1989).
   - Not found: [8], [9], [13], [14] and [15]. For [14], the AWEI source paper is Feyisa et al. 2014.
   - Found as cited: [3] and [6]. [2] matches journal, volume, pages and DOI, but its authors were not confirmed.
   - Not searched: [1] and [5] (well-known papers); [4] is the authors' own paper.
3. TSAVI symbols: Eq. 18 uses s and a, but the text defines a and b.
4. Incomplete sentence in §2.5: "The four-year temporal trajectory analysis for each index."
5. Duplicated ABEI–VARI sentence in the TSAVI part of the results.
6. ETM+ resolution is given as 15 m. That is the panchromatic band; the reflectance bands are 30 m.
7. Fig. 1: the TSAVI row is ordered 1991, 2001, 2021, 2011, and the 2021 GCI legend reads "CGI".
8. Fig. 2:
   - Its four analyses (UMAP, copula, cross-wavelet, mutual-information network) are not described in the Methods.
   - The panels contain impossible labels (years 2991 and 1907, VARI listed twice).
   - At 1024 × 653 px it is far below 300 dpi.
9. Resolution: all figure tiles are about 190 ppi at print size. Request the original exports at 300 dpi or more.
