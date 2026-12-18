"""
Merges two result files into ONE report: every model from file A except qwen3, plus qwen3 from file B.
Use it when qwen3 had to be measured again (e.g. after fixing the thinking setup).

Usage (from the repo root):
    python tests/model_eval/merge_results.py <fileA.json> <fileB.json>
"""
import datetime as dt
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import run_model_eval as ev  # noqa: E402


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def main():
    if len(sys.argv) != 3:
        sys.exit("Usage: python tests/model_eval/merge_results.py <fileA.json> <fileB.json>")
    a, b = load(sys.argv[1]), load(sys.argv[2])
    keep = [m for m in a["meta"]["models"] if not m.startswith("qwen3")]
    new = [m for m in b["meta"]["models"] if m.startswith("qwen3")]
    if not new:
        sys.exit("File B contains no qwen3 results.")
    models = keep + new
    results = [r for r in a["results"] if r["model"] in keep] + [r for r in b["results"] if r["model"] in new]
    meta = dict(a["meta"])
    meta["models"] = models
    meta["runs"] = f"{a['meta']['runs']} (qwen3: {b['meta']['runs']})"
    for k in ("qwen3_mode", "qwen3_num_predict"):
        if k in b["meta"]:
            meta[k] = b["meta"][k]
    offload = {**a["meta"].get("offload", {}), **b["meta"].get("offload", {})}
    meta["offload"] = {m: offload.get(m) for m in models}
    meta["timestamp"] = dt.datetime.now().strftime("%Y-%m-%d %H:%M")
    meta["merged_from"] = [os.path.basename(sys.argv[1]), os.path.basename(sys.argv[2])]
    outdir = os.path.dirname(os.path.abspath(sys.argv[1]))
    stamp = dt.datetime.now().strftime("%Y%m%d_%H%M%S")
    jpath = os.path.join(outdir, f"results_merged_{stamp}.json")
    mpath = os.path.join(outdir, f"results_merged_{stamp}.md")
    with open(jpath, "w", encoding="utf-8") as f:
        json.dump({"meta": meta, "results": results}, f, ensure_ascii=False, indent=2)
    with open(mpath, "w", encoding="utf-8") as f:
        f.write(ev.build_markdown(meta, results))
    print(f"Merged: {', '.join(models)}\n  JSON  : {jpath}\n  Report: {mpath}")


if __name__ == "__main__":
    main()
