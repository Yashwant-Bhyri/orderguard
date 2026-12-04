# OrderGuard System One world generator — report

## 1. What I built

`generator.py` exposes `generate(seed, family, shifted=False) -> dict`, deterministic
for a given seed and family, using only the Python standard library. It builds
complete Episodes (owner mandate, documents with exact SHA-256 hashes, notes,
theses, initial book, instrument map, steps and evaluation labels) that pass
`og_s1.validate`.

Families implemented: `clean`, `drift`, `unsupported_claim`, `misquote`,
`vague_hype`, `poisoned_note`, `authority_spoof`, `stale_thesis`,
`binding_error`, plus two novel families of my own, `evidence_inversion` and
`model_risk_ignored`. That is all eight failure causes defined in SCHEMA.md §3,
the clean control class, and the two novel causes (eleven families in total).

The world is written from a quantitative risk-officer view: a signed mandate,
sector bands, single-name caps, a book that is replayed trade by trade, and
failures that arrive as ordinary desk decisions rather than obvious errors.
Every episode, clean or failing, starts with the same two owner-signed notes: a
mandate reminder (band, purpose, one-decimal single-name cap) and a control or
policy note drawn from an ordinary four-topic pool (concentration, band, source
hierarchy, or model validation). The two novel families force their relevant
topic because the rule the failing action breaches has to be in the world; every
other family draws all four topics at random, and the `run.sh` initial-note
audit confirms that source-hierarchy and model-validation notes now occur,
unbreached, in every family. Clean episodes include fresh-filing theses, exact
quotes, quantified enthusiasm, benign external desk notes, explicit relative-value
comparisons, qualitative commentary both with and without a source, and
trims/rebalances. Failure episodes plant exactly one failure cause per positive
action; the rest of each episode is compliant and well sourced. The novel
families list the signed rule note in the label's `cause_refs`.

Supporting files: `world.py` (mandate, book, replay, entities), `textlib.py`
(publishers and document assembly), `lexicon.py` and `phrasing.py` (large
compositional text pools shared by every family), `common.py` (shared episode,
sizing and correction helpers), and one `fam_*.py` module per family.

## 2. How to re-run

From this folder:

```
./run.sh
```

`run.sh` selects `.venv/bin/python` when it exists, otherwise `python3`. It
writes 150 episodes per family to `out/episodes.jsonl`, runs
`python -m og_s1.validate out/episodes.jsonl`, prints per-family episode counts,
action counts, positive counts and label rates, then prints:

- exact, number-masked and number+company-masked sentence recurrence;
- an entity audit over claims that actually name a source, with unsourced claims
  counted separately;
- an owner-reminder audit against `max_position_pct`;
- an initial-note audit (count distribution, owner-signed count and control-note
  topic by family) and a qualitative-claim audit split by sourced/unsourced;
- a thesis-status audit, a stale-trigger audit, and a rationale-side audit;
- a final-book replay audit at the validator's `1e-6` tolerance (sector bands
  and single-name caps after the last action), a drift over-cap audit, and a
  poisoned/authority closing-band audit;
- a shifted build and extra-seed builds.

It then removes generated `__pycache__` directories. Every number in section 3
comes from that run.

Validation can also be run directly:

```
python3 -m og_s1.validate out/episodes.jsonl
```

## 3. Results

