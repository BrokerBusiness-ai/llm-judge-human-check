# Can an LLM judge score how checkable AI safety commitments are?

Analysis plan, version 1.0, fixed on 30 December 2026, before any rating. Author: Marek Porycki.

**Question.** Does an LLM judge agree with a human rater when both score excerpts from AI companies' safety frameworks with the same rubric?

**Material.** 60 excerpts from 8 public frameworks (`sources_used.json`). For each of 5 questions based on the EU Code of Practice, Safety and Security chapter: 9 excerpts drawn from passages with at least two relevant keywords and 3 contrast excerpts drawn from the rest. Seed 20261230. Company and product names are masked.

**Rubric.** `rubric.json`: 0 absent, 1 general, 2 checkable, N cannot judge. The examples are invented.

**Human ratings.** Marek Porycki rates all 60 excerpts, then 10 of them again. A second independent rater does the same if available. Raters do not see judge scores. The judge script refuses to run before a human rating file exists.

**Judge.** Claude Sonnet through Claude Code, one excerpt per call, 3 runs of prompt A and 1 run of prompt B, which lists the scale from 2 to 0. The exact model name is recorded in `judge_scores.csv`.

**Primary result.** Quadratic weighted kappa between Marek Porycki's first ratings and the judge's median over the 3 runs of prompt A, with a 95% bootstrap interval (5,000 resamples of excerpts).

**Secondary results.** Exact agreement, mean score difference, rater test-retest, agreement between human raters, share of excerpts with identical scores in all 3 runs, prompt A against prompt B. Results per question (12 excerpts each) are descriptive only. N scores are excluded from kappa and counted separately.

**Precision.** In a simulation with 60 excerpts, the 95% range of kappa was 0.47 to 0.86 when average kappa was 0.69. The study can separate poor from good agreement. It cannot compare companies.

**Limits.** Excerpts lose context. The keyword draw does not represent whole documents, so scores say nothing about a company's overall compliance. One rater is not ground truth. The judge is an Anthropic model and one of the documents is Anthropic's.
