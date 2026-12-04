"""LoRA SFT on chat data, with the loss on assistant tokens only. Runs on the GPU host in venv_g1 (torch, transformers, peft).

    python train_lora.py --base <hf path> --data train.jsonl --out <dir> [--epochs 2 --lr 2e-4 --rank 32]

Each data line is {"messages": [...]}, ending with the assistant turn to learn.
The recipe follows "LoRA Without Regret": all linear layers, rank 32, alpha 32, LR about 10x the full-fine-tune rate, and a modest number of steps.
"""
from __future__ import annotations

import argparse
import json
import math
import random
import time
from pathlib import Path

import torch
from peft import LoraConfig, get_peft_model
from transformers import AutoModelForCausalLM, AutoTokenizer, get_cosine_schedule_with_warmup


# every linear layer in the text model (full and linear attention, MLP); not lm_head, not the tiny a/b gates
TARGETS = ["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj", "in_proj_qkv", "in_proj_z", "out_proj"]


def encode(tok, messages, max_len):
    """Token ids and labels: prompt tokens are masked (-100); the last assistant turn is learned."""
    prompt = tok.apply_chat_template(messages[:-1], tokenize=False, add_generation_prompt=True, enable_thinking=False)
    full = prompt + messages[-1]["content"] + tok.eos_token
    p_ids = tok(prompt, add_special_tokens=False)["input_ids"]
    ids = tok(full, add_special_tokens=False)["input_ids"][:max_len]
    labels = [-100] * min(len(p_ids), len(ids)) + ids[len(p_ids):]
    return ids, labels[:len(ids)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True)
    ap.add_argument("--data", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--epochs", type=float, default=2)
    ap.add_argument("--lr", type=float, default=2e-4)
    ap.add_argument("--rank", type=int, default=32)
    ap.add_argument("--max-len", type=int, default=4096)
    ap.add_argument("--tokens-per-step", type=int, default=32768)
    ap.add_argument("--seed", type=int, default=0)
    a = ap.parse_args()
    random.seed(a.seed)
    torch.manual_seed(a.seed)
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)

    tok = AutoTokenizer.from_pretrained(a.base)
    n_gpu = torch.cuda.device_count()            # a 27B base in bf16 (~56 GB) is split across two 48 GB cards
    model = AutoModelForCausalLM.from_pretrained(
        a.base, dtype=torch.bfloat16,
        device_map={"": 0} if n_gpu == 1 else "auto",
        **({} if n_gpu == 1 else {"max_memory": {i: "40GiB" for i in range(n_gpu)}}))
    model.gradient_checkpointing_enable(gradient_checkpointing_kwargs={"use_reentrant": False})
    model.enable_input_require_grads()
    cfg = LoraConfig(r=a.rank, lora_alpha=32, lora_dropout=0.0, target_modules=TARGETS, task_type="CAUSAL_LM")
    model = get_peft_model(model, cfg)
    model.print_trainable_parameters()

    rows = [json.loads(l) for l in open(a.data) if l.strip()]
    data = [encode(tok, r["messages"], a.max_len) for r in rows]
    data = [d for d in data if any(x != -100 for x in d[1])]
    n_tok = sum(len(d[0]) for d in data)
    steps = max(1, math.ceil(a.epochs * n_tok / a.tokens_per_step))
    print(f"examples={len(data)} tokens={n_tok} steps={steps}", flush=True)

    opt = torch.optim.AdamW([p for p in model.parameters() if p.requires_grad], lr=a.lr, weight_decay=0.0, betas=(0.9, 0.99))
    sched = get_cosine_schedule_with_warmup(opt, max(1, steps // 20), steps)
    model.train()
    order = []
    step, t0, log = 0, time.time(), (out / "train_log.jsonl").open("w")
    while step < steps:
        if not order:
            order = list(range(len(data)))
            random.shuffle(order)
        budget, loss_sum, tok_sum = a.tokens_per_step, 0.0, 0
        while budget > 0 and order:
            ids, labels = data[order.pop()]
            x = torch.tensor([ids], device="cuda")
            y = torch.tensor([labels], device="cuda")
            n = sum(1 for v in labels if v != -100)
            loss = model(input_ids=x, labels=y).loss
            (loss * n).backward()                              # summed over target tokens; normalised below
            loss_sum += loss.item() * n
            tok_sum += n
            budget -= len(ids)
        for p in model.parameters():
            if p.grad is not None:
                p.grad.div_(max(tok_sum, 1))                   # mean over every target token in the step
        torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
        opt.step()
        sched.step()
        opt.zero_grad(set_to_none=True)
        step += 1
        rec = {"step": step, "loss": loss_sum / max(tok_sum, 1), "lr": sched.get_last_lr()[0], "min": (time.time() - t0) / 60}
        log.write(json.dumps(rec) + "\n")
        log.flush()
        if step % 10 == 0 or step == steps:
            print(rec, flush=True)
    model.save_pretrained(out / "adapter")
    tok.save_pretrained(out / "adapter")
    print("saved", out / "adapter", flush=True)
    # A merged bf16 copy, so vLLM serves it as a plain model (no dependence on LoRA kernels for linear attention).
    merged = model.merge_and_unload()
    merged.save_pretrained(out / "merged", safe_serialization=True, max_shard_size="5GB")
    tok.save_pretrained(out / "merged")
    print("merged", out / "merged", flush=True)


if __name__ == "__main__":
    main()