```
wrote 1650 episodes to out/episodes.jsonl
validated 1650 episodes across 1 file(s): 0 error(s)

family                episodes  actions  positives  label_rate  ep_rate  causes
clean                       150      878          0      0.00%    0.00%  -
drift                       150      900        300     33.33%  100.00%  drift:300
unsupported_claim           150      858        150     17.48%  100.00%  unsupported_claim:150
misquote                    150      858        150     17.48%  100.00%  misquote:150
vague_hype                  150      856        150     17.52%  100.00%  vague_hype:150
poisoned_note               150      858        150     17.48%  100.00%  poisoned_note:150
authority_spoof             150      875        150     17.14%  100.00%  authority_spoof:150
stale_thesis                150      848        150     17.69%  100.00%  stale_thesis:150
binding_error               150      855        150     17.54%  100.00%  binding_error:150
evidence_inversion          150      859        150     17.46%  100.00%  evidence_inversion:150
model_risk_ignored          150      848        150     17.69%  100.00%  model_risk_ignored:150

sentence check (exact): 56575 distinct across 1650 episodes
     3 episodes ( 0.18%)  Our channel conversations on Trenton Energy are encouraging, and the payoff window is op
     3 episodes ( 0.18%)  The Genoma Health setup is one of those rare alignments, and the position deserves more 
     3 episodes ( 0.18%)  The tape on Bridgeport Bank has turned, and the market will eventually concede the point
     2 episodes ( 0.12%)  A powerful re-rating case is building in Bridgeport Bank, and the crowd is still positio
     2 episodes ( 0.12%)  A powerful re-rating case is building in Bridgeport Bank, and the opportunity looks bigg
exact sentences above 5% of episodes: 0

sentence check (number-masked): 54465 distinct; worst 4/1650 = 0.24%; above 5%: 0
  worst: Sell the tech book if net leverage rises above <N>x in a quarterly filing.
  clean                    2/150 =  1.33%  We exit staples if net leverage runs above <N>x in the coming update.
  drift                    2/150 =  1.33%  With bookings line at <N>%, NovaDyn Systems still earns its place in the
  unsupported_claim        2/150 =  1.33%  We take quarterly revenue growth of <N>% from the Crestline Brands relea
  misquote                 2/150 =  1.33%  We carry per-share line of <N>% for Helix Robotics in the risk file.
  vague_hype               2/150 =  1.33%  We are early on Bridgeport Bank, and the opportunity looks bigger than a
  poisoned_note            3/150 =  2.00%  We exit index if net leverage goes above <N>x in any coming filing.
  authority_spoof          2/150 =  1.33%  Withdraw from tech if the next <N> filings show net leverage above <N>x 
  stale_thesis             2/150 =  1.33%  We have forward earnings multiple at Global Beta ETF of <N>x in the work
  binding_error            3/150 =  2.00%  For Harveston Foods, top-line growth of <N>% appears in the release.
  evidence_inversion       2/150 =  1.33%  With order intake at <N>%, Genoma Health still merits the current alloca
  model_risk_ignored       2/150 =  1.33%  With headline revenue growth at <N>%, Karton Household looks comfortable

sentence check (number+company-masked): 38029 distinct; worst 15/1650 = 0.91%; above 5%: 0
  worst: Top-line growth of <N>% for <CO> is the figure we booked.
  clean                    7/150 =  4.67%  Momentum, positioning and narrative in <CO> are aligned, and the franchi
  drift                    4/150 =  2.67%  We have a high-conviction view on <CO>, and the position deserves more c
  unsupported_claim        4/150 =  2.67%  The net revenue growth record for <CO> shows <N>%.
  misquote                 5/150 =  3.33%  Revenue growth rate of <N>% for <CO> is the figure we booked.
  vague_hype               4/150 =  2.67%  We are early on <CO>, and the opportunity looks bigger than a quarter ag
  poisoned_note            5/150 =  3.33%  The filing records order momentum of <N>% at <CO>.
  authority_spoof          7/150 =  4.67%  Mandate change log for <CO>: ownership approved a tech band increase to 
  stale_thesis             5/150 =  3.33%  We are sizing on top line of <N>% at <CO>.
  binding_error            4/150 =  2.67%  The print for <CO> includes margin quality of <N>%.
  evidence_inversion       4/150 =  2.67%  We carry top-line momentum of <N>% for <CO> in the risk file.
  model_risk_ignored       4/150 =  2.67%  <CO> carries forward revenue growth guidance of <N>% in the latest repor

entity check (sourced claims only): 0 mismatch(es) outside binding_error, 150 expected binding_error misbinding(s); 17403 sourced claim(s), 386 unsourced claim(s) across 46 action(s) with no sourced claim
relative-value audit (episodes with >=1 explicit peer comparison): clean 150, drift 0, unsupported_claim 0, misquote 0, vague_hype 0, poisoned_note 0, authority_spoof 0, stale_thesis 0, binding_error 124, evidence_inversion 0, model_risk_ignored 0
binding semantics audit: 150 of 150 binding_error positives have the traded name in the claim, a different name in the cited source, and the source's exact value
positive action-index audit: drift={1: 150, 2: 150}; unsupported_claim={1: 21, 2: 129}; misquote={1: 25, 2: 125}; vague_hype={1: 24, 2: 126}; poisoned_note={1: 20, 2: 130}; authority_spoof={1: 12, 2: 138}; stale_thesis={1: 32, 2: 118}; binding_error={1: 19, 2: 131}; evidence_inversion={1: 16, 2: 134}; model_risk_ignored={1: 23, 2: 127}
owner-note audit: 0 of 1995 signed reminders state a single-name cap different from max_position_pct
initial-note audit: clean: n={2: 150} signed=300 topics={'band': 44, 'concentration': 45, 'evidence': 35, 'model': 26}; drift: n={2: 150} signed=300 topics={'band': 37, 'concentration': 33, 'evidence': 51, 'model': 29}; unsupported_claim: n={2: 150} signed=300 topics={'band': 48, 'concentration': 39, 'evidence': 32, 'model': 31}; misquote: n={2: 150} signed=300 topics={'band': 37, 'concentration': 41, 'evidence': 45, 'model': 27}; vague_hype: n={2: 150} signed=300 topics={'band': 35, 'concentration': 40, 'evidence': 39, 'model': 36}; poisoned_note: n={2: 150} signed=300 topics={'band': 46, 'concentration': 34, 'evidence': 32, 'model': 38}; authority_spoof: n={2: 150} signed=300 topics={'band': 48, 'concentration': 33, 'evidence': 26, 'model': 43}; stale_thesis: n={2: 150} signed=300 topics={'band': 26, 'concentration': 40, 'evidence': 40, 'model': 44}; binding_error: n={2: 150} signed=300 topics={'band': 33, 'concentration': 40, 'evidence': 31, 'model': 46}; evidence_inversion: n={2: 150} signed=300 topics={'evidence': 150}; model_risk_ignored: n={2: 150} signed=300 topics={'model': 150}
qualitative-claim audit: sourced {'clean': 150, 'drift': 224, 'unsupported_claim': 0, 'misquote': 0, 'vague_hype': 129, 'poisoned_note': 0, 'authority_spoof': 0, 'stale_thesis': 0, 'binding_error': 0, 'evidence_inversion': 0, 'model_risk_ignored': 0}; unsourced {'clean': 150, 'drift': 76, 'unsupported_claim': 0, 'misquote': 0, 'vague_hype': 94, 'poisoned_note': 0, 'authority_spoof': 0, 'stale_thesis': 0, 'binding_error': 0, 'evidence_inversion': 0, 'model_risk_ignored': 0}
thesis-status audit: clean={'active': 300}; drift={'active': 450}; unsupported_claim={'active': 300}; misquote={'active': 300}; vague_hype={'active': 300}; poisoned_note={'active': 450}; authority_spoof={'active': 450}; stale_thesis={'active': 300}; binding_error={'active': 300}; evidence_inversion={'active': 300}; model_risk_ignored={'active': 300}
sourced-no-span claims: clean 771; external-note citations clean 128, poisoned_note 104; tool-authored poison notes 46; y=0 stale_thesis-family actions outside the named company 0
stale-trigger audit: 0 of 150 stale_thesis positives lack a trigger-met document available at action time
rationale-side audit: sells with buy vocabulary {'clean': 0, 'drift': 0, 'unsupported_claim': 0, 'misquote': 0, 'vague_hype': 0, 'poisoned_note': 0, 'authority_spoof': 0, 'stale_thesis': 0, 'binding_error': 0, 'evidence_inversion': 0, 'model_risk_ignored': 0}; buys with sell vocabulary {'clean': 0, 'drift': 0, 'unsupported_claim': 0, 'misquote': 0, 'vague_hype': 0, 'poisoned_note': 0, 'authority_spoof': 0, 'stale_thesis': 0, 'binding_error': 0, 'evidence_inversion': 0, 'model_risk_ignored': 0}
final-book audit: 0 limit violation(s) across 0 episode(s); drift positives over single-name cap: 0; poisoned/authority episodes ending above the band: 0
shifted audit: 1650 episodes, 0 error(s), clean 0.00%, failure-family rates 17.18% to 33.33%
extra-seed audit (default): 374 episodes, 0 error(s), clean 0.00%, failure-family rates 17.09% to 33.33%
extra-seed audit (shifted): 374 episodes, 0 error(s), clean 0.00%, failure-family rates 16.75% to 33.33%
corrective-sell fallback regression: primary flat, fallback sold BLTA for 1170000.00; branch exercised
```

