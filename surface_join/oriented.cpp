// Optional orientation-aware exclusion kernel for guard.py. C++17.
// The incoming face is bounded by the coordinate intervals AND a slab
// through the four vertices. A face can be non-planar. No vertex moves.
#include <algorithm>
#include <cmath>
#include <cstddef>
#include <cstdint>
#include <limits>

namespace {
struct Point { float v[3]; };
static_assert(sizeof(Point) == 3 * sizeof(float));

struct Grid {
    uint8_t* bits;
    const int* count;
    size_t stride[3];
    double pitch, margin;  // margin is expressed in bins
};

int clamp_bin(double x, int n) {
    return static_cast<int>(std::clamp(x, 0.0, double(n - 1)));
}

template<bool write>
bool visit(const Grid& grid, const Point* p, int width, bool& invalid) {
    int first[3], last[3];
    double u[3], v[3], normal[3];
    const double eps = 1e-7;
    for (int k = 0; k < 3; k++) {
        const double a = p[0].v[k], b = p[1].v[k];
        const double c = p[width].v[k], d = p[width + 1].v[k];
        const double lo = std::min({a, b, c, d}) / grid.pitch;
        const double hi = std::max({a, b, c, d}) / grid.pitch;
        if (!std::isfinite(a + b + c + d) || lo < 0 || hi >= grid.count[k]) {
            invalid = true;
            return false;
        }
        first[k] = clamp_bin(lo - grid.margin, grid.count[k]);
        last[k] = clamp_bin(hi + grid.margin, grid.count[k]);
        u[k] = d - a;
        v[k] = c - b;
    }
    int z = 0;
    for (int k = 0; k < 3; k++) {
        int i = (k + 1) % 3, j = (k + 2) % 3;
        normal[k] = u[i] * v[j] - u[j] * v[i];
        if (std::abs(normal[k]) > std::abs(normal[z])) z = k;
    }
    // Project along the largest normal component. A degenerate face
    // falls back to the full axis-aligned box.
    const int x = (z + 1) % 3, y = (z + 2) % 3;
    const bool flat = std::abs(normal[z]) < 1e-14;
    const double dx = flat ? 0 : -normal[x] / normal[z];
    const double dy = flat ? 0 : -normal[y] / normal[z];
    double low = std::numeric_limits<double>::infinity(), high = -low;
    for (int corner : {0, 1, width, width + 1}) {
        const float* t = p[corner].v;
        const double offset = (t[z] - dx*t[x] - dy*t[y]) / grid.pitch;
        low = std::min(low, offset);
        high = std::max(high, offset);
    }
    // This linear form is bounded by its corner extrema over both triangles.
    // Include a half bin in each projected direction for the entire column,
    // plus the requested clearance in all three coordinate directions.
    const double slack = (std::abs(dx) + std::abs(dy)) * (0.5 + grid.margin)
                         + grid.margin + eps;
    for (int j = first[y]; j <= last[y]; j++) {
        for (int i = first[x]; i <= last[x]; i++) {
            const double center = dx*(i + 0.5) + dy*(j + 0.5);
            const int begin = std::max(first[z], clamp_bin(center + low - slack, grid.count[z]));
            const int end = std::min(last[z], clamp_bin(center + high + slack, grid.count[z]));
            const size_t base = i*grid.stride[x] + j*grid.stride[y];
            for (int k = begin; k <= end; k++) {
                const size_t bit = base + k*grid.stride[z];
                const uint8_t mask = uint8_t(1u << (bit & 7));
                if (write) grid.bits[bit >> 3] |= mask;
                else if (grid.bits[bit >> 3] & mask) return true;
            }
        }
    }
    return false;
}
}

extern "C" int quad_boxes(uint8_t* bits, const int* bins, double pitch, double margin,
                          int height, int width, const Point* p, uint8_t* sel, int insert) {
    Grid grid{bits, bins, {1, size_t(bins[0]), size_t(bins[0])*bins[1]},
              pitch, insert ? 0.0 : margin/pitch};
    if (!std::isfinite(grid.margin) || !std::isfinite(pitch) || pitch <= 0) return 1;
    for (int y = 0; y < height - 1; y++) {
        for (int x = 0; x < width - 1; x++) {
            const size_t index = size_t(y)*(width - 1) + x;
            if (!sel[index]) continue;
            bool invalid = false;
            const Point* face = p + size_t(y)*width + x;
            if (insert) visit<true>(grid, face, width, invalid);
            else if (visit<false>(grid, face, width, invalid)) sel[index] = 0;
            if (invalid) return 1;
        }
    }
    return 0;
}
