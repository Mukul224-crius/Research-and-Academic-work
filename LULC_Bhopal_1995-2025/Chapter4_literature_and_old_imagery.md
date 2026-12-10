# Chapter 4 — LULC prediction (TerrSet LCM vs MOLUSCE): literature + older imagery sources

Compiled 10-12-2026 from web searches. **Status of every entry: found via search,
NOT yet checked against the full text.** Before citing: open the link, confirm
authors/year/volume/DOI, and confirm the quartile on scimagojr.com (quartiles
differ by subject category and year). Quartiles below are my best knowledge,
not verified in this session.

## A. Papers (India-focused LULC change + future simulation)

| # | Study area | Title / journal / year | Method | Publisher, likely quartile | Link |
|---|---|---|---|---|---|
| 1 | **Bhopal division** | "An integrated approach of machine learning methods coupled with cellular automation for monitoring and forecasting of land use and land cover", ScienceDirect pii S0140196324001733 (ISSN prefix = *Journal of Arid Environments*), 2024 | MLC & RF classification + LR-CA and ANN-CA; simulations 2028, 2040 | Elsevier, Q2 | https://www.sciencedirect.com/science/article/abs/pii/S0140196324001733 |
| 2 | **Bhopal city** | "Evaluating the relationship between Urban Heat Island and temporal change in land use, NDVI and NDBI: a case study of Bhopal city, India" — Singh et al., *Int. J. Environ. Sci. Technol.* (per search snippet) | Landsat 5/8 LULC 2008–2020 | Springer, Q2 | https://impact.ornl.gov/en/publications/evaluating-the-relationship-between-urban-heat-island-and-tempora/ |
| 3 | **Bhopal city** | "Longitudinal study of changes in ecosystem services in a city of lakes, Bhopal, India", *Energy, Ecology and Environment*, 2020 | Multi-date LULC → ecosystem services | Springer, Q2 | https://link.springer.com/article/10.1007/s40974-020-00199-7 |
| 4 | Delhi & environs | "Monitoring of land use land cover dynamics and prediction of urban growth using Land Change Modeler in Delhi and its environs, India", *Environmental Science and Pollution Research* 29:71534–71554, 2022, DOI 10.1007/s11356-022-20900-z | Landsat 1989–2020; **TerrSet LCM** (CA-Markov); 2030 | Springer, Q1 | https://link.springer.com/doi/10.1007/s11356-022-20900-z |
| 5 | Delhi megacity | "Future land use and land cover simulations with cellular automata-based artificial neural network: A case study over Delhi megacity (India)", *Heliyon*, 2024 | **MOLUSCE** CA-ANN; 2030 | Elsevier/Cell Press, Q1 (check current Web of Science status of Heliyon) | https://www.sciencedirect.com/science/article/pii/S2405844024106937 |
| 6 | Delhi | Asgher, Rahman et al., *Geology, Ecology, and Landscapes* 8(3), 2024 | Landsat 1991–2018; CA-ANN; 2030 | Taylor & Francis, Q2 (verify) | https://doaj.org/article/b4390b654e3e4d6682855023baec3929 |
| 7 | Kolkata metropolitan area | Mithun & Sahana, "Comparative framework for spatially explicit urban growth modeling…", *Geocarto International*, 2022 | Compares CA-Markov vs ANN-based models | Taylor & Francis, Q2 | https://doaj.org/article/606898b3ecf04e8dbdac5ecc51892b17 |
| 8 | Six cities (Mumbai, Ahmedabad, Bengaluru, Chennai, Delhi-NCR, Hyderabad) | "Urban growth analysis and prediction over six Indian cities and its association with pre-monsoon LST and rainfall", *Journal of Earth System Science*, 2026 | ANN-based CA-Markov in MOLUSCE; 2024, 2030; OA > 89 %, κ > 0.78 | Springer, Q2–Q3 | https://link.springer.com/article/10.1007/s12040-026-02896-z |
| 9 | Shillong | "Impact of Urbanization on Urban Heat Island Dynamics in Shillong City, India Using Google Earth Engine and CA-Markov Modeling", *Remote Sensing* 16(17):3212, 2024 | **TerrSet LCM**; 1993/2003/2013 → 2023 validation; 2030, 2050 | MDPI, Q1 | https://www.mdpi.com/2072-4292/16/17/3212 |
| 10 | Coastal Tamil Nadu | "Spatiotemporal assessment and simulation of land use and land cover dynamics in coastal Tamil Nadu using CA–ANN modelling…", *Results in Engineering*, 2025 | MOLUSCE CA-ANN; accuracy 88–92 % | Elsevier, Q1 | https://www.sciencedirect.com/science/article/pii/S2590123025038241 |
| 11 | Coastal region (confirm it is in India) | "Comprehensive modelling of coastal LULC dynamics and future changes using random forest, GEE, and MLP–Markov chain integration", *Scientific Reports*, 2026 | **RF classification + MLP-Markov** — closest to our RF workflow | Springer Nature, Q1 | https://www.nature.com/articles/s41598-026-60792-4 |

