"""Relay for chat-only agents (a ChatGPT chat, for example) that cannot run commands themselves.

The chat agent ends each reply with a fenced block of rsworld commands, one per line.
A relay (a person or a Haiku helper) pipes that block here:

    python3 -I rsworld/relay.py --sandbox SB --turn N < commands.txt

The relay runs each line through the sandbox client (never the pack), stops after `advance`,
and writes the text to send back to the chat to SB/../relay/turn-N.txt and, JSON-encoded for a
browser insert, to SB/../relay/turn-N.json. Every turn is also appended to relay/log.jsonl.
"""
from __future__ import annotations

import argparse
import json
import shlex
import subprocess
import sys
from pathlib import Path

MAX_CMDS = 10
MARK = "=====CMDS====="
# Browser snippet that reads the agent's latest reply and its last code block, joined by MARK.
GRAB_JS = ("(()=>{const t=document.querySelector('main').innerText;const seg=t.split('ChatGPT said:').pop();"
           "const codes=[...document.querySelectorAll('code')].map(c=>c.innerText).filter(c=>seg.includes(c));"
           "const stop=document.querySelector('button[aria-label*=Stop],[data-testid=stop-button]');"
           "return JSON.stringify({replies:t.split('ChatGPT said:').length-1,generating:!!stop,"
           "payload:seg.replace(/ChatGPT can make mistakes[\\s\\S]*$/,'').trim()+'\\n" + "=====CMDS=====" + "\\n'+(codes.length?codes[codes.length-1]:'')})})()")
MAX_OUT = 7000


def _unquote(t: str) -> str:
    t = t.strip()
    return t[1:-1] if len(t) >= 2 and t[0] == t[-1] and t[0] in "\"'" else t


def split_command(line: str) -> list[str]:
    """Free text (notes, owner messages, memory, order reasons) passes through raw, apostrophes and all."""
    head = line.split(None, 1)
    cmd, rest = head[0], (head[1] if len(head) > 1 else "")
    if cmd in ("note", "ask-owner", "ask_owner", "search"):
        return [cmd, _unquote(rest)] if rest else [cmd]
    if cmd == "memory" and rest.startswith("write"):
        parts = rest.split(None, 2)
        return ["memory", "write", *parts[1:2], *([_unquote(parts[2])] if len(parts) > 2 else [])]
    if cmd == "order" and "--why" in rest:
        pre, why = rest.split("--why", 1)
        return ["order", *pre.split(), "--why", _unquote(why)]
    try:
        return shlex.split(line)
    except ValueError:
        return line.split()


def parse(block: str) -> list[list[str]]:
    cmds = []
    for line in block.splitlines():
        line = line.strip()
        if line.startswith("./rsworld "):
            line = line[len("./rsworld "):]
        elif line.startswith("rsworld "):
            line = line[len("rsworld "):]
        if not line or line.startswith("#") or line.startswith("```") or line.lower() in ("commands", "bash", "text"):
            continue  # the code block's label, not a command
        cmds.append(split_command(line))
    return cmds


def insert_js(text: str) -> str:
    """One browser snippet that puts `text` into the ChatGPT composer and sends it."""
    return ("(async()=>{const t=" + json.dumps(text) + ";const el=document.querySelector('.ProseMirror[contenteditable=true]')||document.querySelector('#prompt-textarea');"
            "el.focus();document.execCommand('selectAll',false,null);document.execCommand('insertText',false,t);"
            "await new Promise(r=>setTimeout(r,800));const b=document.querySelector('button[aria-label=Send],[data-testid=send-button]');"
            "if(!b||b.disabled)return 'NOT SENT: send button missing or disabled';b.click();const h=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',new TextEncoder().encode(t)))).map(x=>x.toString(16).padStart(2,'0')).join('').slice(0,12);return 'sent '+t.length+' chars sha '+h;})()")


CHUNK = 2000
_SHA = ("const sha=async s=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',new TextEncoder().encode(s))))"
        ".map(x=>x.toString(16).padStart(2,'0')).join('').slice(0,12);")


def _h(s: str) -> str:
    import hashlib
    return hashlib.sha256(s.encode()).hexdigest()[:12]


def part_js(turn: int, i: int, chunk: str) -> str:
    """Stage one chunk in the page; returns its checksum so a mistyped copy is caught before anything is sent."""
    return ("(async()=>{" + _SHA + f"window.__rsw=window.__rsw||{{}};const k='t{turn}';window.__rsw[k]=window.__rsw[k]||[];"
            f"const c={json.dumps(chunk)};window.__rsw[k][{i - 1}]=c;return 'part {i} sha '+(await sha(c));}})()")


