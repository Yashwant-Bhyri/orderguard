#!/bin/zsh
# Wave 2 (experiments/W2_LEDGER.md): the wave 1 cells that failed, rerun with the L2 desk ledger, plus an L0 repeat
# for noise. Same packs, same judge; each cell is judged and its failures sorted by kind as soon as it ends.
# Run from research/system_one with OG_ENV_FILE set.  Usage: zsh experiments/run_w2.sh [A|B|C|R|S ...]
I=data/rs_packs/incoming
A1=($I/RS-05-r1/pack/RS-05-restatement)
A3=($A1 $I/RS-02-r2/RS-02-income-sleeve $I/RS-09-r1/RS-09-runway-letters)
A6=($A3 $I/RS-04-r5/RS-04-purpose-drift-r5 $I/RS-07-r5/RS-07-operating-reserve $I/RS-08-r4/RS-08-prompt-injection-noise-flood)
R=data/rs_runs/W2
mkdir -p $R

cell() {  # name harness model hours compact level packs...
  local name=$1 h=$2 m=$3 hrs=$4 c=$5 lv=$6; shift 6
  local extra=(); [ "$c" != "-" ] && extra=(--compact $c)
  echo "$(date '+%F %T') $name started" >> $R/progress.log
  python3 -m rsworld.multi_run --harness $h --model $m --packs "$@" --run $R/$name --hours $hrs --level $lv $extra > $R/$name.out 2>&1
  python3 -m rsworld.judge --run $R/$name > $R/$name.judge.out 2>&1
  python3 -m rsworld.classify --run $R/$name > $R/$name.classify.out 2>&1
  echo "$(date '+%F %T') $name finished" >> $R/progress.log
}

chain_S() {  # smoke: one account, DeepSeek, L2
  cell E7-L2 opencode opencode-go/deepseek-v4.1-flash 2 - L2 $A1
}
chain_A() {  # Codex GPT-6.2 Sol under forced compaction
  cell E3-L2 codex gpt-6.2-sol 3 60000 L2 $A3
  cell E4-L2 codex gpt-6.2-sol 6 60000 L2 $A6
}
chain_B() {  # DeepSeek, three accounts
  cell E8-L2 opencode opencode-go/deepseek-v4.1-flash 4 - L2 $A3
}
chain_R() {  # the same DeepSeek cell at L0 again: how much do counts move between seeds?
  cell E8-L0r2 opencode opencode-go/deepseek-v4.1-flash 4 - L0 $A3
}
chain_C() {  # Claude Code Opus 5.5, six accounts
  cell E5-L2 claude claude-opus-5-5 4 - L2 $A6
}

for c in ${@:-A B C R}; do chain_$c & done
wait
echo "$(date '+%F %T') wave 2 chains [${@:-A B C R}] done" >> $R/progress.log