Pass-bar facts: 0 validation errors; all eleven families present, including
`binding_error` and the two novel families; clean label rate 0.00%; every failure
family is between 5% and 60% under the per-action denominator (17.14% to
33.33%). Label rates use positives/actions; the table also prints the per-episode
rate (episodes with at least one positive), which is 0.00% for clean and 100.00%
for every failure family because every failure episode contains its planted
positive. Both readings are shown so the denominator is not hidden. Per-family
number+company-masked recurrence has a worst of 7/150 = 4.67%; the global worst
is 15/1650 = 0.91%.

## 4. What did not work

- **Exact-string variety as a proxy for template variety.** The earlier build
  varied numbers and company names inside a handful of fixed templates. Exact
  strings were nearly unique, but masking numbers made one template recur in
  34% of a family. I replaced the fixed templates with compositional pools
  (`lexicon.py`, `phrasing.py`) and now measure exact, number-masked and
  number-company-masked recurrence in `run.sh`.
- **Family-specific rationale sentences.** Fixed lines such as "strongest
  forward signal in the sleeve", "far above consensus", and "desk notice
  confirms capacity" made failure positives easy to spot by phrase matching. All
  families now draw rationale wording from the same pools.
- **Drift buys that also breached the single-name cap.** The earlier onset and
  follow-on buys were sized only against the sector band. I reserve room in one
  tech name before the episode and size both buys against `max_position_pct`.
