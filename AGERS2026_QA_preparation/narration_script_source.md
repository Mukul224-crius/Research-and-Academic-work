# AGERS 2026 (Paper ID 1571358824) - narration script

## Slide 1: Title (~44 s)

Good day, everyone. Welcome to this presentation for the 2026 IEEE Asia-Pacific Conference on Geosciences, Electronics and Remote Sensing Technology, AGERS 2026.
Our paper is titled: Machine Learning-Based Urban Morphological Signature Mapping Using Open Building Footprints and UMAP Clustering: A Grid-Based Assessment in Bhopal City.
I am Mukul Maravi, presenting this work together with Doctor Janki Prasad and Bikash Das, from the Department of Geography, Faculty of Earth Science, at Indira Gandhi National Tribal University, Amarkantak, in Madhya Pradesh, India.

## Slide 2: Introduction (~67 s)

Let me begin with why this study is needed.
Across developing-country cities, rapid and often unplanned urban expansion has outpaced conventional planning tools.
Land use and land cover classification captures coarse functional categories, but not physical morphology: building density, footprint size, and how these vary across space.
India's urban population is projected to rise from 31.8 percent in 2011 to 38.2 percent by 2036, with growth concentrated in understudied Tier-Two and Tier-Three cities.
Bhopal, the capital of Madhya Pradesh, combines a dense historic core with rapidly expanding peri-urban fringes, yet it lacks a quantitative, grid-based characterisation of its morphological heterogeneity.
Our objective was to build a replicable, low-cost, machine-learning framework that uses only open building-footprint and settlement data to map and validate urban morphological signatures.

## Slide 3: Study area and data (~59 s)

Our study area is the Bhopal Municipal Corporation, covering about 411 square kilometres.
Over it, we laid a one kilometre by one kilometre analytical grid, in UTM Zone 43 North, giving 495 grid cells in total.
Our main data source is Google Research's Open Building Footprints, version three: 143,864 building polygons, acquired through Google Earth Engine.
As a complementary layer, we used the ten-metre World Settlement Footprint 2015, from DLR.
Four hundred and twenty-three of the 495 cells, or 85.5 percent, contain buildings. The remaining 72 boundary-margin cells were zero-filled, treated as the minimum rather than discarded.
Buildings crossing a cell boundary are counted in every cell they touch.

## Slide 4: Methodology pipeline (~62 s)

This flow chart summarises our methodology in three stages.
The first stage is data and feature engineering. We acquired the footprint data, integrated it with the one-kilometre grid, and derived indicators for each cell: building count and density, the mean, maximum and standard deviation of footprint area, and a composite urban morphology index. Five indicators were then standardised as z-scores across all 495 cells.
The second stage is dimensionality reduction and clustering. UMAP projects the five indicators into a two-dimensional embedding, with fifteen neighbours and a minimum distance of zero point one. K-Means, with k equal to six, is then applied to this embedding.
The third stage is validation. We test cluster-internal validity and stability, and spatial autocorrelation with Moran's I and LISA.
The output is six validated urban morphological signatures.

## Slide 5: Six urban morphological signatures (~69 s)

Now to the results. Clustering the UMAP embedding delineates six interpretable morphological signatures.
The first is Open Land and Water, with 73 cells, where building count and density are near zero.
The second is Sparse Peri-Urban, with 85 cells, showing low building counts and small footprints.
Third, Low-Density Residential, with 70 cells, has moderate footprints but low density.
Fourth, Medium-Density Residential, with 62 cells, is intermediate on all indicators.
Fifth, the Urban Core, or High-Intensity Built-Up class, with 72 cells, has the highest mean building count, about 962 buildings per cell, and the highest density, 0.32.
And sixth, the Compact Urban Fabric, with 133 cells, has the largest mean footprint, 417 square metres, and the most variable footprint size, with a standard deviation of 736 square metres. These are large institutional and commercial structures.

## Slide 6: Cluster validity assessment (~78 s)

How robust are these clusters? We computed silhouette and Davies-Bouldin scores in two feature spaces.
In the UMAP embedding, across all 495 cells, the silhouette is 0.567 and the Davies-Bouldin index is 0.554.
In the original five-indicator space, however, the silhouette drops to 0.229, and the Davies-Bouldin index rises to 1.090. We report this openly as a limitation.
A scan of k from two to ten shows that six is not the silhouette-maximising solution. Several other values score higher, including nine and ten, at 0.598 and 0.592. Six was chosen for interpretability, not statistical optimality.
Across ten random seeds and nine UMAP settings, the mean adjusted Rand index is about 0.78 to 0.79: moderate-to-high, but imperfect, agreement.
Plain K-Means without UMAP agrees only weakly with our clustering, with an adjusted Rand index of 0.29, so UMAP materially reshapes the partition.

## Slide 7: Results statistical dashboard (~48 s)

This dashboard brings the results together.
At the top left, the violin plots show the clustering stability, across seeds and UMAP settings. Both sit around 0.8, well above the dashed line for the raw-space K-Means baseline, at 0.29.
The centre table compares the validity metrics, and the radar chart compares the six cluster profiles.
Below, the silhouette curve shows the k-scan, with k equal to six highlighted, and the donut gives the size of each cluster.
And at the bottom right, three summary values: 85.5 percent of cells contain buildings, 62.5 percent of the Urban Core cells fall in the LISA hotspot, and the global Moran's I is 0.432.

## Slide 8: Spatial autocorrelation validation (~68 s)

Next, we asked whether the morphological pattern is spatially coherent.
Global Moran's I on the composite urban morphology index is 0.432, with a Z-score of 12.05 and a p-value of 0.001 from a 999-permutation test. This is strong, significant positive spatial autocorrelation.
Local LISA analysis identifies 71 cells in a significant High-High cluster in the historic core, with a mean index of 0.462. It also identifies 58 cells in a Low-Low cluster at the periphery, with a mean index of 0.208.
For cross-validation, 45 of the 72 cells in the K-Means Urban Core cluster, or 62.5 percent, also fall within the significant High-High hotspot.
This corroborates the Urban Core as a genuine, spatially coherent concentration. But it is not an independent accuracy assessment of the full six-cluster classification.

## Slide 9: Research poster (~20 s)

This slide shows our research poster, which presents the complete study on a single page: the introduction, the datasets and methodology, the results and discussion, the conclusion, and the references.
We welcome you to view it in full at the poster session, where we will be happy to discuss the work in more detail.

## Slide 10: Limitations, conclusion and future work (~57 s)

Finally, the limitations and conclusion.
First, this is a cross-sectional analysis, so it does not capture temporal morphological change.
Second, a finer 250-metre grid was not evaluated in this round. It is priority future work, with a multi-resolution sensitivity analysis.
Third, boundary-crossing buildings can inflate counts and areas at cell edges.
Fourth, k equal to six is typologically motivated, not a uniquely determined ground truth.
And fifth, the cluster labels have not yet been validated against independent ground-truth imagery or socioeconomic data.
In conclusion, this study offers a replicable, transparently validated, and low-cost framework for morphology-based urban monitoring. It is designed for extension to other data-scarce Indian cities, pending independent testing there.

## Slide 11: References (~13 s)

These are the key references that support this work, including the original studies on UMAP, LISA, the World Settlement Footprint, K-Means, and the silhouette and Davies-Bouldin validity measures.

## Slide 12: Thank you (~16 s)

Thank you very much for your attention. I would be glad to take your questions.
For further discussion, please contact me, Mukul Maravi, as corresponding author, using the e-mail address and ORCID shown on this slide.
Thank you.
