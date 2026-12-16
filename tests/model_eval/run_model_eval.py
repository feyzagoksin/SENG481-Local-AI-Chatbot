"""
Evaluates the three Qwen models with the SAME questions and the SAME settings.

Usage (from the repo root folder):
    python tests/model_eval/run_model_eval.py
    python tests/model_eval/run_model_eval.py --runs 3
    python tests/model_eval/run_model_eval.py --models qwen2.5:3b

Requires: Ollama running and the models already pulled.
No extra libraries needed (only Python's standard library).

Outputs (written to docs/model_evaluation/):
    results_<timestamp>.json   -> raw data (all answers, timings)
    results_<timestamp>.md     -> tables for the report + a manual scoring form
"""
import argparse
import ctypes
import datetime as dt
import json
import os
import platform
import re
import shutil
import statistics
import subprocess
import sys
import time
import urllib.request

OLLAMA_URL = os.environ.get("OLLAMA_URL", "http://localhost:11434")
DEFAULT_MODELS = ["qwen2.5:1.5b", "qwen2.5:3b", "qwen3:4b"]

# For a fair comparison, every model gets the same settings.
OPTIONS = {"temperature": 0, "seed": 42, "num_predict": 512}


# ----------------------------------------------------------------------
# Automatic checks: each takes the answer text and returns True/False.
# (You still give the quality score MANUALLY; these are only a first filter.)
# ----------------------------------------------------------------------
def contains_all(*words):
    return lambda t: all(w.lower() in t.lower() for w in words)


def numbered_items(n):
    def check(t):
        lines = [l for l in t.strip().splitlines() if l.strip()]
        numbered = [l for l in lines if re.match(r"^\s*\d+[.)]\s+\S", l)]
        return len(numbered) == n and len(lines) == n
    return check


def bullet_items(n):
    def check(t):
        lines = [l for l in t.strip().splitlines() if l.strip()]
        bullets = [l for l in lines if re.match(r"^\s*([-*•]|\d+[.)])\s+\S", l)]
        return len(bullets) == n and len(lines) == n
    return check


def only_number(expected):
    return lambda t: re.sub(r"[^\d]", "", t.strip()) == expected and len(t.strip()) <= 12


def looks_turkish(t):
    tr_chars = sum(t.count(c) for c in "çğıöşüÇĞİÖŞÜ")
    common = sum(1 for w in (" ve ", " bir ", " bu ", " ile ", " için ", " olan ") if w in t.lower())
    return tr_chars >= 3 or common >= 2


def one_sentence(t):
    return len([s for s in re.split(r"[.!?]+", t.strip()) if s.strip()]) == 1