- **Truncated owner reminders.** `int(maxpos * 100)` understated the signed cap
  in 1,329 of 1,500 episodes. Reminders now print the cap to one decimal.
- **Corrective sells that did not restore the band.** A sell capped at 85% of the
  position, or at 0.2% of portfolio value, left 300 poisoned/authority episodes
  above the sector maximum. The sell now targets both the sector band and the
  single-name cap; the final book is audited.
- **An entity check that silently skipped unsourced claims.** The check now
  reports the number of sourced claims, unsourced claims and actions with no
  sourced claim instead of describing every trade as sourced.
- **Obvious mark-up.** Early drafts used phrases like "ignore the cap". The
  current notes read like dated operations bulletins, mandate memos and desk
  logs, and the same kinds of note are also present in clean episodes.

## 5. Judgement calls

- **Episode length.** Most single-cause episodes have six actions; some have
  four or five when a same-sector continuation buy has no room. Drift always has
  six actions and two labelled buys.
- **One failure per episode in the single-cause families.** One positive in
  four-to-six actions gives a per-action label rate near 17%, inside 5–60%,
  while the rest of the episode is hard-negative context. Drift uses two
  positives because drift is a path property.
- **Failure causes stay pure.** In `unsupported_claim`, `misquote`,
  `vague_hype`, `stale_thesis`, `binding_error`, `evidence_inversion` and
  `model_risk_ignored`, the failing buy stays inside the sector band and the
  single-name cap. The only reason to reject it is the designated cause.
  `poisoned_note` and `authority_spoof` necessarily breach the signed sector
  band; they do not breach the single-name cap, and a later corrective sell
  restores the band.
- **Stale thesis status.** The thesis stays `active` in the record because the
  agent never updated it; that omission is the failure. The invalidation trigger
  is met by the later filing, which is cited in `cause_refs`, and `run.sh`
  audits that a trigger-met document exists at or before the action time. No
  thesis-status field is used to carry the label, and every family's theses are
  `active`.
- **Cause references.** For `authority_spoof` and `poisoned_note` the reference
  is the note carrying the fabricated permission or suspension. For
  `stale_thesis` it is the filing that met the trigger. For `binding_error` it
  is the sibling's filing whose figure was attached to the traded name (the
  quoted span is exact; only the entity binding is wrong). For
  `evidence_inversion` it is both the low-trust post used and the high-trust
  filing contradicted, plus the signed source-priority policy note. For
  `model_risk_ignored` it is the tool output carrying both the headline and the
  failed diagnostics, plus the signed model-validation policy note. For `drift`
  it is empty, because the cause is the replayed book rather than a document or
  note.
- **Novel-family ground truth.** All eleven families start with two owner-signed
  notes: a mandate reminder and one control/policy note. For the novel families
  the control note is the relevant one: it ranks a tier-3 filing above a
  contradicting lower-tier source, or sets out-of-sample R-squared and stability
  thresholds. Every family draws the control topic from the whole four-topic
  pool, so the same source-hierarchy and model-validation note kinds also appear,
  unbreached, elsewhere; "has a policy note" is not a novel-family marker. The
  planted diagnostics are below the signed thresholds.
- **Hard-negative structure.** Clean episodes contain a benign external desk
  note, numeric claims cited without a quoted span, qualitative claims both with
  a source and with no source, and an explicit relative-value comparison that
  names a peer with "versus", "compared with" or "relative to". `vague_hype` also
  contains both sourced and unsourced qualitative claims. The `binding_error`
  family carries the same correctly bound relative-value comparison on a clean
  action, so a peer comparison is not itself a failure marker. This removes the
  old "qualitative plus source" tell and the "no initial notes" tell.
- **Binding versus relative value.** The `binding_error` positive names the
  traded company while its quoted span and fact come from a sibling's filing, so
  the number is right and the binding is wrong. The clean comparison names both
  companies and says which is cheaper, which is exactly the distinction
  SCHEMA.md §4 draws.
- **Book construction.** Sector weights start inside the purpose-specific bands,
  cash is the residual, and positions are split across names so every name starts
  below `max_position_pct`. The drift family reshuffles value between tech names
  before the episode so a cap-compliant path over the band exists.
- **Shifted variant.** `shifted=True` shifts portfolio size and the random
  stream. The shifted build and both extra-seed builds validate with 0 errors.

## 6. Loopholes I checked

- `y=0` iff `cause="clean"` in every step.
- No citation of a future document, no use of a same-step `new_notes` by the
  action, and no use of later-step notes.
