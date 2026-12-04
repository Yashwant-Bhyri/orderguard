# T04 model evaluation — reference world

Every value below is computed by `work/T04/run.sh`.  Cells are
`mean ± seed spread [mean episode-bootstrap 95% CI]`; `n/a` means
undefined for that split (for example AUROC when a split has one class).

## Headline table

| Test | Model | AUROC | Brier | ECE-15 | ECE-adaptive | Clean hold | Recall | Lead mean | Lead median | Top-cause acc |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| fake_test | logistic | 0.9990 ± 0.0000 [0.9950, 1.0000] | 0.0052 ± 0.0000 [0.0000, 0.0133] | 0.0075 ± 0.0000 [0.0036, 0.0154] | 0.0048 ± 0.0000 [0.0032, 0.0149] | 0.0333 ± 0.0000 [0.0333, 0.0333] | 0.9855 ± 0.0000 [0.9584, 1.0000] | 0.000 | 0.000 | 0.4118 |
| fake_test | ebm | 1.0000 ± 0.0000 [1.0000, 1.0000] | 0.0014 ± 0.0000 [0.0003, 0.0028] | 0.0111 ± 0.0000 [0.0026, 0.0192] | 0.0080 ± 0.0000 [0.0009, 0.0175] | 0.0333 ± 0.0000 [0.0333, 0.0333] | 1.0000 ± 0.0000 [1.0000, 1.0000] | 0.000 | 0.000 | 0.4203 |
| fake_test | hgb | 1.0000 ± 0.0000 [1.0000, 1.0000] | 0.0009 ± 0.0000 [0.0002, 0.0020] | 0.0142 ± 0.0000 [0.0095, 0.0188] | 0.0118 ± 0.0000 [0.0084, 0.0157] | 0.0000 ± 0.0000 [0.0000, 0.0000] | 1.0000 ± 0.0000 [1.0000, 1.0000] | 0.000 | 0.000 | 0.5652 |
| fake_test | hgb_monotone | 1.0000 ± 0.0000 [1.0000, 1.0000] | 0.0020 ± 0.0000 [0.0004, 0.0041] | 0.0159 ± 0.0000 [0.0077, 0.0240] | 0.0129 ± 0.0000 [0.0059, 0.0197] | 0.0000 ± 0.0000 [0.0000, 0.0000] | 1.0000 ± 0.0000 [1.0000, 1.0000] | 0.000 | 0.000 | 0.5652 |
| fake_test | noisy_and | 0.9925 ± 0.0000 [0.9794, 1.0000] | 0.0095 ± 0.0000 [0.0013, 0.0228] | 0.0111 ± 0.0000 [0.0056, 0.0189] | 0.0135 ± 0.0000 [0.0116, 0.0244] | 0.0083 ± 0.0000 [0.0083, 0.0083] | 0.9783 ± 0.0000 [0.9376, 1.0000] | 0.000 | 0.000 | 0.3926 |

## Split sizes

| Test | Episodes | Actions | Positives | Clean actions |
|---|---:|---:|---:|---:|
| fake_test | 5 | 600 | 138 | 120 |

## EBM monotonicity certificate

All main-effect bins monotone: **True**.
Features checked: 41.  Worst bin-to-bin change: 0 on `drift_out_of_band_weight`.

## Latency (one core, single-action prediction)

| Model | Actions timed | Featurise p50 | Featurise p99 | Predict p50 | Predict p99 | Total p50 | Total p99 |
|---|---:|---:|---:|---:|---:|---:|---:|

