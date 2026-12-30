// D-471 filter gradient only. Inputs are contiguous NCHW. Each output is
// OI33, with the column of the unflipped kernel varying fastest.
#include <algorithm>
#include <array>
#include <cfenv>
#include <cfloat>
#include <cmath>
#include <cstdint>
#include <cstring>
#include <limits>
#include <memory>
#include <new>

#ifdef __FAST_MATH__
#error "The dW reference requires strict floating-point arithmetic"
#endif

namespace {
using std::uint32_t;
using std::uint64_t;
static_assert(FLT_RADIX == 2 && FLT_EVAL_METHOD == 0);
static_assert(std::numeric_limits<float>::is_iec559 && sizeof(float) == 4 &&
              FLT_MANT_DIG == 24 && FLT_MIN_EXP == -125);
static_assert(std::numeric_limits<double>::is_iec559 && sizeof(double) == 8 &&
              DBL_MANT_DIG == 53 && DBL_MIN_EXP == -1021);

enum Status {
    ok = 0, bad_arguments = 1, bad_environment = 2, bad_operand = 3,
    no_memory = 4, nonfinite = 5, tree_mismatch = 6, exact_mismatch = 7
};

struct Shape {
    int n, in, out, h, w;
};

template<class T>
bool identical(T a, T b) {
    return std::memcmp(&a, &b, sizeof(T)) == 0;  // Includes the zero sign.
}

// Probe both tie directions, subnormal sources, subnormal results and the
// narrowing conversion. Volatile inputs keep the probes at run time.
bool healthy() {
    volatile float even = 1.5f, odd = 0x1.800002p0f, half_ulp = 0x1p-24f;
    volatile float normal = 0x1.8p-125f, factor = 0.125f, tiny = 0x1.4p-145f;
    volatile double wide = 0x1.6p-143;
    return std::fegetround() == FE_TONEAREST &&
           identical(even + half_ulp, 1.5f) &&
           identical(odd + half_ulp, 0x1.800004p0f) &&
           identical(normal * factor, 0x1.8p-128f) &&
           identical(tiny + tiny, 0x1.4p-144f) &&
           identical(double(tiny), 0x1.4p-145) &&
           identical(float(wide), 0x1.6p-143f);
}

// Preserve the caller's flags. Inexact and underflow are expected on controls.
template<class Work>
int checked(Work work) {
    std::fenv_t saved;
    if (std::feholdexcept(&saved) != 0) return bad_environment;
    int result = healthy() ? work() : bad_environment;
    if (!healthy() || std::fetestexcept(FE_INVALID | FE_DIVBYZERO | FE_OVERFLOW))
        result = bad_environment;
    return std::fesetenv(&saved) == 0 ? result : bad_environment;
}

// The caller supplies complete arrays. Reject overlapping writes, including
// writes into either operand, before touching any destination.
struct Buffer {
    std::uintptr_t start, bytes, alignment;
};

template<class T>
Buffer buffer(const T* p, int count) {
    return {reinterpret_cast<std::uintptr_t>(p), sizeof(T) * count, alignof(T)};
}

bool valid_buffers(const std::array<Buffer, 7>& buffers) {
    for (int i = 0; i < 7; ++i) {
        const auto a = buffers[i];
        if (!a.start || a.start % a.alignment || a.start + a.bytes < a.start)
            return false;
        if (i < 2) continue;  // Two read-only inputs may share storage.
        for (int j = 0; j < i; ++j) {
            const auto b = buffers[j];
            if (a.start < b.start + b.bytes && b.start < a.start + a.bytes)
                return false;
        }
    }
    return true;
}

bool valid_input(const float* p, int count, bool dense, float limit) {
    for (int j = 0; j < count; ++j) {
        const float a = std::abs(p[j]);
        if (!std::isfinite(a) || a > limit) return false;
        if (dense) {
            const float k = a * 64.0f;
            if (k < 1 || k > 7 || k != int(k)) return false;
        }
    }
    return true;
}

// Native binary32. Materialize the leaves of just one weight, then compact
// adjacent pairs one level at a time. A spatial pad is an input +0 multiplied
// by g (so its sign matters). The extra tree leaves are literal +0.
float native_tree(Shape s, int o, int i, int ky, int kx, const float* x,
                  const float* g, float* nodes, int width) {
    int leaf = 0;
    for (int n = 0; n < s.n; ++n) {
        for (int y = 0; y < s.h; ++y) {
            const int r = y + ky - 1;
            for (int col = 0; col < s.w; ++col) {
                const int c = col + kx - 1;
                float a = 0.0f;
                if (r >= 0 && r < s.h && c >= 0 && c < s.w)
                    a = x[((n * s.in + i) * s.h + r) * s.w + c];
                nodes[leaf++] = a * g[((n * s.out + o) * s.h + y) * s.w + col];
            }
        }
    }
    std::fill(nodes + leaf, nodes + width, 0.0f);
    for (int size = width; size > 1; size /= 2)
        for (int j = 0; j < size / 2; ++j)
            nodes[j] = nodes[2 * j] + nodes[2 * j + 1];
    return nodes[0];
}

// A binary32 product needs at most 48 significant bits. For addition, a
// leading-bit gap <= 28 needs at most 24 + 28 + 1 bits including carry.
// With a larger gap the smaller operand is below 2^-28 of the leading
// power, safely inside even the narrower half-ulp (2^-25) at a binade
// boundary. Thus rounding via binary64 cannot change the binary32 tie
// decision. Binary64 covers the entire product exponent range as well.
float round32(double value) {
    volatile double intermediate = value;
    return static_cast<float>(intermediate);
}

// Decode a flat weight and visit leaves from right to left. Each set bit of
// the number consumed denotes a complete right subtree awaiting its sibling.
float scalar_tree(Shape s, int weight, const float* x, const float* g, int width) {
    const int dx = weight % 3 - 1, dy = weight / 3 % 3 - 1;
    const int in = weight / 9 % s.in, out = weight / (9 * s.in);
    const int area = s.w * s.h;
    std::array<float, std::numeric_limits<unsigned>::digits> right{};
    int level = 0;
    for (int t = width - 1; t >= 0; --t) {
        float node = 0.0f;
        if (t < s.n * area) {
            const int batch = t / area, p = t % area;
            const int shifted = p + dy * s.w + dx;
            const int column = p % s.w + dx;
            const bool inside = column >= 0 && column < s.w &&
                                shifted >= 0 && shifted < area;
            const float a = inside ? x[batch * (area * s.in) + in * area + shifted]
                                   : 0.0f;
            const float b = g[batch * (area * s.out) + out * area + p];
            node = round32(double(a) * double(b));
        }
        level = 0;
        for (int used = width - 1 - t; used & 1; used >>= 1) {
            node = round32(double(node) + double(right[level]));
            ++level;
        }
        right[level] = node;
    }
    return right[level];
}

// Direct binary64 accumulation in increasing batch, row, column order.
// Clip the two rectangles first, then walk parallel rows. Starting at +0,
// omitting zero products has no effect on this sequential sum.
double direct_sum(Shape s, int o, int i, int ky, int kx, const float* x,
                  const float* g) {
    const int rows = s.h - std::abs(ky - 1), cols = s.w - std::abs(kx - 1);
    const int area = s.h * s.w;
    const int x0 = i * area + (ky == 2) * s.w + (kx == 2);
    const int g0 = o * area + (ky == 0) * s.w + (kx == 0);
    double sum = 0;
    for (int n = 0; n < s.n; ++n) {
        for (int row = 0; row < rows; ++row) {
            const float* a = x + x0 + n * s.in * area + row * s.w;
            const float* b = g + g0 + n * s.out * area + row * s.w;
            for (int j = 0; j < cols; ++j)
                sum += double(a[j]) * double(b[j]);
        }
    }
    return sum;
}

// In units of 2^-149, a normal binary32 significand shifts by exponent
// field minus one. A subnormal has no hidden bit and needs no shift.
struct Dyadic {
    uint32_t significand;
    int shift;
    bool negative;

