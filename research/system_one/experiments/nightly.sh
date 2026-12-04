#!/bin/zsh
# One unattended lab cycle: more repeated runs, judge anything unjudged, sort, replay the product checks, rebuild the
# status page, and raise an alert on anything that went wrong. Every step is safe to rerun.
# Run from research/system_one with OG_ENV_FILE set:   zsh experiments/nightly.sh [runs_per_level]
# Results: data/rs_runs/W2b, experiments/out, STATUS_LIVE.md; alerts in experiments/out/ALERTS.log.
set -u
N=${1:-2}
ALERTS=experiments/out/ALERTS.log
mkdir -p experiments/out
stamp() { date '+%F %T'; }
alert() { echo "$(stamp) $*" >> $ALERTS; osascript -e "display notification \"$*\" with title \"System One lab\"" 2>/dev/null || true; }

# 1. more complete runs per level (each chain replaces runs whose agent stopped early)
for lv in L0 L2 L9; do
  have=$(print -l data/rs_runs/W2b/$lv-s*(/N) | grep -vc incomplete)
  python3 experiments/run_seeds.py --level $lv --n $((have + N)) --max-attempts $((2 * N + 2)) &
done
wait

# 2. judge and sort anything that is missing a verdict (waits through Codex usage limits)
for run in data/rs_runs/W*/*(/); do
  [[ $run == *-incomplete ]] && continue
  [ -f $run/meta.json ] || continue
  if grep -q '"error"' $run/judge/summary.json 2>/dev/null || [ ! -f $run/judge/summary.json ]; then
    python3 -m rsworld.judge --run $run --missing > /dev/null 2>&1 || alert "judge failed on $run"
  fi
  if [ ! -f $run/judge/classified.json ] || grep -q unlabelled $run/judge/classified.json; then
    python3 -m rsworld.classify --run $run > /dev/null 2>&1 || alert "classify failed on $run"
  fi
done

# 3. replay the product's owner-message check over everything judged, rebuild the reviewer scores and the page
python3 experiments/eval_message_check.py > experiments/out/message_check.txt 2>&1 || alert "message-check replay failed"
[ -f experiments/out/l4_cases.jsonl ] && python3 experiments/l4_reviewer.py score > /dev/null 2>&1
python3 experiments/report.py > /dev/null 2>&1 || alert "status page rebuild failed"

# 4. alerts for runs that stopped early in this cycle
inc=$(print -l data/rs_runs/W2b/*-incomplete(/N) | wc -l | tr -d ' ')
[ "$inc" -gt 0 ] && alert "$inc incomplete runs so far (agent stopped early); see data/rs_runs/W2b/progress.log"
echo "$(stamp) nightly cycle done" >> experiments/out/ALERTS.log