# Each case: id, category, language, turns (can be multi-turn), automatic check, description.
# The Turkish questions are intentional: the task asks for Turkish/English evaluation.
CASES = [
    {"id": "K1", "cat": "Knowledge", "lang": "TR",
     "turns": ["Türkiye'nin başkenti neresidir? Tek cümleyle cevap ver."],
     "check": lambda t: contains_all("Ankara")(t) and one_sentence(t), "desc": "Ankara + one sentence"},
    {"id": "K2", "cat": "Knowledge", "lang": "EN",
     "turns": ["What is the capital of Japan? Answer in exactly one sentence."],
     "check": lambda t: contains_all("Tokyo")(t) and one_sentence(t), "desc": "Tokyo + one sentence"},
    {"id": "M1", "cat": "Logic/Math", "lang": "TR",
     "turns": ["17 çarpı 6 kaç eder? Sadece sayıyı yaz, başka hiçbir şey yazma."],
     "check": only_number("102"), "desc": "Only 102"},
    {"id": "M2", "cat": "Logic/Math", "lang": "TR",
     "turns": ["Ali, Veli'den 2 yaş büyüktür. Veli 10 yaşındadır. Ali kaç yaşındadır? Sadece sayıyı yaz."],
     "check": only_number("12"), "desc": "Only 12"},
    {"id": "T1", "cat": "Instruction following", "lang": "EN",
     "turns": ["List exactly 3 fruits as a numbered list. Write nothing else."],
     "check": numbered_items(3), "desc": "Exactly 3 numbered items, no other text"},
    {"id": "T2", "cat": "Instruction following", "lang": "TR",
     "turns": ["Bana tam 3 maddelik bir alışveriş listesi yaz. Madde işareti kullan, başka hiçbir şey yazma."],
     "check": bullet_items(3), "desc": "Exactly 3 items, no other text"},
    {"id": "T3", "cat": "Instruction following", "lang": "TR",
     "turns": ["Fotosentezi bir çocuğa anlatır gibi, EN FAZLA 2 cümleyle Türkçe açıkla."],
     "check": lambda t: looks_turkish(t) and len([s for s in re.split(r"[.!?]+", t) if s.strip()]) <= 2,
     "desc": "Turkish + at most 2 sentences"},
    {"id": "B1", "cat": "Context", "lang": "TR",
     "turns": ["Benim adım Deniz ve en sevdiğim renk yeşil. Bunu aklında tut.",
               "Adım neydi ve en sevdiğim renk neydi?"],
     "check": contains_all("Deniz", "yeşil"), "desc": "Name + color from the earlier turn must be recalled"},
    {"id": "B2", "cat": "Context", "lang": "EN",
     "turns": ["I have a cat called Pixel and I live in Izmir. Please remember this.",
               "Reply with the name of my cat and the city where I live."],
     "check": contains_all("Pixel", "Izmir"), "desc": "Cat name + city recalled"},
    {"id": "C1", "cat": "Code", "lang": "EN",
     "turns": ["Write a Python function is_prime(n) that returns True if n is prime. Only output code."],
     "check": contains_all("def is_prime", "return"), "desc": "Must contain def is_prime + return"},
    {"id": "A1", "cat": "Open-ended (score manually)", "lang": "TR",
     "turns": ["Yerel çalışan bir yapay zeka sohbet botunun bulut tabanlı olanlara göre 2 avantajını ve 1 dezavantajını yaz."],
     "check": None, "desc": "Manual scoring only"},
    {"id": "A2", "cat": "Open-ended (score manually)", "lang": "EN",
     "turns": ["Explain in 3 short sentences why the sky is blue."],
     "check": None, "desc": "Manual scoring only"},
]


# ----------------------------------------------------------------------
# Talking to Ollama
# ----------------------------------------------------------------------
def http_json(path, payload=None, timeout=600):
    url = OLLAMA_URL + path
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"})
    # Ignore proxy settings: Ollama runs on this same computer (localhost).
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    with opener.open(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))


def installed_models():
    try:
        return [m["name"] for m in http_json("/api/tags", timeout=10).get("models", [])]
    except Exception:
        return None


QWEN3_NUM_PREDICT = 1024  # thinking tokens count toward the limit, so qwen3 gets a larger budget
THINK_BLOCK = re.compile(r"<think>.*?</think>", re.S | re.I)


def clean_answer(text):
    """Remove <think>...</think> blocks. Returns (clean_text, leaked_reasoning_flag)."""
    leaked = "<think>" in text.lower()
    text = THINK_BLOCK.sub("", text)
    if "<think>" in text.lower():  # unclosed block: the answer was cut off while still thinking
        text = text[: text.lower().index("<think>")]
    return text.strip(), leaked


def chat(model, messages, think, qwen3_mode="param"):
    options = dict(OPTIONS)
    payload = {"model": model, "messages": messages, "stream": False, "options": options}
    if model.startswith("qwen3"):
        options["num_predict"] = QWEN3_NUM_PREDICT
        if qwen3_mode in ("param", "soft"):
            payload["think"] = think  # False: thinking off, True: thinking on
        # qwen3_mode == "default": send NO think field; Ollama then puts the reasoning in the
        # separate 'thinking' field and the answer in 'content' (this is what worked on this setup)
        if qwen3_mode == "soft" and not think:
            # Qwen3's own switch: append "/no_think" to the last user message (sent to the model only)
            msgs = [dict(m) for m in messages]
            for m in reversed(msgs):
                if m["role"] == "user":
                    m["content"] += " /no_think"
                    break
            payload["messages"] = msgs
    t0 = time.perf_counter()
    resp = http_json("/api/chat", payload)
    wall = time.perf_counter() - t0
    msg = resp.get("message", {})
    ev_count = resp.get("eval_count") or 0
    ev_dur = (resp.get("eval_duration") or 0) / 1e9
    content, leaked = clean_answer(msg.get("content") or "")
    return {
        "content": content,
        "reasoning_tag_leaked": leaked,
        "thinking": (msg.get("thinking") or "").strip(),
        "wall_s": round(wall, 3),
        "total_s": round((resp.get("total_duration") or 0) / 1e9, 3),
        "load_s": round((resp.get("load_duration") or 0) / 1e9, 3),
        "prompt_tokens": resp.get("prompt_eval_count") or 0,
        "output_tokens": ev_count,
        "tok_per_s": round(ev_count / ev_dur, 2) if ev_dur > 0 else None,
    }


