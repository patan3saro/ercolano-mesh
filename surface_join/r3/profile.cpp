// Ercolano. Local CT display offsets for a native 128^3 uint8 block.
// BSD-3-Clause, see the repository LICENSE.
#include <algorithm>
#include <cmath>
#include <cstdint>

namespace {
using std::abs;
using Byte = std::uint8_t;
struct V { float x, y, z; };

V cross(V a, V b) {
    return {a.y*b.z-a.z*b.y, a.z*b.x-a.x*b.z, a.x*b.y-a.y*b.x};
}

double norm(V a) {
    return std::sqrt(double(a.x)*a.x + double(a.y)*a.y + double(a.z)*a.z);
}

V unit(V a) {
    const double n = norm(a);
    return {float(a.x/n), float(a.y/n), float(a.z/n)};
}

struct Ray {
    const Byte *block;
    double x, y, z;
    V normal;
    double length;

    double at(double distance) const {
        const double f = distance / length;
        double i = x + f*normal.x, j = y + f*normal.y, k = z + f*normal.z;
        if (!(i >= 0 && j >= 0 && k >= 0 && i < 127 && j < 127 && k < 127)) return -1;
        const int a = int(i), b = int(j), c = int(k);
        i -= a; j -= b; k -= c;
        const Byte *p = block + a + 128*(b + 128*c);
        auto plane = [=](const Byte *v) {
            return ((1-i)*v[0]+i*v[1])*(1-j) + ((1-i)*v[128]+i*v[129])*j;
        };
        return plane(p)*(1-k) + plane(p + 128*128)*k;
    }

    // A masked or unavailable sample invalidates the probe.
    int edge(int offset, int scale) const {
        const double a = at(offset-3*scale), b = at(offset-scale);
        const double c = at(offset+scale), d = at(offset+3*scale);
        if (std::min({a,b,c,d}) <= 0) return -1;
        return abs(c-b) > 5 && abs(c-b) > std::max(abs(a-b), abs(c-d));
    }

    int vote(bool balanced) const {
        const V axis = abs(normal.x) < 0.8*length ? V{1,0,0} : V{0,1,0};
        const V u = unit(cross(normal, axis)), v = unit(cross(normal, u));
        constexpr double t = 0.7071067811865476;
        constexpr double dirs[] = {1,t,0,-t,-1,-t,0,t,1,t};
        int votes[4] = {}, same[2] = {}, stronger[4] = {};
        const int count = balanced ? 4 : 8;
        int best = 0;
        for (int i = 0; i < count; ++i) {
            const double a = 5*dirs[i], b = 5*dirs[i+2];
            const V tangent = i < 2 ? u : v;
            const double step = i%2 ? -3.75 : 3.75;
            Ray side = *this;
            if (balanced) {
                side.x += step*tangent.x; side.y += step*tangent.y; side.z += step*tangent.z;
            } else {
                side.x = x + a*u.x + b*v.x;
                side.y = y + a*u.y + b*v.y;
                side.z = z + a*u.z + b*v.z;
            }
            const double m6 = side.at(-6), m2 = side.at(-2);
            const double p2 = side.at(2), p6 = side.at(6);
            const double m4 = side.at(-4), p4 = side.at(4);
            const bool valid = m4 > 0 && p4 > 0;
            if (std::min({m6,m2,p2,p6}) > 0 && (!balanced || valid)) {
                const double base = p4-m4, left = p2-m6, right = p6-m2;
                if (valid && abs(base)>5) ++same[base>0];
                if (abs(abs(left)-abs(right)) > 1) {
                    const bool positive = abs(right) > abs(left);
                    const double gradient = positive ? right : left;
                    const int bucket = 2*positive + (gradient > 0);
                    if (abs(gradient) > 5) {
                        best = std::max(best, ++votes[bucket]);
                        if (abs(base)>5 && (gradient>0)==(base>0) && abs(gradient)>abs(base)+1)
                            ++stronger[bucket];
                    }
                }
            }
            if (balanced && best + count-1-i < 3) return 0;
        }
        for (int i=0; i<4; ++i) {
            if (votes[i] >= (balanced ? 3 : 6) && same[i%2] >= (balanced ? 3 : 5)
                && (!balanced || stronger[i] >= 2)) return i>=2 ? 1 : -1;
        }
        return 0;
    }
};
} // namespace

// xyz and normals have shape [n,3]. Each output row is the offset, the
// original and displayed edge checks, then the original and displayed fine checks.
extern "C" void read_profiles(const Byte *volume, const double *xyz, const float *normals,
                              int n, int mode, std::int8_t *out) {
    for (int i=0; i<n; ++i, xyz+=3, normals+=3, out+=5) {
        const V v = {normals[0], normals[1], normals[2]};
        const double length = norm(v);
        out[0] = 0;
        std::fill(out+1, out+5, -1);
        if (!(length>1e-7 && std::isfinite(length))) continue;
        const Ray r = {volume, xyz[0], xyz[1], xyz[2], v, length};
        out[1] = out[2] = r.edge(0,4);
        out[3] = out[4] = r.edge(0,2);
        if (out[1] < 0 || !mode) continue;
        const int offset = r.vote(mode==2);
        if (!offset) continue;
        const int main = r.edge(offset,4), fine = r.edge(offset,2);
        if (main<0 || (out[3]>=0 && fine<0)) continue;
        out[0] = offset; out[2] = main; out[4] = fine;
    }
}
