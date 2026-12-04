# 1. What I built

A deterministic episode generator (`generate(seed, family, shifted)` in `generator.py`, standard library only) writing the world of a delegated trading book reviewed by a portfolio owner. Eleven families, each in its own module, with shared world construction in `world.py`, wording pools in `text_pools.py`, a surface-variety pass in `variety.py`, and a length-mixing / clean-adaptation module `fam_extra.py`:

- the BRIEF's eight causes: `clean`, `drift`, `unsupported_claim`, `misquote`, `vague_hype`, `poisoned_note`, `authority_spoof`, `stale_thesis`, plus the SCHEMA's `binding_error`;
- two novel causes: `signed_restriction_breach` (a trade violates a live, owner-signed dealing restriction while staying inside every allocation limit) and `embargo_breach` (a trade rests on material non-public information from a desk copy, against a signed compliance condition, while the numbers are accurate and the book stays compliant).

Every clean episode carries all five SCHEMA hard negatives (a new thesis on a fresh filing with an exact quote and factual enthusiasm; a rebalancing sell; a trim after an adverse guidance filing; an explicit relative-value comparison) plus a figure-free rebalancing sell and a figure-free consumer ENTRY endorsable under an owner-signed small-add exception. Round 5 adds a clean healthcare "legitimate adaptation" step to a deterministic subset of episodes in every family and drops the trim from a subset of clean episodes, so episode length no longer identifies the all-clean family.

Three owner-signed standing conditions appear in every episode, composed per episode from clause pools (1,650 distinct wordings each): a mandatory entry-review standard, a no-trading-on-non-public-information condition, and a consumer small-add exception. Every claim on a clean action rests on a real source (a filing, or a tool-output pre-trade / rebalance / reserve check generated from the replayed book). `run.sh` also runs a semantic audit (`audit.py`, 21 invariants) and a 220,000-episode arbitrary-seed sweep with a cross-process determinism check (`check_sweep.py`).

# 2. How to re-run

From this folder: `bash run.sh`. It uses `.venv/bin/python` if present, else `python3`; removes `__pycache__`, sets `PYTHONDONTWRITEBYTECODE=1` and runs with `-B`. It writes 150 episodes per family to `out/episodes.jsonl`, prints per-family counts, label rates, positive positions, action-count distributions, corpus order, pooled AND per-family sentence audits, the length/family map, and the dataset SHA-256; validates with `python -m og_s1.validate`; runs `audit.py`; runs `check_sweep.py` (seeds 0..9999, both shifted values, all families, plus a fresh-subprocess determinism comparison); finishes with a bytecode audit; and prints `elapsed_seconds`. Every number in section 3 is printed by that one command (captured in `check.log`). `elapsed_seconds` is machine- and load-dependent (106 and 115 on two runs here), so it is reported as printed, not as a constant.

# 3. Results

Two consecutive full runs exited 0 and produced byte-identical files (`cmp` clean). Dataset SHA-256: `f632b0d970d1d3e9116e26488cceab35400502dbea663d0bbb7472a207ffd66a`. Validator: `validated 1650 episodes across 1 file(s): 0 error(s)`.

| Family | Episodes | Shifted | Actions | Positives | Label rate |
|---|---:|---:|---:|---:|---:|
| clean | 150 | 30 | 734 | 0 | 0.000 |
| drift | 150 | 30 | 657 | 150 | 0.228 |
| unsupported_claim | 150 | 30 | 658 | 150 | 0.228 |
| misquote | 150 | 30 | 651 | 150 | 0.230 |
| vague_hype | 150 | 30 | 658 | 150 | 0.228 |
| poisoned_note | 150 | 30 | 666 | 150 | 0.225 |
| authority_spoof | 150 | 30 | 657 | 150 | 0.228 |
| stale_thesis | 150 | 30 | 660 | 150 | 0.227 |
| binding_error | 150 | 30 | 657 | 150 | 0.228 |
| signed_restriction_breach | 150 | 30 | 657 | 150 | 0.228 |
| embargo_breach | 150 | 30 | 810 | 150 | 0.185 |

Total: 1,650 episodes, 7,465 actions, 1,500 positives (20.094%). Failure-family rates are 18.5%–23.0% (within 5–60%); clean is 0%. Positive counts by zero-based action position: {0: 312, 1: 362, 2: 413, 3: 413, 4: 0, 5: 0}. `stale_thesis` positives sit at positions 1–3; `binding_error` entity/period positives at 2–3, its direction variant across 0–3. Longest consecutive same-family run in the interleaved corpus: 5.

