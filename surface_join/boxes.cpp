// Bit grid for conservative, whole-quad exclusion. Coordinates are XYZ in voxels.
// Compile as a shared library. All buffers are owned by the caller.
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstddef>

namespace {
struct Point { float xyz[3]; };
static_assert(sizeof(Point)==3*sizeof(float));

struct Box { int lo[3], hi[3]; };

bool bounds(Box& box, const Point* p, int w, double margin, double pitch,
            const int* bins) {
    for (int d=0; d<3; ++d) {
        double a=p[0].xyz[d], b=p[1].xyz[d], c=p[w].xyz[d], e=p[w+1].xyz[d];
        // Invalid or out-of-volume corners must never silently disappear.
        if (!std::isfinite(a+b+c+e)) return false;
        double low=std::min({a,b,c,e}), high=std::max({a,b,c,e});
        if (low<0 || high>=bins[d]*pitch) return false;
        box.lo[d]=int(std::max(0.,(low-margin)/pitch));
        box.hi[d]=int(std::min(double(bins[d]-1),(high+margin)/pitch));
    }
    return true;
}

template <bool insert>
bool visit(uint8_t* grid, const int* bins, const Box& box) {
    for (int z=box.lo[2]; z<=box.hi[2]; ++z)
        for (int y=box.lo[1]; y<=box.hi[1]; ++y) {
            size_t base=(size_t(z)*bins[1]+y)*bins[0];
            for (int x=box.lo[0]; x<=box.hi[0]; ++x) {
                size_t bit=base+x;
                uint8_t mask=uint8_t(1u<<(bit&7));
                if (insert) grid[bit>>3]|=mask;
                else if (grid[bit>>3]&mask) return true;
            }
        }
    return false;
}

template <bool insert>
int process(uint8_t* grid, const int* bins, double pitch, double margin,
            int h, int w, const Point* p, uint8_t* selected) {
    for (int y=0; y<h-1; ++y)
        for (int x=0; x<w-1; ++x) {
            size_t k=size_t(y)*(w-1)+x;
            if (!selected[k]) continue;
            Box box;
            if (!bounds(box,p+size_t(y)*w+x,w,margin,pitch,bins)) return 1;
            if (visit<insert>(grid,bins,box)) selected[k]=0;
        }
    return 0;
}
}  // namespace

extern "C" int quad_boxes(uint8_t* grid, const int* bins, double pitch,
                          double margin, int h, int w, const Point* p,
                          uint8_t* selected, int insert) {
    if (insert) return process<true>(grid,bins,pitch,0,h,w,p,selected);
    return process<false>(grid,bins,pitch,margin,h,w,p,selected);
}