    explicit Dyadic(float a) {
        uint32_t bits;
        std::memcpy(&bits, &a, sizeof bits);
        const int exponent = (bits >> 23) & 255;
        significand = (bits & 0x7fffff) | (exponent ? 0x800000 : 0);
        shift = std::max(0, exponent - 1);
        negative = (bits >> 31) != 0;
    }
};

// Each signed column counts contributions to one bit of the integer in
// units of 2^-298. Fewer than 2^17 terms of magnitude <= 4 give a total
// below 2^317 units. Even before carrying, no column can exceed 2^17.
struct ExactSum {
    static constexpr int scale = 298, columns = scale + 17 + 2;
    using Bits = std::array<int, columns>;
    Bits counts{};

    void add(float x, float g) {
        const Dyadic a(x), b(g);
        uint64_t product = uint64_t(a.significand) * b.significand;
        const int sign = a.negative == b.negative ? 1 : -1;
        for (int j = a.shift + b.shift; product; ++j, product >>= 1)
            if (product & 1) counts[j] += sign;
    }

    // Extract remainders in {0,1} even for negative columns. A negative
    // total leaves a borrow at the top. Repeat with reversed signs then.
    bool magnitude(int sign, Bits& bits) const {
        int carry = 0;
        for (int j = 0; j < columns; ++j) {
            carry += sign * counts[j];
            bits[j] = (carry % 2 != 0);
            carry = (carry - bits[j]) / 2;
        }
        return carry == 0;
    }

