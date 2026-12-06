# TCR Ranking Audit

[Project page](https://liuwenxu44-hub.github.io/tcr-ranking-audit/) · [v1.0.0](https://github.com/liuwenxu44-hub/tcr-ranking-audit/releases/tag/v1.0.0)

Audit existing ranking scores without training a predictor. Compare non-interpolated average precision (AP) with three descriptive references: a constant score, a strict random order, and random assignment of the observed score blocks with ties preserved. Report how much of the candidate roster each method scores, and compare methods on their shared scoreable candidates.

## Quick start

Use Python 3.12+; no third-party dependencies. From the repository root:

```sh
python src/audit.py tables example demo
python src/tests.py
python src/math_check.py
```

The output directory must not already exist. Expected synthetic output is in [example_expected](example_expected/). Run the command on `example/` without editing those files to reproduce it.

| Input | Required columns or fields |
| --- | --- |
| `roster.csv` | `query,candidate,label`; label is binary. |
| `scores.csv` | `query,candidate,method,score`; a blank score records a missing score. |
| `config.json` | Method names, comparison groups, score direction, and whether the provided roster is complete. See the [example config](example/config.json). |

Start with `summary.csv` for method-specific and shared-set comparisons, `by_query.csv` for denominators and tied-score AP, and `coverage_changes.csv` for the candidates retained on shared sets. Missing and absent scores are not automatically negatives. Single-class queries may contribute coverage but not ranking summaries.

For synthetic query Q1, method A has AP 0.750. The prevalence baseline is 0.500, the strict random reference is about 0.681, and the reference that preserves A's tie blocks is 0.625. These benchmarks answer different questions; they are not interchangeable.

## Scope and citation

The public software edition comes with invented examples only. It does not include assay records, fitted models, study results, manuscript material, or study-specific replay inputs. It does not establish biological recognition, training-set independence, or statistical significance. See [CITATION.cff](CITATION.cff) and the [MIT license](LICENSE).
