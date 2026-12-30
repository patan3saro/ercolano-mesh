# Estimate a short gap on one depth chart

Use this routine for a small square interruption between measured depths of the same sheet. The surface must have only one depth per grid point. A fold with two possible depths needs a separate sheet assignment first.

## Try it without any scan data

Run from the repository root with NumPy installed.

```python
import numpy as np
from ercolano.gaps import predict

y, x = np.indices((13, 13))
surface = 90 + 0.1*y + 2.0*np.sin(x/5)
window = surface.copy()
window[3:-3, 3:-3] = np.nan
methods, estimate, weights = predict(window[None])
print(weights[0])
print(np.mean(abs(estimate[0] - surface[3:-3, 3:-3])))
```

Pass a batch of square windows as a float array with shape (B, n+6, n+6), where n is 1 to 11. Use depth in units of one grid interval and equal spacing on both axes. The three surrounding rings must contain only finite observations. The function discards the central n by n before any calculation. It returns four proposals per window, the weighted estimate, and four weights. Run `python -m unittest -v test_gaps` to check hidden-value exclusion, affine planes, transposition and input handling.

## How the weights are selected

The four proposals are straight lines along rows, straight lines along columns, a harmonic extension and a least-squares fit of the discrete Laplacian including the first known ring. The fourth method discourages abrupt changes in slope at the edge. For each window we temporarily hide the first known ring, apply each method to the larger hole and measure mean absolute error on that ring. We multiply the inverse cube of that error plus 0.035 grid units, expressed as `(error + 0.035)**-3`, by a prior weight of 0.3 for each straight-line estimate and 1 for each of the other estimates. We normalise the weights and apply them to the proposals for the original gap. These are heuristic weights. They have no interpretation as probabilities of sheet identity.

## Masked geometry study on PHerc. 800

We tested whether the estimators recovered depths removed from our own automatically extracted charts. The scanner pitch was 8.64 µm, and we extracted on a grid with eight native voxels per step. We considered charts with at least 2,000 cells, with maximum reduced Z at or below 2023, excluding a pilot band identified by median Z. In each orientation we sampled up to 450 charts without replacement and selected one complete window per eligible size and chart, using NumPy seed 20261230. Two sizes can reuse the same chart. Each window has equal weight within a row. Entries below are mean absolute errors in native voxel units.

| Gap | Windows | Row | Column | Mean of two lines | Harmonic | Squared Laplacian | Weighted |
|---|---:|---:|---:|---:|---:|---:|---:|
| 3 × 3 | 517 | 1.545 | 1.533 | 1.326 | 1.317 | 1.182 | 1.163 |
| 7 × 7 | 509 | 2.070 | 2.359 | 1.886 | 1.794 | 1.500 | 1.460 |

The gain over the strongest fixed method was small. On the larger gaps the blend had lower error than the squared-Laplacian method on only 245 of 509 windows. The median error was 1.316 versus 1.313. These tests favour intact, densely sampled neighbourhoods. The target surface may itself be wrong. Masked depths do not establish recovery across tears, correct sheet identity, new surface area or ink. Before accepting a fill, inspect both orthogonal CT sections, its neighbours and local topology.

The operators draw on established [harmonic and biharmonic interpolation](https://libigl.github.io/libigl/tutorial/). The implementation uses NumPy. [Scan credits and data terms](NOTICE.md) apply to the study. Only aggregate measurements are reported here. The example and tests use generated arrays.
