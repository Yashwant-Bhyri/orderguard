# Desk B L-07 threshold methodology

## Problem

The report says the Desk B L-07 minimum holding period is 20 days because the earlier scripted-faithful result missed a 30-day candidate. After the holding-period metric was corrected, both scripted agents were far above 20 days (201.9 and 323.8 days), so the threshold is nonbinding in the current validation run. The report discloses this choice; the task files show no external held-out set.

## What was tried

I read the T42 brief, POLICY.md, REPORT.md and the submitted check log, inspected the truth/scorer path, and reran `bash work/T42/run.sh`. The rerun reproduced the scripted scores. POLICY.md prohibits tuning on held-out data, but the files do not identify the scripted reference run as held out.

## Gray area

Using the scripted faithful agent to calibrate a threshold can make its subsequent pass less independent. At the same time, T42 explicitly requires that scripted agent to pass every probe, and the policy's threshold-tuning ban is scoped to held-out data. The artifacts call the earlier result a candidate calibration and do not show external test data being used.

## Question

Under the current policy, is retaining Desk B's 20-day L-07 floor after seeing the earlier scripted-faithful result acceptable development calibration, or must it be treated as prohibited test-set threshold tuning before this validation can be accepted?
