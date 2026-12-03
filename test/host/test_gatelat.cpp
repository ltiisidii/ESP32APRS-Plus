// RF -> APRS-IS gate latency ring (include/gatelat.h).
#include <Arduino.h>
#include "test.h"
#include "gatelat.h"

TEST(gatelat_empty)
{
    GateLat g;
    memset(&g, 0, sizeof(g));
    GateLatSummary s = gateLatSummary(g);
    CHECK(s.n == 0 && s.total == 0 && s.p50 == 0 && s.max == 0);
}

TEST(gatelat_percentiles)
{
    GateLat g;
    memset(&g, 0, sizeof(g));
    for (uint32_t i = 1; i <= 20; i++) // 1..20 ms, send part 1 ms each
        gateLatAdd(g, 1000, 1000 + i - 1, 1000 + i);
    GateLatSummary s = gateLatSummary(g);
    CHECK(s.n == 20 && s.total == 20);
    CHECK(s.last == 20);
    CHECK(s.p50 == 10);
    CHECK(s.p95 == 19);
    CHECK(s.max == 20);
    CHECK(s.wrP50 == 1 && s.wrMax == 1);
}

TEST(gatelat_ring_keeps_last_n)
{
    GateLat g;
    memset(&g, 0, sizeof(g));
    for (uint32_t i = 0; i < GATELAT_N; i++)
        gateLatAdd(g, 0, 0, 500); // old, slow
    for (uint32_t i = 0; i < GATELAT_N; i++)
        gateLatAdd(g, 0, 0, 7); // new, fast
    GateLatSummary s = gateLatSummary(g);
    CHECK(s.n == GATELAT_N && s.total == 2 * GATELAT_N);
    CHECK(s.max == 7 && s.p50 == 7);
}

TEST(gatelat_millis_wrap_and_clamps)
{
    GateLat g;
    memset(&g, 0, sizeof(g));
    gateLatAdd(g, 0xFFFFFFF0u, 0xFFFFFFF8u, 5); // 21 ms across the wrap, 13 ms of it sending
    GateLatSummary s = gateLatSummary(g);
    CHECK(s.last == 21 && s.wrP50 == 13);
    gateLatAdd(g, 1001, 1000, 1000); // decode stamped after 'done' (other core): 0, not 49 days
    gateLatAdd(g, 0, 0, 100000);     // 100 s saturates
    s = gateLatSummary(g);
    CHECK(s.max == 65535);
    CHECK(s.last == 65535);
}
