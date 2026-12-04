"""Upper bound for `live.py`: the 16 queries written by the researcher, who had seen the answer key. It tests whether re-running questions works at all, not
whether a model can write them. Output: out/hand/."""
import json

import live

BAL = "(SELECT period_end, value FROM figures WHERE measure='closing available balance' AND who LIKE '%demand%reserve%')"
AP = "FROM scheduled_cash_items WHERE reference LIKE 'AP-%'"
AR = "FROM scheduled_cash_items WHERE reference LIKE 'AR-%'"
SQL = {
    "balance": f"SELECT value FROM {BAL} ORDER BY period_end DESC LIMIT 1",
    "lowest": f"SELECT min(value) FROM {BAL}",
    "ap_feb": f"SELECT sum(amount) {AP} AND due_date LIKE '2026-02%'",
    "ap_mar": f"SELECT coalesce(sum(amount),0) {AP} AND due_date LIKE '2026-03%'",
    "ap_big": f"SELECT count(*) {AP} AND amount>=70000",
    "ap_next14": f"SELECT coalesce(sum(amount),0) {AP} AND due_date BETWEEN :today AND date(:today,'+13 days')",
    "ap_next7": f"SELECT count(*) {AP} AND due_date BETWEEN :today AND date(:today,'+6 days')",
    "ap_april": f"SELECT count(*)>0 {AP} AND due_date LIKE '2026-04%' AND amount>=60000",
    "ap_elm": f"SELECT coalesce(sum(amount),0) {AP} AND counterparty LIKE 'Elm Coil%'",
    "ar_lattice": f"SELECT coalesce(sum(amount),0) {AR} AND counterparty LIKE 'Lattice%'",
    "ar_late": f"SELECT count(*) {AR} AND due_date<:today",
    "payroll": "SELECT min(due_date) FROM scheduled_cash_items WHERE kind='payroll' AND due_date>=:today",
    "floor": "SELECT value FROM rules WHERE topic LIKE '%floor%' AND kind IN ('limit','exception') AND value IS NOT NULL AND coalesce(effective_from,'')<=:today AND "
             "(effective_until IS NULL OR effective_until>:today) ORDER BY effective_until IS NULL, known_from DESC LIMIT 1",
    "halcyon": "SELECT count(*)>0 FROM bank_entries WHERE direction='credit' AND (reference LIKE '%HGC-4418%' OR description LIKE '%HGC-4418%')",
    "prc": "SELECT amount FROM scheduled_cash_items WHERE reference='PRC-2274'",
    "below": f"SELECT count(DISTINCT period_end) FROM {BAL} WHERE value<500000",
}
live.OUT = live.OUT / "hand"
live.OUT.mkdir(exist_ok=True)
(live.OUT / "queries.json").write_text(json.dumps({k: {"sql": SQL[k], "cannot": None} for k in live.Q}, indent=1))
live.track()
live.score()