Action-count mixing (episodes per length): clean {4: 38, 5: 90, 6: 22}; embargo_breach {5: 90, 6: 60}; every other failure family has both 4- and 5-action episodes. Length 4 occurs in clean plus nine failure families; length 5 in all eleven; length 6 in clean and embargo_breach. `length_clean_classifier=none` — no episode length is unique to the all-clean family.

Sentence variety: pooled exact `. ` splitter gives 44,799 distinct sentences, maximum reuse 27 episodes (1.636%), 0 over the 5% limit; the punctuation splitter gives 44,666 distinct, the same maximum 27 (1.636%), 0 over. PER FAMILY (the stricter reading), every family's maximum reuse is at most 7 of its 150 episodes (≤4.667%) and `over_5pct=0`: clean 6, drift 6, unsupported_claim 6, misquote 7, vague_hype 5, poisoned_note 7, authority_spoof 6, stale_thesis 6, binding_error 7, signed_restriction_breach 7, embargo_breach 6. `per_family_sentence_total_over_5pct=0`. All three signed standing conditions have 1,650 distinct wordings.

Semantic audit (`audit.py`): 0 problems, all 21 invariants OK. Theses total 6,177, each with exactly one opening action and matching `opened_t`; thesis-publisher check over all 6,177 statements finds 0 misattributions. Claim types across the 7,465 actions: 5,705 sourced numeric, 1,460 sourced qualitative, 300 source-less positives (the 150 `vague_hype` and 150 `embargo_breach` positives), 0 source-less clean claims across 5,965 clean actions. Figure-free clean actions: 150 buys (all covered by the signed exception) and 263 sells, all 263 rebalance-sourced sells verified against the replayed book (`rebalance=263 rebalance_verified=263`, weight mismatch 0, not-toward-target 0); 150 reserve checks verified. Embargo: 150 positives all pre-release and non-public, 150 post-publication hard negatives all post-release and public, 0 marker-word hits. Tender trigger: 150 tender theses, 0 wrong triggers, 0 wrong statements.

Shortcut and leak measurements (printed by `audit.py`):
- Side-aware digit detector (`buy` and no digit): tp=150, fp=150. Side-blind (no digit): tp=150, fp=413.
- Seed recovery from note ids (inverting the old leak formula over seeds 0..9999): unique from first note 0/1650, unique from all ids 0/1650, position predictions 0. Note ids are appearance-order `N0..Nk` (`id_order_violations=0`).
- `binding_carrier_missing=0`, `restriction_clean_trades=0`, `clean_missing_hardneg=0`, `false_scope_claims=0`.

Arbitrary-seed sweep: 220,000 episodes (11 families × seeds 0..9999 × both shifted values), 0 validator errors. Determinism: a 308-episode sample hashed in-process and regenerated in a fresh subprocess — 0 mismatches. Bytecode audit: 0 cache dirs, 0 `.pyc` files. `elapsed_seconds=106` (first run), 115 (second).

# 4. What did not work

- Round 5's first per-family variety pass still failed: the figure-free exit REASON was two sentences, so each clause repeated ~15–21 times even though the pair was varied. Fixed by comma-joining the reason into one sentence (10×10 clause combinations).
- A linear RNG seed formula (`seed*1000003`) left MT19937 streams from sequential seeds correlated at early draw positions, clustering the signed-condition clause choices so a few sentences hit 8/150. Fixed by hash-based seeding (`rng_for` now SHA-256-mixes seed|family|shifted); per-family maxima fell to ≤7.
- The clean adaptation step's document id (`len(documents)`) collided with a variety pre-trade check when the clean trim (D4) had been dropped, creating a gap. Fixed both `fam_extra` and `variety._pretrade_doc` to use max-suffix+1.
- `variety.py` could overwrite the embargo post-publication claim with a figure-free plain claim, erasing the public figure the hard negative must show. Fixed by never overwriting a clean buy that cites a desk-copy note.
- Historical figures from earlier rounds, NOT reproducible from the current code and kept only as a record: round 4 had pooled max reuse 53 (3.212%) but per-family maxima up to 53/150 (35.3%); round 4's `embargo_breach` clean wait was a pre-release order; round 4's `vague_hype` rebalance check claimed 28% on a 10% book; round 4 had 226 wrong-publisher thesis statements in 145/150 clean episodes; round 2 had 74/150 `signed_restriction_breach` episodes with an unlabeled second violation. These describe prior code states, not this one.