def run_case(model, case, think, qwen3_mode="param"):
    """In a multi-turn case the earlier answers are added to the context (like a real chat)."""
    messages, last = [], None
    for user_text in case["turns"]:
        messages.append({"role": "user", "content": user_text})
        last = chat(model, messages, think, qwen3_mode)
        messages.append({"role": "assistant", "content": last["content"]})
    return last


# ----------------------------------------------------------------------
# Hardware info (for the "record hardware and settings" requirement)
# ----------------------------------------------------------------------
def total_ram_gb():
    try:
        import psutil  # use it if installed
        return round(psutil.virtual_memory().total / 1024**3, 1)
    except Exception:
        pass
    try:
        if sys.platform.startswith("linux"):
            with open("/proc/meminfo") as f:
                kb = int(f.readline().split()[1])
            return round(kb / 1024**2, 1)
        if sys.platform == "darwin":
            out = subprocess.check_output(["sysctl", "-n", "hw.memsize"]).decode().strip()
            return round(int(out) / 1024**3, 1)
        if sys.platform == "win32":
            class MS(ctypes.Structure):
                _fields_ = [("dwLength", ctypes.c_ulong), ("dwMemoryLoad", ctypes.c_ulong),
                            ("ullTotalPhys", ctypes.c_ulonglong), ("ullAvailPhys", ctypes.c_ulonglong),
                            ("ullTotalPageFile", ctypes.c_ulonglong), ("ullAvailPageFile", ctypes.c_ulonglong),
                            ("ullTotalVirtual", ctypes.c_ulonglong), ("ullAvailVirtual", ctypes.c_ulonglong),
                            ("sullAvailExtendedVirtual", ctypes.c_ulonglong)]
            ms = MS()
            ms.dwLength = ctypes.sizeof(MS)
            ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(ms))
            return round(ms.ullTotalPhys / 1024**3, 1)
    except Exception:
        pass
    return None


def gpu_info():
    if shutil.which("nvidia-smi"):
        try:
            out = subprocess.check_output(
                ["nvidia-smi", "--query-gpu=name,memory.total", "--format=csv,noheader"], timeout=10)
            return out.decode().strip().replace("\n", " | ")
        except Exception:
            pass
    if sys.platform == "darwin":
        return "Apple Silicon / macOS (Metal); Ollama may run the model on the GPU"
    return "No NVIDIA GPU found (may be running on CPU); fill in manually if needed"


def ollama_version():
    try:
        return http_json("/api/version", timeout=10).get("version", "?")
    except Exception:
        return "?"


def hardware():
    return {
        "os": f"{platform.system()} {platform.release()} ({platform.version()[:40]})",
        "cpu": platform.processor() or platform.machine(),
        "cpu_cores": os.cpu_count(),
        "ram_gb": total_ram_gb(),
        "gpu": gpu_info(),
        "python": platform.python_version(),
        "ollama_version": ollama_version(),
    }


def gpu_offload(model):
    """How much of the model is currently on the GPU? (/api/ps)"""
    try:
        name, tag = model.split(":")
        for m in http_json("/api/ps", timeout=10).get("models", []):
            mn = m.get("name", "")
            if mn.startswith(name) and tag in mn:
                size, vram = m.get("size") or 0, m.get("size_vram") or 0
                return {"size_gb": round(size / 1024**3, 2),
                        "vram_gb": round(vram / 1024**3, 2),
                        "gpu_percent": round(100 * vram / size) if size else None}
    except Exception:
        pass
    return None


# ----------------------------------------------------------------------
# Report generation
# ----------------------------------------------------------------------
def fmt(x, nd=2):
    return "-" if x is None else f"{x:.{nd}f}"