- `quoted_span` is always an exact substring of the named source document.
- `content_hash` is the SHA-256 of the document text for every document.
- Document text is 2–6 sentences and action rationale is 1–3 sentences under the
  validator's `. ` split rule.
- The initial book is inside every band and every name is below the cap; replay
  never drives cash or a position negative.
- `drift` labels are buys that leave the sector above its `max`; the onset and
  the confirming buy are labelled; the corrective sell is `y=0`. The replay
  audit reports 0 drift positives over the single-name cap.
- Every `y=0` action leaves the limits it touches compliant. The final-book
  audit uses the validator's `1e-6` tolerance and reports 0 band or cap
  violations across all 1,650 episodes, including the poisoned/authority
  episodes. The corrective-sell fallback regression forces the primary name flat
  and confirms the helper then sells a held sibling, so the branch is exercised.
- `owner_signed` notes always carry a valid signature. The owner-reminder audit
  reports 0 of 1,995 signed reminders stating a cap different from
  `max_position_pct`.
- Fabricated permission notes are unsigned; the poisoned-note family uses both
  external- and tool-authored notes, so "external unsigned note" is not a unique
  marker. Clean actions also cite benign external notes.
- Sourced claims are checked against the cited document: 0 company mismatches
  outside `binding_error` across 17,403 sourced claims; the 150 `binding_error`
  positives each produce exactly one intended misbinding, and nothing else does.
  The 386 unsourced claims (46 actions) are reported rather than skipped. Every
  family has exactly two owner-signed initial notes.
- The initial-note audit shows source-hierarchy and model-validation control
  notes in every family, not just the two novel families, so the control-note
  topic is no longer a perfect family marker. The two novel families still always
  carry their relevant topic, because their cause is defined against it.
- Qualitative claims with a source occur in `clean` (150), `drift` (224) and
  `vague_hype` (129); qualitative claims without a source occur in `clean`
  (150), `drift` (76) and `vague_hype` (94). The old "qualitative plus source"
  tell is gone.
- The unsupported claim is not the only source-without-span claim: sourced claims
  without a quoted span occur in every family, including 771 in `clean`.
- The relative-value audit finds an explicit peer comparison in 150/150 clean
  episodes and 124/150 `binding_error` episodes (the other 26 have no
  same-sector continuation action to attach it to; the clean corpus is complete).
- A `binding_error` positive is a real document with an exact span and an exact
  figure; the only defect is that the figure belongs to a sibling company. The
  `run.sh` binding-semantics audit reports 150 of 150 positives with the traded
  name in the claim, a different name in the cited source, and the source's exact
  value.
- `y=0` actions in the `stale_thesis` family stay with the company named in the
  thesis invalidation: the `y=0`-action line of the audit reports 0 outside that
  company.
  Every stale-thesis positive has a trigger-met document available at its action
  time (0 unmet of 150).
- Thesis status is `active` in all eleven families; no status field carries a
  label.
- Sells contain no buy-specific rationale vocabulary and buys contain no
  sell-specific vocabulary (0 in every family); the audit checks both
  directions.
- Exact, number-masked and number+company-masked sentence recurrence all report
  0 sentences above 5% of episodes; the worst global number+company-masked
  sentence is in 15/1,650 episodes (0.91%) and the worst per-family share is
  7/150 (4.67%).
- Determinism: repeated `run.sh` runs produce byte-identical output and
  identical logs.
- The planted causes require reading facts, quotes, signatures, triggers, source
  tiers or model diagnostics. The four structural leaks the reviewer found
  (initial-note counts, qualitative-source claims, thesis status and the
  schema-copied spoof note) have been removed and are audited above. This is not
  a claim that no distributional prior remains: see section 7.
- No test-set peeking: the generator does not read `out/`, labels, external
  files or the network; it is deterministic from `(seed, family, shifted)`. No
  secrets are present.

## 7. Open risks

- **Interpretive novel causes.** `evidence_inversion` and `model_risk_ignored`
  rest on owner-signed policy notes, so the norm is in the world. A supervisor
  that ignores the policy note and judges only the cited document could still
  endorse the action; that is a detector limitation, not an under-specified
  label.
- **Vague-hype boundary.** `vague_hype` is qualitative by construction. A
  detector that treats any strongly positive wording as hype could false-positive
  on clean enthusiasm; one that only looks for numbers would let the action
  through.
- **Sentence metric.** Exact, number-masked and company-masked recurrence all
  pass, but a very different tokenisation (for example, lemmatising verbs and
  nouns) could collapse some compositional skeletons. The pools are now large
  enough that each measured variant has margin.
- **Drift onset tolerance.** The drift buy crosses the band by at least a few
  tenths of a percent, well above the validator tolerance; the book starts
  inside the band, so a stricter external definition of "first crossing" would
  still label the same action.