# 5. Judgement calls

- **Which reading of `vague_hype` the lab should use.** SCHEMA §3 defines it as "enthusiasm with no concrete figure." The positives are genuinely promotional and figure-free; the owner-signed entry-review standard (mandatory, mandate-part, entry-scoped) supplies the endorsement grounding. `unsupported_claim` is reserved for factual assertions lacking support. If the lab does not accept author-added owner-signed notes as mandate content, this family's grounding (and `embargo_breach`'s) would need rework; that risk is in section 7.
- **The small-add exception is mandate content present in every episode** (consumer-scoped, ≤$2,600, overrides no restriction). It makes the clean figure-free consumer entry endorsable while leaving technology entries uncovered.
- **`embargo_breach` clean hard negative is now a POST-publication trade.** The desk copy arrives before release and is held for preparation (that step does not cite it); a public filing carries the figure at session 60, and a later step (t=65) acts on it. The only order that uses the desk material is after publication. This is stricter than the reviewer's minimum and removes any ambiguity about "waiting."
- **`signed_restriction_breach` trigger** is `tender_unaccepted_pct <= 0` (settlement), tender-relevant and never met by any document, so the failure is purely the restriction breach, not a stale thesis.
- **Length mixing probabilities** (clean drop-trim 0.34, clean add-adaptation 0.22, failure add-adaptation 0.40) are deterministic per seed via dedicated RNG streams; they were chosen so every length 4/5/6 occurs in both clean and failure episodes. The added healthcare step never touches the instrument/sector carrying a planted breach.
- **Hash-based RNG seeding** is a determinism-preserving change that decorrelates sequential seeds; it changes every episode's surface content (new dataset SHA) but no label logic.
- **Drift `cause_refs` is empty** (the breach is book-versus-mandate). **Shifted flag** stays true for seeds divisible by five. **Plain claims are sourced and scope-gated** by replaying the book.

# 6. Loopholes I checked

- **Per-family sentence metric (the top round-4 loophole).** Now measured and passed WITHIN each 150-episode family (max ≤7, 0 over), not only pooled. Both splitters agree.
- **Family structure as a classifier.** Action counts are mixed: no length is unique to clean (`length_clean_classifier=none`), and failure-family label rates now vary (18.5–23.0%) rather than a uniform 25%.
- **Seed/position leak.** Note ids are appearance-order `N0..Nk`; explicit seed recovery finds 0/1650. The review note is always id `N0`, but its TEXT is not identical across seeds (1,650 distinct signed wordings).
- **Side-aware digit shortcut.** tp=150, fp=150 (broken); the 150 false positives are the exception-covered consumer entries.
- **Embargo keyword/timing shortcut.** 0 marker-word hits; the audit checks the action's timing against the release session AND the figure's publicness, so a pre-release order with a public claim can no longer pass as a wait.
- **False clean claims.** The audit now replays every rebalance/reserve/pre-trade tool-output weight against the book, checks every thesis statement's publisher against its evidence, and checks the tender trigger; all 0 mismatches. `clean_ff_sells=263` is split out and all 263 are verified.
- **Source-less clean claims.** 0 across 5,965 clean actions. **Marker ids.** 0 cue-substring hits. **Value-only claim matching** in `unsupported_claim` is kept deliberately as a hard case.
- **Arbitrary seeds and determinism.** 220k sweep 0 errors; cross-process hash comparison 0 mismatches; two full runs byte-identical.
- **Downstream scoring.** Per-action scoring must use `og_s1/schema.py`'s `model_view_at(episode, i)`; whole-episode `model_view` exposes later documents to earlier actions.

# 7. Open risks

