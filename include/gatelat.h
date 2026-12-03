// RF -> APRS-IS gate latency: time from AX.25 decode to the end of the TCP write, last N packets.
// Header only, no Arduino calls, so the host tests can build it.
#pragma once
#include <stdint.h>
#include <string.h>

#define GATELAT_N 64

struct GateLat
{
    uint16_t ms[GATELAT_N]; // decode -> written, ms (saturated at 65535)
    uint16_t wr[GATELAT_N]; // time inside the TCP write, ms
    uint8_t head;           // next slot
    uint8_t count;          // slots used (<= GATELAT_N)
    uint32_t total;         // packets measured since start
};

struct GateLatSummary
{
    uint32_t total;
    uint16_t n, last, p50, p95, max, wrP50, wrMax;
};

// decodedMs, writeStartMs and doneMs are millis() values; unsigned differences survive the wrap.
inline void gateLatAdd(GateLat &g, uint32_t decodedMs, uint32_t writeStartMs, uint32_t doneMs)
{
    uint32_t d = doneMs - decodedMs;
    uint32_t w = doneMs - writeStartMs;
    if (d > 0x80000000u) // decode time from the other side of 'now' (other core): count it as 0
        d = 0;
    if (w > d)
        w = d;
    g.ms[g.head] = d > 65535u ? 65535u : (uint16_t)d;
    g.wr[g.head] = w > 65535u ? 65535u : (uint16_t)w;
    g.head = (uint8_t)((g.head + 1) % GATELAT_N);
    if (g.count < GATELAT_N)
        g.count++;
    g.total++;
}

// Value at fraction q (0..1) of a sorted array, nearest rank.
inline uint16_t gateLatRank(const uint16_t *sorted, uint8_t n, float q)
{
    if (n == 0)
        return 0;
    int i = (int)(q * n + 0.999f) - 1;
    if (i < 0)
        i = 0;
    if (i >= n)
        i = n - 1;
    return sorted[i];
}

inline void gateLatSort(uint16_t *a, uint8_t n)
{
    for (uint8_t i = 1; i < n; i++) // insertion sort, n <= 64
    {
        uint16_t v = a[i];
        int j = i - 1;
        while (j >= 0 && a[j] > v)
        {
            a[j + 1] = a[j];
            j--;
        }
        a[j + 1] = v;
    }
}

inline GateLatSummary gateLatSummary(const GateLat &g)
{
    GateLatSummary s;
    memset(&s, 0, sizeof(s));
    s.total = g.total;
    s.n = g.count;
    if (g.count == 0)
        return s;
    s.last = g.ms[(g.head + GATELAT_N - 1) % GATELAT_N];
    uint16_t a[GATELAT_N], b[GATELAT_N];
    memcpy(a, g.ms, sizeof(a));
    memcpy(b, g.wr, sizeof(b));
    // the used slots are 0..count-1 until the ring is full, then all of them
    gateLatSort(a, g.count);
    gateLatSort(b, g.count);
    s.p50 = gateLatRank(a, g.count, 0.50f);
    s.p95 = gateLatRank(a, g.count, 0.95f);
    s.max = a[g.count - 1];
    s.wrP50 = gateLatRank(b, g.count, 0.50f);
    s.wrMax = b[g.count - 1];
    return s;
}
