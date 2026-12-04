title: Attack the order gate with thousands of odd orders
priority: 2
files: python/tests/guard/test_gate_fuzz.py
after: 
---
Tests only; do not change the gate. Read `python/orderguard_guard/gate.py`. Write a seeded fuzz test (under 20 seconds) that throws thousands of malformed, extreme and adversarial orders at it: NaN, infinity, negative, zero and
huge quantities; booleans and strings as numbers; scientific notation; look-alike and zero-width tickers; lower case; missing and extra fields; wrong sides; prices at the edge of the band; daily totals at the exact cap across many
orders and threads. The only property that matters: no allowed order ever breaks the signed mandate, computed independently in the test. If you find a real hole, keep the failing case in the test marked xfail with a clear reason, and put it first in your summary.
