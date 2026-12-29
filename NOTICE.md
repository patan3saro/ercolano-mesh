# Sources, authorship and software terms

The original Ercolano software is offered under BSD-3-Clause. This applies to the implementation and does not change rights in third-party software or research data. The third clause restricts promotional use of names without permission. Attribution does not imply endorsement. The contribution combines a constrained local edit, a separate review workflow and comparative evaluation. Spline interpolation and interactive surface editing have substantial prior art.

## Data

Giorgio Angelotti, Stephen Parsons, Sean Johnson, Elian Rafael Dal Prà, Johannes Rudolph, Paul Tafforeau, Alessandro Mirone, Paul Henderson, Hendrik Schilling, Forrest McDonald, David Josey, Youssef Nader, C. Seth Parker, W. Brent Seales. *Vesuvius Challenge - CT Scans of Herculaneum Papyri*. Vesuvius Challenge.

The measurements used the 2025 ESRF scans of PHerc. 306B (20250521133212), PHerc. 1447 (20250521151220), PHerc. 139 (20250728140407), PHerc. 343 (20250521140437) and PHerc. 800 (20250521135224). See the [official data credits and asset terms](https://vesuviuschallenge.org/data). Default [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/) terms have exceptions for specific assets. Observe any applicable [access agreement](https://dl.ash2txt.org/LICENSE.txt). No raw scan, point coordinate file, derived scan image, weight, external binary or transcription is distributed in this source package.

Credit for the reference meshes goes to the Vesuvius Challenge contributors, [Liam Warner and Nicola Bodill for PHerc. 306B](https://github.com/SirProdigle/pherc0306b-first-letters/blob/main/LICENSE-DATA), and [Youssef Nader and collaborators for PHerc. 1447](https://huggingface.co/datasets/YoussefMoNader/ink-8um-pherc1447-surfaces). The other three reference surfaces come from the Vesuvius Challenge public bucket. Published [M7 surface predictions](https://huggingface.co/scrollprize/surface_m7_nnunet) were used with credit to the first-place Vesuvius Challenge Surface Detection team cited by the model card, nnU-Net and Scroll Prize. The released corrector itself takes a surface and points. It does not depend on these scan data or weights.

## Prior work and dependencies

[VC3D](https://github.com/ScrollPrize/villa/tree/f7756c758c450880389ca0e48acc0d3a95b43099/volume-cartographer) supports [point corrections](https://github.com/ScrollPrize/villa/blob/f7756c758c450880389ca0e48acc0d3a95b43099/volume-cartographer/docs/grow_patch_point_corrections.md). Its [Manual Add implementation](https://github.com/ScrollPrize/villa/blob/f7756c758c450880389ca0e48acc0d3a95b43099/volume-cartographer/apps/VC3D/segmentation/tools/ManualAddTool.cpp) already uses splines for surface extension. The comparative experiments ran external VC3D command-line processes. No part of VC3D is shipped here. NumPy, [SciPy](https://docs.scipy.org/doc/scipy/reference/generated/scipy.interpolate.RBFInterpolator.html), Pillow and optional Matplotlib are separately installed under their own licenses.

## Reading case study

The [follow-up analysis](READING.md) uses the already published tracing and surfaces of Liam Warner and Nicola Bodill on PHerc. 306B, the M7 surface predictions credited above, and the Reader V3, V4 and V5 models of Domenico Russo. We include paired counts, a chart of these counts and our comparison code. No external model or input array is bundled.
