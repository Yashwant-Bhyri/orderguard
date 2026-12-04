#!/usr/bin/env bash
# Reproduce the review-runner condition: the shell already sits inside a macOS
# Seatbelt profile, so nested `sandbox_apply` fails with EPERM. This profile
# allows ordinary file/process operations but, like the review runner, refuses a
# new sandbox profile. The launch-path test must then print SKIP (isolation
# unavailable) while the fail-closed test passes; the summary reports the SKIP
# and never calls the permission fence a sandbox pass.
#
# Saves the simulated run to work/T41/check_runner_simulated.log, then restores
# work/T41/check.log with a normal (Seatbelt) run.
set -u
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$ROOT"
PROFILE="$(mktemp -t rsworld_outer_XXXXXX.sb)"
cleanup() { rm -f "$PROFILE"; }
trap cleanup EXIT
cat >"$PROFILE" <<'EOF'
(version 1)
(deny default)
(allow file-read* file-write*)
(allow process*)
(allow sysctl-read)
(allow mach-lookup)
EOF
/usr/bin/sandbox-exec -f "$PROFILE" bash work/T41/run.sh
rc=$?
cp work/T41/check.log work/T41/check_runner_simulated.log
bash work/T41/run.sh >/dev/null
exit "$rc"