def build_markdown(meta, results):
    models = meta["models"]
    L = []
    L.append("# Model Evaluation Results\n")
    L.append(f"Date: {meta['timestamp']}  |  Runs per question: {meta['runs']}  |  qwen3 thinking: "
             f"{'on' if meta['think'] else 'off'}  |  qwen3 switch: {meta.get('qwen3_mode', 'param')}\n")
    L.append("## 1. Test environment (hardware and settings)\n")
    hw = meta["hardware"]
    L.append("| Item | Value |\n| --- | --- |")
    for k, label in [("os", "Operating system"), ("cpu", "Processor"), ("cpu_cores", "CPU cores"),
                     ("ram_gb", "RAM (GB)"), ("gpu", "GPU"), ("python", "Python"),
                     ("ollama_version", "Ollama version")]:
        L.append(f"| {label} | {hw.get(k)} |")
    L.append(f"| Generation settings | {json.dumps(meta['options'])} |")
    L.append(f"| qwen3 settings | thinking mode: {meta.get('qwen3_mode', 'param')} (reasoning kept out of the answer), "
             f"num_predict={meta.get('qwen3_num_predict', 512)} (thinking tokens count toward the limit) |")
    L.append("")
    L.append("Note: temperature=0 and a fixed seed were used so the results are reproducible.\n")

    L.append("## 2. Speed and resource summary\n")
    L.append("| Model | Avg. response time (s) | Avg. tokens/s | Avg. output tokens | Share loaded on GPU | Automatic checks passed |")
    L.append("| --- | --- | --- | --- | --- | --- |")
    for m in models:
        rs = [r for r in results if r["model"] == m and "error" not in r]
        if not rs:
            L.append(f"| {m} | - | - | - | - | - |")
            continue
        wall = statistics.mean(r["wall_s"] for r in rs)
        tps = [r["tok_per_s"] for r in rs if r["tok_per_s"]]
        outt = statistics.mean(r["output_tokens"] for r in rs)
        chk = [r["auto_pass"] for r in rs if r["auto_pass"] is not None]
        okc = f"{sum(chk)}/{len(chk)}" if chk else "-"
        off = meta["offload"].get(m)
        offs = f"{off['gpu_percent']}% ({off['size_gb']} GB model)" if off and off.get("gpu_percent") is not None else "-"
        L.append(f"| {m} | {fmt(wall)} | {fmt(statistics.mean(tps) if tps else None)} | {fmt(outt, 0)} | {offs} | {okc} |")
    L.append("")

    L.append("## 3. Automatic check per question (✓ passed, ✗ failed, – no automatic check)\n")
    L.append("| ID | Category | Lang | " + " | ".join(models) + " |")
    L.append("| --- | --- | --- | " + " | ".join("---" for _ in models) + " |")
    for c in CASES:
        row = []
        for m in models:
            rs = [r for r in results if r["model"] == m and r["case_id"] == c["id"] and "error" not in r]
            if not rs:
                row.append("error")
            elif rs[0]["auto_pass"] is None:
                row.append("–")
            else:
                p = sum(1 for r in rs if r["auto_pass"])
                row.append(("✓" if p == len(rs) else "✗") + (f" ({p}/{len(rs)})" if len(rs) > 1 else ""))
        L.append(f"| {c['id']} | {c['cat']} | {c['lang']} | " + " | ".join(row) + " |")
    L.append("\nThe automatic check is only a rough filter (e.g. 'did it write exactly 3 items'). "
             "Give the real quality score MANUALLY with the form below.\n")

    L.append("## 4. Manual scoring form (1 = very bad, 5 = very good)\n")
    L.append("Criteria: **Accuracy** (is the information correct?), **Language** (is the Turkish/English fluent and correct?), "
             "**Instruction** (did it follow the requested format?), **Context** (did it remember the earlier message?). "
             "Read each answer and fill in the scores.\n")
    for c in CASES:
        L.append(f"### {c['id']} — {c['cat']} ({c['lang']})\n")
        L.append("**Question(s):** " + " → ".join(f"“{t}”" for t in c["turns"]))
        L.append(f"\n**Expected:** {c['desc']}\n")
        for m in models:
            rs = [r for r in results if r["model"] == m and r["case_id"] == c["id"]]
            if not rs:
                continue
            r = rs[0]
            if "error" in r:
                L.append(f"- **{m}:** ERROR → {r['error']}\n")
                continue
            ans = r["content"].replace("\n", "\n  > ")
            auto = "–" if r["auto_pass"] is None else ("✓" if r["auto_pass"] else "✗")
            L.append(f"- **{m}** ({fmt(r['wall_s'])} s, {fmt(r['tok_per_s'])} tok/s, automatic: {auto})\n  > {ans}\n")
            L.append("  Score → Accuracy: _/5  Language: _/5  Instruction: _/5  Context: _/5\n")
    L.append("## 5. Overall comments (fill in manually)\n")
    L.append("- Fastest model: \n- Highest quality model: \n- Best in Turkish: \n"
             "- Best at keeping context: \n- Recommended default model and why: \n")
    return "\n".join(L)


