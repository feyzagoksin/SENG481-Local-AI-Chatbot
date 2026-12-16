"""
Helper for the MANUAL quality scoring (Table 3 of the report). YOU give the scores; this script only
shows the answers, records your scores and computes the averages.

Model names are hidden (answers are labelled A, B, C in random order) so the scoring is fair.

Usage (from the repo root):
    python tests/model_eval/score_answers.py
    python tests/model_eval/score_answers.py docs/model_evaluation/results_merged_XXXX.json

Your progress is saved after every question; you can stop with q and continue later.
"""
import glob
import json
import os
import random
import statistics
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import run_model_eval as ev  # noqa: E402

OUTDIR = os.path.join("docs", "model_evaluation")
SCORES = os.path.join(OUTDIR, "manual_scores.json")
CRITERIA = ["Accuracy", "Language", "Instruction following"]
CONTEXT = "Context"


def find_results():
    if len(sys.argv) > 1:
        return sys.argv[1]
    for pattern in ("results_merged_*.json", "results_*.json"):
        files = sorted(glob.glob(os.path.join(OUTDIR, pattern)))
        if files:
            return files[-1]
    sys.exit("No results file found in docs/model_evaluation/")


def ask(label, needed):
    names = CRITERIA + ([CONTEXT] if needed == 4 else [])
    while True:
        raw = input(f"  Answer {label} -> scores for {', '.join(names)} "
                    f"({needed} numbers 1-5, or ONE number for all; s = skip, q = save and quit): ").strip().lower()
        if raw in ("s", "q"):
            return raw
        parts = raw.replace(",", " ").split()
        if parts and all(p in "12345" and len(p) == 1 for p in parts):
            nums = [int(p) for p in parts]
            if len(nums) == 1:
                return nums * needed
            if len(nums) == needed:
                return nums
        print("  Please type", needed, "numbers between 1 and 5 (example:", " ".join(["4"] * needed) + ").")


def table(models, scores):
    lines = ["| Model | Accuracy | Language | Instruction following | Context | Answers scored |",
             "| --- | --- | --- | --- | --- | --- |"]
    for m in models:
        rows = [v for k, v in scores.items() if k.endswith("|" + m)]
        if not rows:
            lines.append(f"| {m} | - | - | - | - | 0 |")
            continue
        def avg(i):
            vals = [r[i] for r in rows if len(r) > i]
            return f"{statistics.mean(vals):.2f}" if vals else "-"
        lines.append(f"| {m} | {avg(0)} | {avg(1)} | {avg(2)} | {avg(3)} | {len(rows)} |")
    return "\n".join(lines)


def main():
    path = find_results()
    data = json.load(open(path, encoding="utf-8"))
    models = data["meta"]["models"]
    results = [r for r in data["results"] if "error" not in r and r.get("run", 1) == 1]
    scores = json.load(open(SCORES, encoding="utf-8")) if os.path.exists(SCORES) else {}
    print(f"Results file: {path}\nProgress file: {SCORES}\n")
    print("Scale: 1 = very bad, 2 = weak, 3 = acceptable, 4 = good, 5 = very good.")
    print("An empty answer (model gave no final answer) = 1 for Accuracy and Instruction following.\n")

    quit_now = False
    for case in ev.CASES:
        if quit_now:
            break
        answers = [r for r in results if r["case_id"] == case["id"]]
        todo = [r for r in answers if f"{case['id']}|{r['model']}" not in scores]
        if not todo:
            continue
        needed = 4 if case["cat"] == "Context" else 3
        order = list(answers)
        random.Random(case["id"]).shuffle(order)
        print("=" * 78)
        print(f"Question {case['id']}  [{case['cat']}, {case['lang']}]  -  expected: {case['desc']}")
        for t in case["turns"]:
            print("  >>", t)
        print()
        for label, r in zip("ABC", order):
            text = r["content"].strip() or "[EMPTY - no final answer]"
            if len(text) > 700:
                text = text[:700] + " ...[shortened]"
            print(f"--- Answer {label} ---\n{text}\n")
        for label, r in zip("ABC", order):
            key = f"{case['id']}|{r['model']}"
            if key in scores:
                continue
            got = ask(label, needed)
            if got == "q":
                quit_now = True
                break
            if got == "s":
                continue
            scores[key] = got
        json.dump(scores, open(SCORES, "w", encoding="utf-8"), indent=2)

    print("\n" + "=" * 78 + "\nTable 3 - manual quality scores (average of your scores)\n")
    out = table(models, scores)
    print(out)
    with open(os.path.join(OUTDIR, "manual_scores_table.md"), "w", encoding="utf-8") as f:
        f.write(out + "\n")
    done = len(scores)
    total = len(ev.CASES) * len(models)
    print(f"\nScored {done} of {total} answers. Table saved to docs/model_evaluation/manual_scores_table.md")
    if done < total:
        print("Run the same command again to continue where you stopped.")


if __name__ == "__main__":
    main()
