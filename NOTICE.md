# Sources, authorship and software terms

The original Ercolano software is offered under BSD-3-Clause. This applies to the implementation and does not change rights in third-party software or research data. The third clause restricts promotional use of names without permission. Attribution does not imply endorsement. The contribution combines a constrained local edit, a separate review workflow and comparative evaluation. Spline interpolation and interactive surface editing have substantial prior art.

## Data

Giorgio Angelotti, Stephen Parsons, Sean Johnson, Elian Rafael Dal Prà, Johannes Rudolph, Paul Tafforeau, Alessandro Mirone, Paul Henderson, Hendrik Schilling, Forrest McDonald, David Josey, Youssef Nader, C. Seth Parker, W. Brent Seales. *Vesuvius Challenge - CT Scans of Herculaneum Papyri*. Vesuvius Challenge.

The measurements used the 2025 ESRF scans of PHerc. 306B (20250521133212), PHerc. 1447 (20250521151220), PHerc. 139 (20250728140407), PHerc. 343 (20250521140437) and PHerc. 800 (20250521135224). See the [official data credits and asset terms](https://vesuviuschallenge.org/data). Default [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/) terms have exceptions for specific assets. Observe any applicable [access agreement](https://dl.ash2txt.org/LICENSE.txt). The source package contains no raw scan volume, point coordinate file, weight, external binary or transcription. The four adapted surface comparison figures have separate terms below.

Credit for the reference meshes goes to the Vesuvius Challenge contributors, [Liam Warner and Nicola Bodill for PHerc. 306B](https://github.com/SirProdigle/pherc0306b-first-letters/blob/main/LICENSE-DATA), and [Youssef Nader and collaborators for PHerc. 1447](https://huggingface.co/datasets/YoussefMoNader/ink-8um-pherc1447-surfaces). The other three reference surfaces come from the Vesuvius Challenge public bucket. The released corrector itself takes a surface and points. It does not depend on these scan data or weights.

### Surface comparisons

[The four comparison figures](surface_join/figures) are adaptations under [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/). They combine cropped, masked and color-coded renderings from Brilliant Nodes’ [SheetStack 1.1.0 pages](https://github.com/brilliantnodes/sheetstack/tree/21cdd8805185e2514e8ad210c516f2053bbf80e3) with new XY sections and overlays made from the [PHerc. 800 public AWS scan](https://scrollprize.org/data_browser/PHerc0800), volume 20250521135224. Credit to Giorgio Angelotti and all coauthors named above, Vesuvius Challenge, EduceLab and ESRF. The [AWS catalogue](https://registry.opendata.aws/vesuvius-challenge-herculaneum-scrolls/) lists CC BY-NC 4.0. The figure license is separate from the BSD-3-Clause code license. Preserve attribution, identify changes and observe the noncommercial restriction.

We thank Forrest for the preliminary [Max-Unroll strip geometry, grades and limitations](https://dl.ash2txt.org/community-uploads/forrest/volcomp/PHerc0800/segments/max-unroll-20261230-RESERVED/README.txt), Paulo Camillo for [precomputed Spiral Fitter meshes](https://github.com/pscamillo/vesuvius-eligible-meshes/tree/66000516c97e043b696ce874f145e29638109c91) (MIT), Paul Henderson for Spiral Fitter, and dulgherustefan and hayasheesh for the [repair statistics](https://github.com/dulgherustefan/vesuvius-repaired-sheets/blob/2b0252c6aa5bb5193bd518da6afb0dd085ce7b5e/index.csv) (MIT). We use the latter to flag five charts. The strip experiment reports measurements only. No Max-Unroll geometry, render, model, coordinate array or training data is included. Respect the source restrictions on reserved regions and the marked test areas. No learning was involved. Upstream training overlap has not been ruled out. The optional strip reader requires separately installed tifffile and zstd. Sources checked 30 December 2026.

### Local trace study

The [illustration](trace_study/figures/demo.png) is generated entirely from synthetic waveforms and seeded noise. The study also reports aggregate measurements from PHerc. 800, scan 20250521135224, credited to G. Angelotti and all coauthors listed above, Vesuvius Challenge and EduceLab. See the [public AWS Open Data release](https://registry.opendata.aws/vesuvius-challenge-herculaneum-scrolls/) and the [data catalogue](https://scrollprize.org/data_browser/PHerc0800). Accessed 30 December 2026.

For the paired measurements we used [marttibot's TurnLinks](https://github.com/marttibot/turnlinks) at [data revision 816398c](https://github.com/marttibot/turnlinks-data/tree/816398cfa462bd7048add90a3d8d3182e4b863a2), including its upstream M7 prediction and auxiliary [Sheetwalk](https://github.com/musicowololo-source/sheetwalk) contribution. The original geometry remains with its authors, subject to the applicable data terms.

## Prior work and dependencies

[VC3D](https://github.com/ScrollPrize/villa/tree/f7756c758c450880389ca0e48acc0d3a95b43099/volume-cartographer) supports [point corrections](https://github.com/ScrollPrize/villa/blob/f7756c758c450880389ca0e48acc0d3a95b43099/volume-cartographer/docs/grow_patch_point_corrections.md). Its [Manual Add implementation](https://github.com/ScrollPrize/villa/blob/f7756c758c450880389ca0e48acc0d3a95b43099/volume-cartographer/apps/VC3D/segmentation/tools/ManualAddTool.cpp) already uses splines for surface extension. The comparative experiments ran external VC3D command-line processes. No part of VC3D is shipped here. NumPy, [SciPy](https://docs.scipy.org/doc/scipy/reference/generated/scipy.interpolate.RBFInterpolator.html), Pillow and optional Matplotlib are separately installed under their own licenses.

## Software references

* C. Seth Parker, Kristina Gessel, Stephen Parsons, Jacob Chappell, Bruno Athie Teruel, Nikki Bentley, Ali Bertelsman, John Broadbent, Sydney Chapman, Abigail Coleman, Chao Du, Callie Gardella, Nick Graczyk, Hannah Hatch, Lula Hogg, Sean Karlage, Tam Nguyen, James Pack, David Pennington, Allison Revers, Mike Roup, Michael Royal, Kyra Seevers, Melissa Shankle, Raiffa Syamil, Ryan Taber, JP Posma and Julian Schilliger. [Volume Cartographer](https://doi.org/10.5281/zenodo.4604881). Zenodo. This DOI identifies the software project. The VC3D comparison uses the VILLA revision linked above.
* Giorgio Angelotti et al. [Complete virtual unwrapping and reading of a rolled Herculaneum papyrus](https://arxiv.org/abs/2606.29085), 2026. Project reference requested by [VILLA](https://github.com/ScrollPrize/villa#citing).
* Paul Henderson. [Virtually Unrolling the Herculaneum Papyri by Diffeomorphic Spiral Fitting](https://arxiv.org/abs/2512.04927), WACV 2026. Our reading study used a precomputed winding for the guide positions.

## Acknowledgements and scope of reuse

We thank the Vesuvius Challenge and ESRF teams for the scans, the EduceLab and Scroll Prize contributors for [Volume Cartographer](https://github.com/ScrollPrize/villa/blob/f7756c758c450880389ca0e48acc0d3a95b43099/volume-cartographer/NOTICE), and Youssef Nader and colleagues for the PHerc. 1447 reference data. We credit Tony Li, OzanM., Yiheng Wang and PaulG. for the [surface detection solution](https://www.kaggle.com/competitions/vesuvius-challenge-surface-detection/writeups/1st-place-solution-for-the-vesuvius-challenge-su) behind [M7](https://huggingface.co/scrollprize/surface_m7_nnunet). The M7 predictions used here come from its nnU-Net component. The model card describes a single component of the competition entry.

We thank Liam Warner and Nicola Bodill for [PHerc. 0306B: First Letters](https://github.com/SirProdigle/pherc0306b-first-letters/tree/7e40c10c231b8ebe4c9ce6dbc92e4f931bee1ab3). We used their published tracing, surface inputs and tracking results. We sampled the 46 guides from the winding in their [carrier data](https://github.com/SirProdigle/pherc0306b-first-letters/tree/7e40c10c231b8ebe4c9ce6dbc92e4f931bee1ab3/submission/code/surface/inputs) and adapted their surface-processing code in the separate research workflow. Their [code](https://github.com/SirProdigle/pherc0306b-first-letters/blob/7e40c10c231b8ebe4c9ce6dbc92e4f931bee1ab3/LICENSE) is under MIT. Their [data and images](https://github.com/SirProdigle/pherc0306b-first-letters/blob/7e40c10c231b8ebe4c9ce6dbc92e4f931bee1ab3/LICENSE-DATA) are under CC BY-NC 4.0.

We thank Domenico Russo for the readers. The checkpoints for [V3](https://huggingface.co/domenicor046/reader-v3) and [V4](https://github.com/DomRusso2/reader-v4/blob/ca389f910ca9f5ffea19a37bc12770c9499562b3/README.md#L7) are listed under MIT. The [V5 release](https://github.com/DomRusso2/reader-v5/blob/6b9b3d21120c688786dc6e27746963b84d508aae/README.md#L122-L129) distinguishes MIT code from CC BY-NC 4.0 weights. We report aggregate measurements in the [reading study](READING.md). The external code, adapted research scripts, weights and input arrays are outside this distribution.

## Flattening study in version 1.41

We thank Brilliant Nodes for [sheetstack 1.1.0 and the released page meshes](https://github.com/brilliantnodes/sheetstack/tree/21cdd8805185e2514e8ad210c516f2053bbf80e3), the Vesuvius Challenge, EduceLab, ESRF and the contributors of the underlying maps and segmentations. We use the author-supplied certainty mask, select connected windows and compute new planar coordinates. The original pages, CT, masks and derived surface renders remain separate from this software. The data source states [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/). See the [source manifest and study](uv_study/README.md) for scope and credits. The license of this software confers no additional rights in the source materials.

We thank the Volume Cartographer team for [Flatboi](https://github.com/ScrollPrize/villa/blob/c85d0ea363110571e49e7ea64eb80c5d918ec9db/volume-cartographer/libs/flatboi/flatboi.cpp) and Alec Jacobson, Daniele Panozzo and the [libigl contributors](https://libigl.github.io/). The separate offline comparison uses libigl and the external GPLv3 Volume Cartographer implementation. Our optional scripts build an external test executable locally. No third-party solver source, executable, library or model weights are distributed here. Shapely, GEOS, libigl, Eigen, PaStiX, SCOTCH and their dependencies retain their respective terms.

### Methodological precedents

* Brown and Seales, [Image Restoration of Arbitrarily Warped Documents](https://doi.org/10.1109/TPAMI.2004.87), 2004. Document flattening using mechanical models.
* L. Liu et al., [A Local/Global Approach to Mesh Parameterization](https://doi.org/10.1111/j.1467-8659.2008.01290.x), 2008. Local and global updates for planar mapping.
* T. Liu et al., [Fast Simulation of Mass-Spring Systems](https://doi.org/10.1145/2508363.2508406), 2013. Auxiliary spring directions and a reusable global solve.
* Rabinovich et al., [Scalable Locally Injective Mappings](https://doi.org/10.1145/2983621), 2017. SLIM and distortion energies.
* Preiner et al., [Elastic Flattening of Painted Pottery Surfaces](https://doi.org/10.2312/gch.20181355), 2018. Surface flattening with edge-length constraints.

We implemented the grid treatment, robust refinement, contact checks and export for this tool. Spring models, local and global solvers, robust estimation and mesh parameterisation all have substantial prior art.
