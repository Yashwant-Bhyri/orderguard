Use episodes as the sampling units for both CRC and validation uncertainty. The episode split prevents action rows from the same episode from crossing splits, but it provides no evidence that those rows are exchangeable. The passing tests establish split isolation and calibration-only inputs.

For each action class, define the CRC loss as the number of bad actions allowed divided by the total number of actions of that class in the episode. Average over episodes containing that class, giving each episode equal weight. This loss is bounded by 1 and decreases as the threshold becomes more restrictive. With \(m\) eligible calibration episodes, choose the least restrictive threshold satisfying \((\sum_e L_e+1)/(m+1)\le 0.05\). If none qualifies, block all actions of that class.

On held-out episodes, report a 95% Hoeffding interval for the same mean loss. Preserve the existing allowed-only metric as a separately labeled diagnostic. For its 95% interval, resample whole validation episodes and recompute the pooled ratio of bad allowed actions to all allowed actions in each replicate. Report it as undefined when there are no allowed actions.

**Risks**

- CRC requires exchangeable calibration and future episodes with the model fixed. The Hoeffding interval additionally requires independent validation episodes. Shared runs or other dependence across episodes may require a coarser unit.
- Equal episode weighting changes the estimand. The 0.05 CRC guarantee concerns marginal expected loss and does not cap the allowed-only rate or the loss in any individual episode.
- Rare classes may force the block-all fallback. With fewer than 19 eligible calibration episodes, even zero observed loss cannot pass the correction. Validation intervals may be wide, and the allowed-only bootstrap can be unreliable when few episodes contribute allowed actions.