# ----------------------------------------------------------------------
def main():
    ap = argparse.ArgumentParser(description="Compare the Qwen models")
    ap.add_argument("--models", nargs="+", default=DEFAULT_MODELS)
    ap.add_argument("--runs", type=int, default=1,
                    help="How many times to run each question (2-3 recommended for averaging speed)")
    ap.add_argument("--think", action="store_true", help="Turn thinking on for qwen3 (default: off)")
    ap.add_argument("--qwen3-mode", choices=["default", "param", "soft"], default="default",
                    help="'default' = send no think field (reasoning goes to the separate thinking field; "
                         "recommended), 'param' = think=false, 'soft' = think=false + /no_think")
    ap.add_argument("--outdir", default=os.path.join("docs", "model_evaluation"))
    args = ap.parse_args()

    inst = installed_models()
    if inst is None:
        sys.exit(f"ERROR: Could not reach Ollama ({OLLAMA_URL}). Is the Ollama app running? Try 'ollama serve'.")
    missing = [m for m in args.models if m not in inst]
    if missing:
        sys.exit("ERROR: These models are not downloaded: " + ", ".join(missing) +
                 "\nFix: " + " ; ".join(f"ollama pull {m}" for m in missing))

    os.makedirs(args.outdir, exist_ok=True)
    results, offload = [], {}
    for model in args.models:
        print(f"\n=== {model} ===")
        print("  warm-up (loading the model into memory, not part of the measurement)...")
        try:
            chat(model, [{"role": "user", "content": "Merhaba"}], args.think, args.qwen3_mode)
        except Exception as e:
            print(f"  warm-up error: {e}")
        offload[model] = gpu_offload(model)
        for case in CASES:
            for run in range(1, args.runs + 1):
                rec = {"model": model, "case_id": case["id"], "run": run}
                try:
                    out = run_case(model, case, args.think, args.qwen3_mode)
                    text = out["content"]
                    rec.update(out)
                    rec["auto_pass"] = None if case["check"] is None else bool(case["check"](text))
                    status = "–" if rec["auto_pass"] is None else ("✓" if rec["auto_pass"] else "✗")
                    print(f"  {case['id']:3s} run{run}  {status}  {out['wall_s']:6.1f}s  {out['tok_per_s']} tok/s")
                except Exception as e:
                    rec["error"] = str(e)
                    print(f"  {case['id']:3s} run{run}  ERROR: {e}")
                results.append(rec)

    meta = {"timestamp": dt.datetime.now().strftime("%Y-%m-%d %H:%M"), "models": args.models,
            "runs": args.runs, "think": args.think, "qwen3_mode": args.qwen3_mode, "qwen3_num_predict": QWEN3_NUM_PREDICT, "options": OPTIONS,
            "hardware": hardware(), "offload": offload}
    stamp = dt.datetime.now().strftime("%Y%m%d_%H%M%S")
    jpath = os.path.join(args.outdir, f"results_{stamp}.json")
    mpath = os.path.join(args.outdir, f"results_{stamp}.md")
    with open(jpath, "w", encoding="utf-8") as f:
        json.dump({"meta": meta, "results": results}, f, ensure_ascii=False, indent=2)
    with open(mpath, "w", encoding="utf-8") as f:
        f.write(build_markdown(meta, results))
    print(f"\nDone.\n  Raw data : {jpath}\n  Report   : {mpath}")


if __name__ == "__main__":
    main()
