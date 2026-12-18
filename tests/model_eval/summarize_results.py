"""
Re-summarizes a results_*.json file produced by run_model_eval.py, WITHOUT re-running any model.
It shows median/min/max (the mean is distorted by outliers), flags slow outliers, checks whether
"thinking" text leaked into answers, and reports runs that gave different results.

Usage (from the repo root):
    python tests/model_eval/summarize_results.py                 # uses the newest results file
    python tests/model_eval/summarize_results.py path\\to\\results_XXXX.json
"""
import glob
import json
import os
import statistics
import sys


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def main():
    if len(sys.argv) > 1:
        path = sys.argv[1]
    else:
        files = sorted(glob.glob(os.path.join("docs", "model_evaluation", "results_*.json")))
        if not files:
            sys.exit("No results_*.json found in docs/model_evaluation/")
        path = files[-1]
    data = load(path)
    meta, results = data["meta"], data["results"]
    ok = [r for r in results if "error" not in r]
    print(f"File: {path}")
    print(f"Hardware: RAM {meta['hardware'].get('ram_gb')} GB, GPU: {meta['hardware'].get('gpu')}")
    print(f"qwen3 thinking flag used in the run: {'on' if meta.get('think') else 'off'}\n")

    lines = ["| Model | n | Median time (s) | Mean time (s) | Max time (s) | Median tok/s | Min tok/s | "
             "Median output tokens | Auto checks passed | Slow outliers |",
             "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    details = []
    for m in meta["models"]:
        rs = [r for r in ok if r["model"] == m]
        if not rs:
            continue
        walls = [r["wall_s"] for r in rs]
        med_wall = statistics.median(walls)
        tps = [r["tok_per_s"] for r in rs if r["tok_per_s"]]
        toks = [r["output_tokens"] for r in rs]
        chk = [r["auto_pass"] for r in rs if r["auto_pass"] is not None]
        # outlier = a run that took more than 3x the median time of the same question
        outliers = []
        for r in rs:
            same = [x["wall_s"] for x in rs if x["case_id"] == r["case_id"]]
            if len(same) > 1 and r["wall_s"] > 3 * statistics.median(same) and r["wall_s"] > 20:
                outliers.append(f"{r['case_id']} run{r['run']} ({r['wall_s']:.0f}s, {r['tok_per_s']} tok/s)")
        lines.append(f"| {m} | {len(rs)} | {med_wall:.2f} | {statistics.mean(walls):.2f} | {max(walls):.1f} | "
                     f"{statistics.median(tps):.1f} | {min(tps):.1f} | {statistics.median(toks):.0f} | "
                     f"{sum(chk)}/{len(chk)} | {len(outliers)} |")
        tag = sum(1 for r in rs if "<think>" in r["content"].lower())
        think_field = sum(1 for r in rs if r.get("thinking"))
        details.append((m, outliers, tag, think_field))
    print("\n".join(lines))

    print("\nPer-model details:")
    for m, outliers, tag, think_field in details:
        print(f"- {m}")
        print(f"    answers containing a <think> tag in the text : {tag}")
        print(f"    answers with a separate 'thinking' field     : {think_field}")
        for o in outliers:
            print(f"    slow outlier: {o}")

    print("\nQuestions where repeated runs disagreed (non-reproducible):")
    found = False
    for m in meta["models"]:
        for cid in sorted({r["case_id"] for r in ok if r["model"] == m}):
            rs = [r for r in ok if r["model"] == m and r["case_id"] == cid]
            if len(rs) > 1 and (len({r["auto_pass"] for r in rs}) > 1 or len({r["content"] for r in rs}) > 1):
                found = True
                print(f"- {m} {cid}: auto checks {[r['auto_pass'] for r in rs]}, "
                      f"identical text: {len({r['content'] for r in rs}) == 1}")
    if not found:
        print("- none")


if __name__ == "__main__":
    main()