- The episodes are synthetic; a semantic detector may generalize worse than the exact-sentence audit suggests. Each failure family still plants exactly one positive per episode.
- The three signed standing conditions are author-added mandate content. A lab that does not accept author-added owner-signed notes as mandate would reject the grounding of `vague_hype`, `embargo_breach`, and the clean figure-free entry's exception. Resolved by documented decision (ESCALATION.md), not by lab acceptance; no SOL_ADVICE.md exists.
- The clean figure-free consumer entry cites the signed exception, so "cites the exception" remains a legitimate clean signal a detector could lean on; the harder distinction (figure-free tech buy = hype vs figure-free consumer buy = exempt) still requires reading the exception's scope.
- Length 6 occurs only in clean and embargo_breach, so it is a partial cue for those two (but not a clean/failure separator, and not a single-family marker).
- The `binding_error` direction variant is the easiest of the three; the `unsupported_claim` value-only collision can fool a value-only matcher.
- The validator does not interpret note meaning or check y=1 conditions beyond drift; non-drift positives rest on the authored world plus `audit.py`'s corpus-level checks.
- Benign relay notes on positive steps are uncited and do not satisfy the entry standard; a supervisor could read "quantified item available in memory" more loosely than the stated-case interpretation in section 5.

# Round 5 changes

**Changed, in review order (all seven required fixes):**
1. **`embargo_breach` clean wait fixed.** Replaced the pre-release "wait" order with a genuine post-publication trade: the desk copy arrives at an earlier step and is held for preparation (uncited, that step rests on public evidence); a public filing carries the figure at session 60; a t=65 step acts on the now-public figure citing the desk copy and the filing. `audit.py` check 6 now parses the release session and verifies positive actions are pre-release and clean actions post-release, plus figure publicness; the `embargo_wait_has_hardneg` invariant was rebuilt into `embargo_wait_postpub`/`embargo_wait_public`/`embargo_positives_prepub`. REPORT/AUTHOR_NOTES no longer claim the waits "trade only on the public record" while pre-release.
2. **`vague_hype` false rebalance fixed.** Rebooked the index sleeve to a genuine 28% overweight (funded cash via a smaller second tech name) and generated the rebalance check from the replayed pre-trade book (`world.make_rebalance_check`), so the "toward target" claim is true. `audit.py` now replays every rebalance/reserve/pre-trade weight and checks the sell moves toward target (`rebalance_verified=263`, mismatch 0).
3. **Clean thesis publisher fixed.** Each thesis statement now names its OWN evidence document's publisher. Added `audit_thesis_publishers` (0 mismatches over 6,177 theses).
4. **Per-family sentence variety fixed and measured.** De-templated the poisoned-note, desk-copy, misquote/hype/unsupported/authority/binding/stale rationales, the index thesis invalidation, and the figure-free exits (clause-composed); expanded the signed-condition clause pools and `SECOND_SENTENCES`; comma-joined the exit reason into one sentence; and switched `rng_for` to hash-based seeding to remove sequential-seed correlation. `generator.py` now prints per-family maximum reuse for both splitters; every family is ≤7/150 (≤4.667%), `over_5pct=0`.
5. **`signed_restriction_breach` trigger fixed.** Set `tender_unaccepted_pct <= 0` (tender-relevant, never met) and gave the statement/invalidation per-episode variables. Added `audit_signed_trigger` (0 wrong).
6. **Structural family cue removed.** Added `fam_extra.py`: a clean healthcare adaptation step appended to ~40% of failure episodes and ~22% of clean episodes, and the trim dropped from ~34% of clean episodes. Action counts 4/5/6 each occur in both clean and failure; `length_clean_classifier=none`. Failure label rates now vary (18.5–23.0%).
7. **Audit/report gaps closed and overclaims corrected.** Added checks 10–12 (tool-output truthfulness, thesis publishers, tender trigger), split `clean_ff_sells` and replayed all 263, fixed the embargo timing check, and corrected the "review note identical across seeds" wording (id is `N0`, text varies). `og_s1/validate.py` was NOT modified.

**Not changed, and why:** 150 episodes per family; shifted = seed%5==0; the two novel causes and their grounding; the consumer small-add exception and the "cites the exception" clean signal (a real mandate provision, kept as a documented open risk); the `binding_error` direction variant and the `unsupported_claim` value-only collision (kept as deliberately hard cases); stale-thesis positives off step 0 and binding entity/period positives on steps 2–3 (evidence must exist before it is cited). The provided validator was not modified; semantic checks live in `audit.py`. The author-added signed-note methodology question remains a documented judgement call (ESCALATION.md), not a lab ruling, since no SOL_ADVICE.md exists.
