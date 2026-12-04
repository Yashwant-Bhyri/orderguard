**Require a direct root-set comparison for T36 item 3.** Add a test-only capture of the sensitive-root and cap-root sets that production `analyze_taint` actually uses. Compare both sets by exact membership against the independent oracle for every action on all 10,000 graphs. Keep the capture outside the oracle and retain the existing cap-output checks. Report the root-set clause as unverified and withhold the item 3 pass until the direct comparison succeeds.

The rerun found zero observable mismatches across 69,432 actions. The selected root and sensitive-root count can stay the same when an unselected root is replaced, so those results leave exact membership unresolved.

**Risks**

- Production internals can change. Treat missing or incomplete capture as a verification failure.
- Instrumentation can perturb execution or capture the wrong stage. Capture the sets where production uses them and confirm that enabling capture preserves the public outputs.
- Agreement covers the generated corpus and can still miss a misunderstanding of root semantics shared by both implementations.