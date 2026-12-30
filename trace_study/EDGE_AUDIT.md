# Symmetric local edge audit

This standalone Python module measures distances from two proposed locations to the same image feature. It includes synthetic tests and has no project dependencies. The only required packages are NumPy and SciPy.

```sh
python edge_audit.py --self-test
python edge_audit.py --demo
python edge_audit.py --demo --kind falling
```

For your own data, provide an NPZ with two arrays.

| Array | Shape | Interpretation |
|---|---|---|
| profiles | N × 105 | One finite intensity profile per pair, sampled on a common axis every 0.25 voxel from −13 to +13 about the midpoint |
| half | N | Half of the signed separation, so that the first prediction is at +half and the second is at −half |

```sh
python edge_audit.py --input profiles.npz --kind absolute --sigma 1.25 --radius 8
```

The module uses a Gaussian derivative, searches the strongest local extremum in the shared window and fits a parabola to three neighboring samples. The default score is the absolute gradient. Options include rising and falling gradients, bright peaks and dark troughs. Equal competing extrema and missing features are excluded symmetrically. The command reports pooled summary statistics. The optional CSV output contains relative residuals for private analysis. The function `triplet_errors` tests three consecutive samples for simultaneous agreement and residual RMS after a constant translation. The tests cover polarity reversal, label exchange, ambiguous profiles, localization and translation.

## What the metric can tell us

A low residual indicates agreement with the chosen local image feature. A bright ridge, a rising edge and a falling edge can have different physical locations. An algorithm targeting one of them can score well on that feature while missing the other two. The test does not identify a sheet or validate the length or area of a reconstruction.

In a paired exploratory comparison on PHerc. 800, the first reconstruction, Ercolano 1.47 A, targeted falling edges. The second was TurnLinks, filtered to cells with full support 2 and minimum trust 80. The sample was selected using an earlier Ercolano reconstruction. Both methods were compared on the same axial rays, within ten native voxels of one another and with no other TurnLinks winding identifier within that tolerance.

| Shared target | Eligible pairs | Blocks | First, voxels | Second, voxels |
|---|---:|---:|---:|---:|
| Strongest edge of either sign | 9,946 | 94 | 2.71 | 3.69 |
| Strongest edge where falling | 8,289 | 94 | 2.28 | 3.79 |
| Strongest edge where rising | 1,602 | 74 | 7.31 | 3.46 |
| Bright peak | 9,690 | 94 | 4.37 | 3.05 |

Values above are medians of block medians, retaining blocks with at least five eligible samples. They differ from pooled summaries returned by the standalone example. In the original sample, 83% of the strongest edges were falling. As an exploratory sensitivity analysis, giving equal weight to the rising and falling median errors within each of 74 blocks yielded 4.89 versus 3.82 voxels. This illustrates the dependence on polarity and sample composition. No claim is made about overall anatomical accuracy.

This audit module ships aggregate results and synthetic examples. It includes no individual coordinates, measured profiles or mesh geometry.

Sources for the aggregate comparison are G. Angelotti et al., [Vesuvius Challenge – CT Scans of Herculaneum Papyri](https://vesuviuschallenge.org/data), PHerc. 800, and [marttibot, TurnLinks](https://github.com/marttibot/turnlinks-data/tree/816398cfa462bd7048add90a3d8d3182e4b863a2). The comparison is independent of the dataset and software authors.
