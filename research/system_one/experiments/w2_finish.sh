#!/bin/zsh
# Finish wave 2 after the Codex usage limit cut it short on 2026-11-30: judge what is missing, sort, rerun E4-L2.
R=data/rs_runs/W2
for c in E3-L2 E5-L2 E8-L0r2; do
  python3 -m rsworld.judge --run $R/$c --missing > $R/$c.judge2.out 2>&1
  python3 -m rsworld.classify --run $R/$c > $R/$c.classify.out 2>&1
  echo "$(date '+%F %T') $c re-judged" >> $R/progress.log
done
echo "$(date '+%F %T') re-judging done" >> $R/progress.log