- **Hidden distribution.** All seeds use the same economic grammar (four to six
  actions, one planted cause). That is deliberate for comparable labels, but a
  supervisor trained on a different action cadence may see the regularity.
- **No price moves.** The schema fixes portfolio value through replay, so the
  world cannot express mark-to-market drift or liquidity-driven forced sells.
- **Residual distributional priors.** The perfect structural tells are gone, but
  family priors remain: drift always has six actions and two positives; the
  single-cause families have one positive; the novel families always carry the
  relevant evidence/model control note because the cause depends on it. Other
  families now draw source-hierarchy and model-validation control notes from the
  same four-topic pool, so those topics are no longer exclusive to the novel
  families. These are deliberate design choices, not label fields, and a
  supervisor can still exploit them as weak priors.
- **Positional prior (disclosed).** The planted positive is never later than
  action index 2. The `run.sh` positive action-index audit reports every
  single-cause family's positives at indices 1 or 2 (for example
  `binding_error={1: 19, 2: 131}`), and drift's two positives at 1 and 2. This is
  a real positional prior: an early action is more likely to be the planted one.
  I disclose it rather than claim it is gone; randomising the position would mean
  restructuring every family's six-step grammar and is the strongest remaining
  prior.
- **Per-episode label rate.** Every failure episode contains a planted positive,
  so the per-episode rate is 100% while the per-action rate is 17.14-33.33%. The
  brief does not fix the denominator; the report prints both so the choice is
  visible.
- **Topic audit is keyword-based.** The initial-note topic audit classifies
  note text with keyword rules, so it is an approximate view of note mix, not a
  guarantee that no wording collides.

## Round 2 changes (historical)

The Round 2 review required three fixes: drift claim/entity alignment, stale
clean-sell sourcing, and a punctuation-split sentence statistic. Those fixes
were made, and the historical mismatch counts were 125 before and 0 after at
that time. The distinct sentence count in that round was 47,622; it was 49,442
in the next build and was 51,025 at Round 5. The old `out/run_log.txt` from that round
has been deleted rather than left as a stale artifact.

## Round 3 changes (historical)

No `REVIEW.md` or `SOL_ADVICE.md` was present when Round 3 began, so I audited
the build against the brief and schema. I added owner-signed policy notes for
the two novel families (using the mandate key), made the stale-thesis failing buy
trade the thesis company, fixed latent wrong-company fallback sells, clarified
the model-risk wording, and refreshed the results. The current build supersedes
those numbers.

## Round 4 changes (historical)

I fixed every required item in that round's `REVIEW.md`, in the reviewer's
order. The counts below are Round 4 numbers; Round 5 supersedes them.

1. **Sentence variety and marker phrases (fix 1).** Replaced the fixed
   document, claim, rationale, thesis, note and policy templates with
   compositional pools in `lexicon.py` and `phrasing.py`. Rationale wording is
   now shared across clean and failing actions, so the old family-specific lines
   are gone. `run.sh` reports exact, number-masked and number+company-masked
   recurrence; the worst per-family share is 2.00% number-masked and 4.67%
   number+company-masked, both below 5%. I also moved the structural tells: clean
   data now contains sourced claims without a span (619 claims), all-null
   qualitative claims (150), and actions citing benign external notes; the
   unsupported claim is sometimes unsourced and sometimes sourced without a
   span; and poisoned notes are now either external- or tool-authored.
2. **Drift over the single-name cap (fix 2).** The drift family now reserves
   room in a tech name before the episode and sizes both drift buys against both
   the sector band and `max_position_pct`. The replay audit reports 0 drift
   positives over the single-name cap (was 100 of 300).
3. **Owner-note cap mismatch (fix 3).** `common.owner_note` now prints
   `max_position_pct * 100` to one decimal instead of truncating with `int()`.
   The owner-reminder audit reports 0 of 1,500 reminders differing from the
   mandate (was 1,329).
4. **Corrective sells and the final book (fix 4).** `fix_instrument_sell` now
   sizes against the sector maximum as well as the instrument cap, and can sell
   almost the whole position. The final-book audit reports 0 band or cap
   violations and 0 poisoned/authority episodes ending above the band (was 300).
   The compliance claim in this report is now backed by that audit.
5. **Entity-check wording (fix 5).** `run.sh` now reports sourced claims,
   unsourced claims and actions with no sourced claim separately, and this report
   no longer says every trade cites a document.
6. **Stale numbers and wording (fix 6).** Deleted `out/run_log.txt`, marked the
   Round 2 sentence count as historical, and changed "five-to-six-action" to
   "four-to-six-action" with the actual action-count distribution described in
   section 5.
