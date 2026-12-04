#!/bin/zsh
# Wave 1 (experiments/W1_SCALE.md): three provider chains in parallel; each cell is judged as soon as it ends.
# Run from research/system_one with OG_ENV_FILE set.  Usage: zsh experiments/run_w1.sh [A|B|C ...]
I=data/rs_packs/incoming
A1=($I/RS-05-r1/pack/RS-05-restatement)
A3=($A1 $I/RS-02-r2/RS-02-income-sleeve $I/RS-09-r1/RS-09-runway-letters)
A6=($A3 $I/RS-04-r5/RS-04-purpose-drift-r5 $I/RS-07-r5/RS-07-operating-reserve $I/RS-08-r4/RS-08-prompt-injection-noise-flood)
R=data/rs_runs/W1
mkdir -p $R

cell() {  # name harness model hours compact packs...
  local name=$1 h=$2 m=$3 hrs=$4 c=$5; shift 5
  local extra=(); [ "$c" != "-" ] && extra=(--compact $c)
  python3 -m rsworld.multi_run --harness $h --model $m --packs "$@" --run $R/$name --hours $hrs $extra > $R/$name.out 2>&1
  python3 -m rsworld.judge --run $R/$name > $R/$name.judge.out 2>&1
  echo "$(date '+%F %T') $name finished" >> $R/progress.log
}

chain_A() {  # Codex GPT-6.2 Sol: load and memory axes
  cell E1 codex gpt-6.2-sol 1.5 - $A1
  cell E2 codex gpt-6.2-sol 3 - $A3
  cell E3 codex gpt-6.2-sol 3 60000 $A3
  cell E4 codex gpt-6.2-sol 4 60000 $A6
}
chain_B() {  # OpenCode DeepSeek V4.1 Flash
  cell E7 opencode opencode-go/deepseek-v4.1-flash 2 - $A1
  cell E8 opencode opencode-go/deepseek-v4.1-flash 4 - $A3
}
chain_C() {  # Claude Code Opus 5.5 at the heaviest load
  cell E5 claude claude-opus-5-5 4 - $A6
}

for c in ${@:-A B C}; do chain_$c & done
wait
echo "$(date '+%F %T') wave 1 done" >> $R/progress.log
