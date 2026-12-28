// Compile separately against each pinned source. No host or delay compensation.
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <stdexcept>
#include <vector>
#include "Convolver.h"

using Blocks = std::vector<int>;

static void check(int rate, const Blocks& blocks, int offset, bool flat) {
    Convolver conv;
#if DELAY == 0
    conv.setFadeTime(rate);
#endif
    conv.setBypass(0);
    std::vector<double> ir(4096);
    ir[0] = flat ? 1 : 0.625;
    if (!flat) {
        ir[1] = -0.25;
        ir[127] = 0.125;
        ir[128] = -0.125;
        ir[129] = 0.25;
        ir[511] = 0.0625;
        ir[4095] = -0.03125;
    }
    conv.setIR(ir.data(), ir.data());
    const int onset = 8192 + offset;
    const int size = onset + 4608;
    std::vector<float> x(size), left(size, NAN), right(size, NAN);
    x[onset] = 1;
    x[onset + 173] = -0.5;
    for (int pos = 0, i = 0; pos < size; ++i) {
        const int n = std::min(size - pos, blocks[i % blocks.size()]);
        conv.process(n, &x[pos], &x[pos], &left[pos], &right[pos]);
        pos += n;
    }
    // Direct FIR for the two sparse input samples; covers overlap and the last tap.
    auto tap = [&](int t) { return t >= 0 && t < 4096 ? ir[t] : 0.0; };
    int first = -1;
    for (int i = 0; i < size; ++i) {
        if (first < 0 && std::abs(left[i]) > 1e-5) first = i;
        int t = i - onset - DELAY;
        double ref = tap(t) - 0.5 * tap(t - 173);
        for (float sample : {left[i], right[i]})
            if (!std::isfinite(sample) || std::abs(sample - ref) > 2e-5)
                throw std::runtime_error("direct FIR mismatch");
    }
    std::printf("rate=%d block=%d offset=%d flat=%d raw=%d reported=%zu\n",
                rate, blocks.front(), offset, flat, first - onset, conv.getLatency());
    if (first - onset != DELAY || conv.getLatency() != DELAY)
        throw std::runtime_error("convolver latency");
}

#if DELAY == 0
// Linear IR replacement on DC should never mute, jump, or overshoot.
static void crossfade(int rate) {
    Convolver conv;
    conv.setFadeTime(rate);
    std::vector<double> ir(4096);
    ir[0] = 1.0;
    conv.setIR(ir.data(), ir.data());
    std::vector<float> x(4096, 1.f), l(4096), r(4096);
    conv.process(1023, x.data(), x.data(), l.data(), r.data());
    ir[0] = 0.5;
    conv.setIR(ir.data(), ir.data());
    conv.process(x.size(), x.data(), x.data(), l.data(), r.data());
    double prev = 1.0;
    for (size_t i = 0; i < l.size(); ++i) {
        if (!std::isfinite(l[i]) || l[i] != r[i] || l[i] < 0.49999 ||
            l[i] > prev + 1e-5 || prev - l[i] > 0.001)
            throw std::runtime_error("IR crossfade discontinuity");
        prev = l[i];
    }
    if (std::abs(prev - 0.5) > 1e-5) throw std::runtime_error("IR did not settle");
}
#endif

int main() {
#if DELAY == 0
    for (int rate : {44100, 48000, 96000}) crossfade(rate);
#endif
    for (int rate : {44100, 48000, 96000})
        for (int offset : {0, 17, 127})
            for (bool flat : {false, true}) {
                for (int n : {1, 17, 64, 128, 256, 511, 1024})
                    check(rate, {n}, offset, flat);
                check(rate, {511, 17, 1, 1024, 128, 64, 256}, offset, flat);
            }
}