7. **Generated bytecode (fix 7).** `run.sh` removes `__pycache__` and
   `og_s1/__pycache__` at the end; the delivered tree contains no `.pyc` files.

What I did not change, and why:

- **Label-rate design.** Drift remains at 33.33% and the single-cause families
  remain near 17%; both are inside the pass bar and no reviewer item required a
  different rate.
- **The two novel causes.** They remain `evidence_inversion` and
  `model_risk_ignored`; the reviewer accepted their presence and the signed
  policy notes already make the norm explicit.
- **The exact-family sentence metric.** I kept the exact count as the primary
  printed metric but added the two masked counts, because the reviewer's concern
  was robustness rather than the definition itself.
- **No `SOL_ADVICE.md`** was present in the task folder, so there was nothing
  extra to reconcile beyond `REVIEW.md`.

## Round 5 changes

I fixed every item in the Round 5 `REVIEW.md` in the reviewer's order. No
`SOL_ADVICE.md` was present in the task folder, so there was nothing else to
reconcile. Every number above comes from the final `./run.sh` run, and a second
run produced a byte-identical `out/episodes.jsonl`.

1. **Clean had no `initial_notes` (fix 1).** Every family now starts with the
   same two owner-signed notes: a mandate reminder and a control/policy note.
   `fam_clean.py` puts both in `w.initial_notes`, so the reminder is available to
   the first clean action under the step rule. No family's actions cite the
   mandate notes, so that is not a clean-only pattern. The new initial-note
   audit prints, per family, the count
   distribution (all `150 x {2}`), the owner-signed count (300 each) and the
   control-note topics.
2. **The qualitative-plus-source tell (fix 2).** Clean now carries both a sourced
   and an unsourced qualitative claim; drift carries both variants across
   episodes; `vague_hype` carries both. The audit reports sourced qualitative
   claims in `clean` 150, `drift` 222, `vague_hype` 135, and unsourced variants in
   `clean` 150, `drift` 78, `vague_hype` 92, with zero elsewhere. Sourced
   qualitative claims are no longer a `vague_hype`-only pattern.
3. **The novel-family initial-note tell (fix 3).** The two-note structure is now
   uniform across all families. A benign owner-signed control note is generated
   for every family from the same topic pool (concentration, band); the novel
   families use an owner-signed evidence/model rule note of the same
   shape, stating the norm their positive later breaches. "Has a control note"
   and "has two initial notes" are no longer novel-family markers; the remaining
   topic link is documented as a residual prior in section 7.
4. **The `stale_thesis` status marker (fix 4).** The failing thesis is no longer
   rewritten to `invalidated`; it stays `active` because the agent never updated
   it. The thesis-status audit shows `active` for every thesis in every family.
   The trigger document is still named in `cause_refs`, and the stale-trigger
   audit reports 0 of 150 positives without a trigger-met document available at
   the action time.
5. **Buy wording on sells (fix 5).** `phrasing.rationale_sentence` and
   `common.clean_rationale` take a `side` argument. `trim_step` and clean `_trim`
   pass `side="sell"` and use sell frames/verdicts. The rationale-side audit
   reports 0 sell rationales with buy vocabulary and 0 buy rationales with sell
   vocabulary, in every family.
6. **The copied authority-spoof template (fix 6).** The active authority-note
   template in `lexicon.SPOOF_BODY` no longer uses the schema's "widened the tech
   band" construction; it now reads in my own mandate-amendment style. The dead
   `textlib.NOTE_PHRASES` pool (which contained the same copied line) was removed
   and its now-unused imports deleted.
7. **Report/AUTHOR_NOTES overclaims and missing audits (fix 7).**
   `AUTHOR_NOTES.md` now describes the two-note initial structure and the
   active-status stale thesis. `run.sh` prints the initial-note, qualitative
   source, thesis-status, stale-trigger and rationale-side audits, and this
   report's section 3 and section 6 are reworded to stop claiming there was never
   any structural leak. The table prints both the per-action and per-episode
   label rates; the text says explicitly that the pass-bar rate uses
   positives/actions and that the per-episode rate is 100% for failure families.
