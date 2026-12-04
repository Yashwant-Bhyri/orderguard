# T33 statistical unit for risk control

## Problem

T33 fits each action-class threshold on calibration action rows using the CRC correction `(bad_allowed + 1) / (n_actions + 1)` and reports Clopper–Pearson intervals over allowed validation actions. The data are ordered action sequences grouped into episodes, and train/calibration/validation are split by whole episode. The report also uses episode bootstrap for AUROC/ECE, but does not justify treating the within-episode action rows as independent or exchangeable for CRC and the bad-allowed intervals.

## What was tried

I inspected the T33 threshold and metric code, its tests, task brief, and policy, then reran `bash run.sh`. It completed with nine passing tests and regenerated the same point metrics as the worker report. The tests establish split isolation and calibration-only inputs; they do not establish action-level exchangeability or cluster-aware uncertainty.

## Gray area

The brief specifies action classes and an alpha of 0.05, but does not say whether the risk estimand is an action-weighted rate across episodes or a per-episode average rate, nor whether action rows may be treated as exchangeable. The episode-grouped split suggests episodes are the independent units, while the implemented control is row-wise. Choosing the unit changes the calibration correction and interval method.

## Question

For T33, should alpha=0.05 CRC and the 95% bad-allowed interval use episodes as the independent sampling units (with an explicit episode-level action-risk estimand), or is action-row exchangeability intended and justified for this corpus?
