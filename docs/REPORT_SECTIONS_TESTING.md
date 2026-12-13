# Ready-made skeleton for the report: "Model Comparison" and "Testing and Results"

Give the sections below to member 7 (report). Fill the `[...]` parts with YOUR REAL results.
The report must contain only results that were actually measured; do not write anything you did not measure.

## Model Comparison
**Method.** Three models (qwen2.5:1.5b, qwen2.5:3b, qwen3:4b) were evaluated on the same Ollama version, on the same
hardware and with the same generation settings (temperature=0, seed=42, at most 512 tokens). The test set consists of
12 questions: Turkish and English knowledge, logic/math, instruction following, multi-turn context, code and open-ended
questions. Each question was run [N] times; the speed values are averages. Quality was determined by manually scoring
each answer on a 1–5 scale for accuracy, language, instruction following and use of context.

**Test environment.** [Processor, RAM, GPU, operating system, Ollama version: copy from Section 1 of results_*.md.]

**Results.** [Paste the Section 2 speed table and the average quality score table.]

**Discussion.** [Fastest / highest quality / best-in-Turkish model; the speed–quality trade-off; the recommended default
model and why. Write only sentences that rest on numbers in the tables.]

## Testing and Results
**Test strategy.** Unit tests (pytest) cover the database, chat context preparation, the backend API and the
performance/export modules; real model calls were replaced with mocks so the tests stay fast and repeatable.
Real model behavior was verified with a separate model evaluation and live tests. At the system level, offline operation
and 15 end-to-end user flows were tested manually.

**Results.** Automated tests: [X] tests, [Y] passed, [Z] skipped (screenshot of the `python -m pytest tests -v` output).
Offline test: [all 3 models replied with the internet off / ...: Section 2 table of TEST_PLAN.md.]
E2E: [table of E1–E15].

**Bugs found and fixes.** [From the bug table: how many bugs were found, in whose module, how they were fixed, and how
each fix was verified.]

**Limitations.** [Small sample (12 questions), a single hardware setup, the subjectivity of manual scoring, etc. Be honest.]