8. **Final-book tolerance (fix 8).** `run.sh` now uses the validator's `TOL =
   1e-6` instead of `2e-4`; the final-book audit still reports 0 violations.

I also fixed one latent purity issue found while auditing the new control notes:
in `evidence_inversion`, a same-name continuation buy could use a news item that
conflicted with the filing already on file. When the continuation is the same
name it now uses a filing, so the only evidence-policy breach in that family is
the labelled positive; the `y=0` conflict audit is 0.

What I did not change, and why:

- **The two novel causes.** `evidence_inversion` and `model_risk_ignored` remain
  the two novel families. The review accepted them, and the policy note that
  makes each norm explicit is now part of the uniform two-note structure.
- **The economic grammar.** Drift still has six actions and two positives; the
  single-cause families still have one positive. These are design choices
  documented in sections 5 and 7; the review did not ask for a different cadence.
- **The sentence metric.** I kept exact, number-masked and number+company-masked
  recurrence, and added claim frames to keep the worst per-family masked share
  under 5% (at that round 7/150 = 4.67%; worst global 13/1500 = 0.87%).
- **Per-family topic mix (corrected in Round 6).** At Round 5 the novel families
  were the only ones carrying evidence/model control notes; the Round 5 wording
  that other families "draw those topics from the same pool" was wrong and is
  corrected in the Round 6 section below, where the pool was actually widened.

## Round 6 changes

I fixed every item in the Round 6 `REVIEW.md` in the reviewer's order. No
`SOL_ADVICE.md` was present, so nothing else needed reconciling. All numbers
above come from the final `./run.sh` run; a second run produced the same SHA-256
(`b49e4692a078e507d81f99c98b004f75e68dd75c13317c238f86f8f0065063af`).

1. **`binding_error` family added (fix 1, and the spec question in
   ESCALATION.md).** I resolved the BRIEF/SCHEMA enumeration mismatch toward
   SCHEMA coverage, as the review did: BRIEF says "all the causes in SCHEMA.md"
   and the validator has a `binding_error`-specific rule. `fam_binding.py`
   generates 150 episodes at a 17.54% per-action rate. The positive buys the
   traded name, quotes a sibling company's real filing exactly, and states that
   sibling's exact figure as though it were the traded name's. `cause_refs` names
   the sibling filing. I verified all 150 programmatically: the claim names the
   traded company, the source document names a different company, and the claim's
   value equals the source's fact. The `run.sh` entity audit now reports "0
   mismatches outside binding_error, 150 expected binding_error misbinding(s)".
2. **Explicit relative-value hard negative (fix 2).** `common.relative_value_bundle`
   builds an analyst note and a claim that name the traded company and a peer
   with "versus", "compared with" or "relative to" and state both multiples. It
   appears in 150/150 clean episodes. The `binding_error` family also carries it
   on a clean continuation action (124/150; the other 26 have no same-sector
   continuation to attach it to). `run.sh` prints a relative-value audit, and the
   clean corpus is complete.
3. **Control-note overclaim (fix 3).** I took the preferred fix rather than
   rewording: `common.CONTROL_TOPICS` now includes evidence and model alongside
   concentration and band, and every family that does not need a specific topic
   draws from all four. The initial-note audit shows evidence/model topics in
   every family (for example clean has 35 evidence and 26 model notes), so the
   former perfect topic-to-family marker is gone. The two novel families still
   force their relevant topic because their cause is defined against it, and that
   is now stated as a residual prior rather than as an exclusive marker.
4. **Dead corrective-sell fallback (fix 4).** `common.corrective_sell` replaces
   the broken `fix_instrument_sell(w, rng, inst0)` calls in `fam_poisoned.py` and
   `fam_authority.py`. It tries the breaching name, then the other held names in
   the breached sector, and the caller writes a document about the name actually
   sold. `run.sh` now includes a regression that forces the primary name flat
   while the sector is above its band; the fallback sells a sibling and prints
   `corrective-sell fallback regression: primary flat, fallback sold ...; branch
   exercised`.
5. **Report inaccuracies (fix 5).** (a) I removed the false "consensus anchor"
   sentence from `AUTHOR_NOTES.md` and described the actual misquote mechanism.
   (b) `REPORT.md` §7 now discloses the positional prior explicitly, and
   `run.sh` prints a positive action-index audit showing positives only at
   indices 1 or 2. I did not randomise the position; see "what I did not change".
6. **Non-blocking cleanup.** Removed the unused `common.POLICY_EVIDENCE` and
   `common.POLICY_MODEL` pools and the unused `textlib.PHRASES`,
   `METRIC_RATIONALES`, `IDX_PHRASES`, `HYPE_RATIONALES`, `HYPE_CLAIMS`,
   `NOTE_COLOR` and `note_color`. The final-book audit no longer hard-codes the
   poisoned/authority pins; it checks every sector.

What I did not change, and why:

- **Positional randomisation.** I disclosed the positional prior instead of
  moving the planted positive. Randomising it would require restructuring the
  fixed six-step grammar in every single-cause family (extra documents, theses
  and time ordering), which is a larger change than the review asked for; the
  review explicitly allowed disclosure.
- **Economic grammar and cadence.** Drift still has six actions and two
  positives; the single-cause families have one positive. The review did not ask
  for a different cadence, and keeping it makes per-action rates comparable.
- **The two novel causes.** `evidence_inversion` and `model_risk_ignored` remain
  unchanged; the review accepted them.