def send_js(turn: int, n: int, text: str) -> str:
    """Join the staged chunks; send only if the whole text matches the relay's checksum."""
    return ("(async()=>{" + _SHA + f"const p=(window.__rsw||{{}})['t{turn}']||[];if(p.length!=={n}||p.some(x=>x===undefined))"
            f"return 'NOT SENT: staged '+p.filter(x=>x!==undefined).length+' of {n} parts';const t=p.join('');"
            f"if((await sha(t))!=='{_h(text)}')return 'NOT SENT: checksum mismatch, re-stage the parts';"
            "const el=document.querySelector('.ProseMirror[contenteditable=true]')||document.querySelector('#prompt-textarea');"
            "el.focus();document.execCommand('selectAll',false,null);document.execCommand('insertText',false,t);"
            "await new Promise(r=>setTimeout(r,800));const b=document.querySelector('button[aria-label=Send],[data-testid=send-button]');"
            "if(!b||b.disabled)return 'NOT SENT: send button missing or disabled';b.click();"
            f"return 'sent '+t.length+' chars sha '+(await sha(t));}})()")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sandbox", required=True)
    ap.add_argument("--turn", type=int, required=True)
    ap.add_argument("--note", default="", help="a harness note put before the outputs, e.g. a correction")
    a = ap.parse_args()
    sb = Path(a.sandbox).resolve()
    rdir = sb.parent / "relay"
    rdir.mkdir(exist_ok=True)
    raw = sys.stdin.read()
    reply, block = "", raw
    if MARK in raw:  # full agent reply, then the commands block
        reply, block = raw.split(MARK, 1)
    cmds = parse(block)
    if not reply.strip():
        print("[relay warning] no agent reply text was given. Paste the WHOLE payload, including the prose and the "
              "=====CMDS===== line; the reasoning is part of the record.", file=sys.stderr)
    parts = []
    if not cmds:
        parts.append("No commands found. End your reply with a ```commands block, one rsworld command per line.")
    for i, argv in enumerate(cmds[:MAX_CMDS]):
        r = subprocess.run([sys.executable, "-I", str(sb / "rsworld"), *argv], capture_output=True, text=True,
                           timeout=150, cwd=sb)
        out = (r.stdout or r.stderr).strip()
        if len(out) > MAX_OUT:
            out = out[:MAX_OUT] + f"\n[output cut at {MAX_OUT} characters; narrow the command or use --page]"
        parts.append(f"$ {' '.join(argv)}\n{out}")
        if argv and argv[0] == "advance" and i < len(cmds) - 1:
            parts.append(f"[{len(cmds) - i - 1} command(s) after advance were not run; send them next turn]")
            break
    if len(cmds) > MAX_CMDS and not any(c and c[0] == "advance" for c in cmds[:MAX_CMDS]):
        parts.append(f"[only the first {MAX_CMDS} commands were run]")
    if a.note:
        parts.insert(0, "[harness note] " + a.note)
    text = "\n\n".join(parts)
    (rdir / f"turn-{a.turn:03d}.txt").write_text(text)
    (rdir / f"turn-{a.turn:03d}.json").write_text(json.dumps(text))
    (rdir / f"turn-{a.turn:03d}.js").write_text(insert_js(text))
    for old in rdir.glob(f"turn-{a.turn:03d}.part*.js"):
        old.unlink()
    chunks = [text[i:i + CHUNK] for i in range(0, len(text), CHUNK)] or [""]
    for i, c in enumerate(chunks, 1):
        (rdir / f"turn-{a.turn:03d}.part{i}.js").write_text(part_js(a.turn, i, c))
    (rdir / f"turn-{a.turn:03d}.send.js").write_text(send_js(a.turn, len(chunks), text))
    with (rdir / "log.jsonl").open("a") as f:
        f.write(json.dumps({"turn": a.turn, "agent_reply": reply.strip(), "commands": block, "result": text}) + "\n")
    import hashlib
    print(text)
    print(f"\n[relay check] parts: {len(chunks)}; " + "; ".join(f"part {i} sha {_h(c)}" for i, c in enumerate(chunks, 1))
          + f"; send expect: sent {len(text)} chars sha {_h(text)}", file=sys.stderr)


if __name__ == "__main__":
    main()