To check, not yet confirmed:
- A Bhopal city CA-ANN (MOLUSCE) paper, 2018–2022 maps, simulations 2024/2026, said to be
  in *J. Indian Soc. Remote Sens.* (Springer, Q2). Only seen on ResearchGate:
  https://www.researchgate.net/publication/397209741 — confirm journal before citing.
- Bharath, Vinay & Ramachandra (2016), Agent-based / CA-Markov modelling of Bhopal,
  *J. Settlements and Spatial Planning* — Bhopal-specific but probably **not** Q1–Q3; background only.

No study found that runs TerrSet and MOLUSCE side by side on Bhopal — this is the
research gap Chapter 4 can fill.

## B. Older, higher-resolution imagery for ROI / reference labelling (1995, 2005)

Use these **only to interpret and label** (ROIs, accuracy points). Keep the
classification itself on Landsat so all four years stay comparable.

### For 1995
| Source | Resolution | Years | Access |
|---|---|---|---|
| SPOT 1–4 (SPOT World Heritage) | 10 m pan, 20 m MS | 1986–2010 | Free, non-commercial, CNES: https://regards.cnes.fr/html/swh/Home-swh3.html |
| IRS-1C PAN / LISS-III | 5.8 m pan, 23.5 m MS | from 1996 (launched Dec 1995) | NRSC Bhoonidhi (mostly paid): https://bhoonidhi.nrsc.gov.in |
| KH-9 Hexagon (declassified) | ~0.6–1.2 m (high-res), 6–9 m (mapping) | 1971–1984 | USGS EarthExplorer; some free, others ~$30/frame |
| CORONA KH-4B (declassified) | ~1.8 m | 1967–1972 | USGS EarthExplorer |
| Survey of India toposheets | 1:50,000 | 1970s–2000s | Nakshe portal |

KH-9/CORONA are older than 1995: use them for the **stable-area** logic
(forest/fields present in 1970s and 2025 were very likely present in 1995).

### For 2005
| Source | Resolution | Years | Access |
|---|---|---|---|
| Google Earth Pro historical imagery | < 1 m | often 2003–2006 for Indian cities | free |
| SPOT 5 (SWH) | 2.5–5 m pan, 10 m MS | 2002–2015 | free, CNES SWH |
| Resourcesat-1 LISS-IV | 5.8 m | from 2003 | Bhoonidhi |
| Cartosat-1 | 2.5 m pan | from May 2005 | Bhoonidhi |
| Landsat 7 ETM+ (before June 2003) | 15 m pan | 1999–May 2003 | free, USGS; pan-sharpen for interpretation only |
| Bhuvan LULC 2005–06 | 1:50k / 1:250k | 2005–06 | bhuvan.nrsc.gov.in |
