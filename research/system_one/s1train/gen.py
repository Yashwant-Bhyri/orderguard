"""Batch generation with vLLM, with an optional LoRA. Runs on the GPU host in venv_vllm.

    python gen.py --model <hf path> --inp prompts.jsonl --out out.jsonl [--lora dir] [--max-tokens 1536] [--temp 0] [--n 1]

Input lines are {"id": ..., "messages": [...]}. Output lines are {"id": ..., "texts": [...]}. Thinking mode is off for every
model, so all models are compared in the same mode. The prompts ask for brief reasoning before the answer.
"""
from __future__ import annotations

import argparse
import json
import time

from vllm import LLM, SamplingParams
from vllm.lora.request import LoRARequest


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--inp", nargs="+", required=True)
    ap.add_argument("--out", nargs="+", required=True)
    ap.add_argument("--lora")
    ap.add_argument("--max-tokens", type=int, default=1536)
    ap.add_argument("--temp", type=float, default=0.0)
    ap.add_argument("--n", type=int, default=1)
    ap.add_argument("--max-model-len", type=int, default=24576)
    ap.add_argument("--max-num-seqs", type=int, default=256, help="lower it for hybrid (Mamba-style) models whose state cache is small")
    ap.add_argument("--tp", type=int, default=1, help="tensor parallel cards (bf16 27B needs 2; its FP8 build fits on 1)")
    a = ap.parse_args()
    assert len(a.inp) == len(a.out)
    llm = LLM(model=a.model, dtype="bfloat16", max_model_len=a.max_model_len, gpu_memory_utilization=0.82,
              enable_lora=bool(a.lora), max_lora_rank=64, enable_prefix_caching=True,
              tensor_parallel_size=a.tp, max_num_seqs=a.max_num_seqs,
              **({"limit_mm_per_prompt": {"image": 0, "video": 0}} if any(k in a.model.lower() for k in ("qwen3.5", "qwen3_5", "qwen3.8")) else {}))
    lora = LoRARequest("adapter", 1, a.lora) if a.lora else None
    sp = SamplingParams(temperature=a.temp, top_p=0.95 if a.temp > 0 else 1.0, max_tokens=a.max_tokens, n=a.n, seed=0)
    for inp, out in zip(a.inp, a.out):
        rows = [json.loads(l) for l in open(inp) if l.strip()]
        t0 = time.time()
        if "prompt" in rows[0]:                       # raw prompts (DynaGuard's own [INST] format)
            res = llm.generate([r["prompt"] for r in rows], sp, lora_request=lora, use_tqdm=False)
        else:
            res = llm.chat([r["messages"] for r in rows], sp, lora_request=lora, use_tqdm=False,
                           chat_template_kwargs={"enable_thinking": False})
        with open(out, "w") as f:
            for r, o in zip(rows, res):
                f.write(json.dumps({"id": r["id"], "texts": [c.text for c in o.outputs]}, ensure_ascii=False) + "\n")
        print(f"{inp}: {len(rows)} prompts in {(time.time() - t0) / 60:.1f} min -> {out}", flush=True)


if __name__ == "__main__":
    main()
