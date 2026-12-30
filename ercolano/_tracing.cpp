// Optional CPU kernels for ercolano.tracing. Compile with -ffp-contract=off.
#include <algorithm>
#include <cstdint>
#include <cstdlib>

namespace {
int reflect(int i, int n) {
    return i < 0 ? -1 - i : (i >= n ? 2 * n - 1 - i : i);
}

template <typename T>
void matrix(int n, int lo, int hi, int radius, const double* g, T* out) {
    for (int i = lo; i < hi; ++i) {
        auto dst = out + (i - lo) * n;
        std::fill(dst, dst + n, T(0));
        #pragma omp simd
        for (int j = std::max(0, i - radius); j < std::min(n, i + radius + 1); ++j) {
            double value = g[std::abs(i - j)];
            int u = i + j + 1, v = 2 * n - u;
            if (u <= radius) value += g[u];
            if (v <= radius) value += g[v];
            dst[j] = T(value);
        }
    }
}
}  // namespace

extern "C" int matrows(int n, int lo, int hi, int radius, const double* g,
                       void* out, int single) {
    if (n < 8 || n > 512 || radius >= n || radius < 0 || lo < 0 ||
        hi > n || lo > hi || !g || !out) return 1;
    if (single) matrix(n, lo, hi, radius, g, static_cast<float*>(out));
    else matrix(n, lo, hi, radius, g, static_cast<double*>(out));
    return 0;
}

// Buffers are contiguous. The caller allocates 2*h*w floats of scratch space,
// 3*h*w floats of output, and supplies five Gaussian coefficients.
extern "C" int prepare(const std::uint8_t* src, int h, int w, const double* g,
                       float* out, float* work) {
    if (h < 8 || w < 8 || w > 512 || h > 512 || !src || !g || !out || !work) return 1;
    const int size = h * w;
    auto a = work, b = work + size;
    // Keep the summation order and float32 pass boundaries of the SciPy path.
    for (int y = 0; y < h; ++y) {
        const auto s = src + y * w;
        const auto u4 = src + reflect(y - 4, h) * w, v4 = src + reflect(y + 4, h) * w;
        const auto u3 = src + reflect(y - 3, h) * w, v3 = src + reflect(y + 3, h) * w;
        const auto u2 = src + reflect(y - 2, h) * w, v2 = src + reflect(y + 2, h) * w;
        const auto u1 = src + reflect(y - 1, h) * w, v1 = src + reflect(y + 1, h) * w;
        #pragma omp simd
        for (int x = 0; x < w; ++x) {
            double r = s[x] * g[0];
            r += (u4[x] + v4[x]) * g[4];
            r += (u3[x] + v3[x]) * g[3];
            r += (u2[x] + v2[x]) * g[2];
            r += (u1[x] + v1[x]) * g[1];
            a[y * w + x] = float(r);
        }
    }
    for (int y = 0; y < h; ++y) {
        const auto z = a + y * w;
        #pragma omp simd
        for (int i = 4; i < w - 4; ++i) {
            double r = z[i] * g[0];
            r += (double(z[i - 4]) + z[i + 4]) * g[4];
            r += (double(z[i - 3]) + z[i + 3]) * g[3];
            r += (double(z[i - 2]) + z[i + 2]) * g[2];
            r += (double(z[i - 1]) + z[i + 1]) * g[1];
            b[y * w + i] = float(r);
        }
        for (int j = 0; j < 8; ++j) {
            int i = j < 4 ? j : j + w - 8;
            double r = z[i] * g[0];
            for (int k = 4; k > 0; --k) {
                r += (double(z[reflect(i - k, w)]) + z[reflect(i + k, w)]) * g[k];
            }
            b[y * w + i] = float(r);
        }
    }
    for (int y = 0; y < h; ++y) {
        const auto z = b + y * w;
        const auto u = b + std::max(0, y - 1) * w;
        const auto v = b + std::min(h - 1, y + 1) * w;
        const float factor = (y == 0 || y == h - 1) ? 1.f : .5f;
        #pragma omp simd
        for (int i = 0; i < w; ++i) {
            float dy = (v[i] - u[i]) * factor;
            float dx = i == 0 ? z[1] - z[0] :
                       i == w - 1 ? z[i] - z[i - 1] : (z[i + 1] - z[i - 1]) * .5f;
            float yy = dy * dy, xx = dx * dx;
            float energy = yy + xx, weight = 1.f / (energy + 40.f);
            out[y * w + i] = (yy - xx) * weight;
            out[size + y * w + i] = (-2.f * dy * dx) * weight;
            out[2 * size + y * w + i] = energy * weight;
        }
    }
    return 0;
}