    // Round the integer directly to each format. Clamp the last retained
    // bit at the subnormal quantum. The final power-of-two scale is exact.
    template<class T>
    static T rounded(const Bits& bits, bool negative) {
        constexpr int precision = std::numeric_limits<T>::digits;
        constexpr int quantum = scale + std::numeric_limits<T>::min_exponent - precision;
        int top = columns - 1;
        while (top > 0 && !bits[top]) --top;
        const int cut = std::max({0, quantum, top + 1 - precision});
        uint64_t kept = 0;
        for (int j = top; j >= cut; --j) kept = 2 * kept + bits[j];
        if (cut > 0 && bits[cut - 1]) {
            bool sticky = false;
            for (int j = 0; j < cut - 1; ++j) sticky |= bits[j] != 0;
            if (sticky || (kept & 1)) ++kept;
        }
        const T value = std::ldexp(static_cast<T>(kept), cut - scale);
        return negative ? -value : value;  // Exact cancellation gives +0.
    }
};

constexpr int max_terms = 32 * 56 * 56;
static_assert(max_terms < (1 << 17) && max_terms * 49 < (1 << 24));

// Inverse map, starting from each input site and finding the corresponding
// gradient site. The dense grid has a common product unit of 2^-12. Even
// the sum of absolute integer coefficients fits in 24 significant bits.
bool exact_sum(Shape s, bool dense, int o, int i, int ky, int kx, const float* x,
               const float* g, float& single, double& wide) {
    ExactSum accumulator;
    std::int64_t integer = 0;
    for (int n = 0; n < s.n; ++n) {
        const float* a = x + (i + s.in * n) * s.h * s.w;
        const float* b = g + (o + s.out * n) * s.h * s.w;
        for (int r = 0; r < s.h; ++r) {
            const int y = r + 1 - ky;
            if (y < 0 || y >= s.h) continue;
            for (int c = 0; c < s.w; ++c) {
                const int col = c + 1 - kx;
                if (col < 0 || col >= s.w) continue;
                const float v = a[r * s.w + c], u = b[y * s.w + col];
                if (dense)
                    integer += int(v * 64.0f) * int(u * 64.0f);
                else
                    accumulator.add(v, u);
            }
        }
    }
    if (dense) {
        single = static_cast<float>(integer) * 0x1p-12f;
        wide = static_cast<double>(integer) * 0x1p-12;
    } else {
        ExactSum::Bits bits;
        const bool negative = !accumulator.magnitude(1, bits);
        if (negative && !accumulator.magnitude(-1, bits)) return false;
        single = ExactSum::rounded<float>(bits, negative);
        wide = ExactSum::rounded<double>(bits, negative);
    }
    return true;
}

int evaluate(Shape s, bool dense, float limit, const float* x, const float* g,
             float* cpu, float* emulator, double* fp64, float* exact32, double* exact64) {
    const int terms = s.n * s.h * s.w, weights = s.out * s.in * 9;
    if (!valid_buffers({buffer(x, terms * s.in), buffer(g, terms * s.out),
                        buffer(cpu, weights), buffer(emulator, weights),
                        buffer(fp64, weights), buffer(exact32, weights),
                        buffer(exact64, weights)})) return bad_arguments;
    if (!valid_input(x, terms * s.in, dense, limit) ||
        !valid_input(g, terms * s.out, dense, limit)) return bad_operand;

    int width = 1;
    while (width < terms) width *= 2;
    std::unique_ptr<float[]> nodes(new (std::nothrow) float[width]);
    if (!nodes) return no_memory;
    int w = 0;
    for (int o = 0; o < s.out; ++o)
        for (int i = 0; i < s.in; ++i)
            for (int ky = 0; ky < 3; ++ky)
                for (int kx = 0; kx < 3; ++kx, ++w) {
                    cpu[w] = native_tree(s, o, i, ky, kx, x, g, nodes.get(), width);
                    emulator[w] = scalar_tree(s, w, x, g, width);
                    fp64[w] = direct_sum(s, o, i, ky, kx, x, g);
                    if (!exact_sum(s, dense, o, i, ky, kx, x, g, exact32[w], exact64[w]))
                        return exact_mismatch;
                    if (!std::isfinite(cpu[w]) || !std::isfinite(emulator[w]) ||
                        !std::isfinite(fp64[w]) || !std::isfinite(exact32[w]) ||
                        !std::isfinite(exact64[w])) return nonfinite;
                    if (!identical(cpu[w], emulator[w])) return tree_mismatch;
                    if (dense && (!identical(cpu[w], exact32[w]) ||
                                  !identical(fp64[w], exact64[w]))) return exact_mismatch;
                }
    return ok;
}
}  // namespace

extern "C" int oracle_fp_status() {
    return checked([] { return ok; });
}

// Only a zero return authorizes use of all five output arrays.
extern "C" int oracle(int N, int I, int O, int H, int W, const float* x,
                      const float* g, float* cpu, float* emulator, double* fp64,
                      float* exact32, double* exact64) {
    const bool dense = N == 32 && I == 48 && O == 16 && H == 56 && W == 56;
    const bool small = N == 1 && I == 1 && O == 1 && H == 4 && W == 4;
    const bool sparse = N == 32 && I == 1 && O == 1 && H == 56 && W == 56;
    if (!dense && !small && !sparse) return bad_arguments;
    return checked([&] {
        return evaluate({N, I, O, H, W}, dense, sparse ? 1.0f : 2.0f,
                        x, g, cpu, emulator, fp64, exact32, exact64);
    });
}
