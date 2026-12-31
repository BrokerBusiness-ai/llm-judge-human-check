# Repeatable is not the same as correct: checking an LLM judge against a human rater

Author: Marek Porycki, psychologist and developer, Białystok, Poland. December 2026.

An LLM judge scored how checkable 60 commitments from 8 public AI safety frameworks are. I scored the same excerpts with the same rubric. The judge was very consistent with itself, but it gave my score only about half of the time.

## Results

| | Judge gives a score (planned) | Judge must show evidence (exploratory) |
|---|---|---|
| Same score as the human rater | 31 of 60 (52%) | 33 of 60 (55%) |
| Quadratic weighted kappa (95% interval) | 0.58 (0.42 to 0.70) | 0.60 (0.42 to 0.74) |
| Same score in all 3 runs | 93% | 80% |
| Middle score used (human rater: 15 of 60) | 35 to 37 of 60 per run | 22 of 60 |
| Disagreements by two points | 0 | 2 |

- **Human test-retest:** 9 of 10 repeated excerpts got the same score.
- **Scale order:** listing the scale from 2 to 0 instead of 0 to 2 left 55 of 60 scores unchanged (92%).
- **Quotes:** in the evidence version, every quote the judge gave was found in the excerpt.

The evidence version was added after the main results were known. The judge no longer gives a number: it copies the passage, names what can be checked, and a fixed rule turns that into a score. It used the middle score less often. The difference in agreement is too small to call an improvement.

### Score distribution

| | 0 absent | 1 general | 2 checkable |
|---|---|---|---|
| Human rater | 21 | 15 | 24 |
| Judge gives a score (median of 3 runs) | 14 | 36 | 10 |
| Judge must show evidence (median of 3 runs) | 16 | 22 | 22 |

### Confusion matrices

Rows are the human scores. Columns are the judge's median scores.

| Human score | Judge gives a score: 0 | 1 | 2 | Evidence version: 0 | 1 | 2 |
|---|---|---|---|---|---|---|
| 0 | 10 | 11 | 0 | 10 | 10 | 1 |
| 1 | 4 | 11 | 0 | 5 | 6 | 4 |
| 2 | 0 | 14 | 10 | 1 | 6 | 17 |

### Same score as the human rater, by question (12 excerpts each, descriptive only)

| Question | Judge gives a score | Judge must show evidence |
|---|---|---|
| Risk threshold | 3 | 3 |
| Evaluation method | 3 | 7 |
| Decision rule | 7 | 5 |
| Security | 10 | 7 |
| Accountability and external check | 8 | 11 |

### Error analysis

The planned judge disagreed with the human rater on 29 excerpts.

- **Human 2, judge 1 (14 excerpts).** The judge often asked for more detail than the rubric requires, although one named method, role or step is enough for 2. In the evidence version, 10 of these 14 became 2.
- **Human 0, judge 1 (11 excerpts).** Seven of these concern risk thresholds. The excerpt mentions a threshold but does not define it. The judge's comments say so, yet it still gave 1. The evidence version fixed none of the 11.
- **Human 1, judge 0 (4 excerpts).** Both judge versions gave 0. Here the human score may be the weaker one, and a second rater is needed to settle it.

Asking for evidence corrected 10 of the 29 disagreements and created 8 new ones. The remaining problem is the border between 0 and 1: the rubric does not say how to score a passage that names a topic without committing to anything. That should be fixed in the rubric before a larger study.

## Method

The questions follow the EU Code of Practice, Safety and Security chapter: risk thresholds, evaluation, decisions, security, and accountability. Scale: 0 absent, 1 general, 2 checkable. Company names were masked. The plan was fixed before rating, and the judge ran only after the human ratings were saved. Judge model: claude-sonnet-5-5 through Claude Code.

## Limits

- One human rater is not ground truth. A second independent rater is the most important missing step.
- The human ratings took 14 minutes, with a median of 10 seconds per excerpt. Slower rating might give different scores.
- 60 excerpts give wide intervals. Results per question are descriptive only.
- Excerpts lose context, and the draw favours passages with relevant keywords. The scores say nothing about any company's overall compliance.
- The judge is an Anthropic model, and one of the documents is Anthropic's.

## Files

- `PLAN.md`: analysis plan, fixed on 30 December 2026
- `rubric.json`: scale, rules, questions and invented examples
- `items_public.csv`, `sources_used.json`: document, page and SHA-256 for every excerpt
- `ratings/`: human ratings with times
- `judge_scores.csv`, `judge_scores_evidence.csv`: judge scores, without its text comments
- `results.json`, `results_evidence.json`: full results
- `build_items.py`, `judge.py`, `judge_evidence.py`, `analyse.py`, `rating_template.html`: code

Excerpt texts are not redistributed. `python build_items.py` downloads the public documents and rebuilds them in `local/`. If a company replaces its file, the excerpts will differ, so compare the SHA-256 values.

```
pip install pymupdf numpy
python build_items.py
python judge.py            # needs Claude Code
python judge_evidence.py
python analyse.py
```
