# Working in this repository

Guidance for coding agents (Codex, Claude Code) and human contributors. Read it before changing anything.

## What this repository is

A research prototype that turns selected Chinese AIGC provisions into machine-readable controls, and a paper about how such controls overreach. It is not a compliance product. All records are synthetic. Interpretations are a single author's; independent legal review and a second-coder study are pending.

## Figures that must stay consistent

These numbers appear in the README, the paper, the author's CV and portfolio site, and materials sent to an outside lawyer. Do not change them as a side effect. If a code change alters one, say so in the PR description and list every place that must be updated.

| Figure | Value | Source of truth |
|---|---|---|
| Source instruments | 5 | `legal-corpus/source-index.csv` |
| Structured norms | 11 | `norms/` |
| Controls | 13 | `mappings/clause-to-control.yml` |
| Validation cases (current) | 31 | `examples/validation-cases.yml` |
| Designed cases at the evaluated snapshot | 21, all passed | paper, Section 6 |
| Targeted counterexamples with a recorded baseline | 11 | `examples/boundary-diagnostics.yml` |
| Counterexamples that deviated at the snapshot | 7 | `python -m src.replay` |
| Defects behind those 7 | 5 | paper, Table 2 |
| Boundary diagnostics in total | 13 (11 + 2 added with the fixes) | `examples/boundary-diagnostics.yml` |

The 13 controls include the December 2026 legal design decisions: the complaint duty split into a standing mechanism control and a per-complaint handling control, the GB metadata first-write rule, the filing scope, and the negative-result rule. A version of `main` with 12 controls predates those decisions. Do not "correct" 13 back to 12.

Seven deviations map to five defects because two unattributed-review cases share one defect, and the empty-string and null metadata cases share one. Write "seven of 11 counterexamples deviated, tracing to five defects", not "five of 11".

## Branches

- `main`: code, data, and the Norm Explorer.
- `paper/icail2027`: the ICAIL 2027 submission draft. The venue is double-blind. Keep the draft anonymous: no author name, no link to this repository or the author's site.

## Checks to run before opening a PR

```bash
pip install -r requirements.txt pytest
python -m pytest -q
python -m src.validator
python -m src.demo
python -m src.replay          # exits nonzero if any current case deviates
python scripts/build_explorer.py && git diff --exit-code docs/explorer
```

CI runs the same steps. Do not merge with failing CI.

## Rules for changes

- A test that passes is not proof that a control is legally right. When you change routing, add or update an expected-outcome case in `examples/` that states the intended route, not only a regression snapshot.
- Do not weaken a review gate to make a test pass. If a control routes to `review`, a reviewer conclusion cannot overturn a failed evidence test.
- Keep historical results (`before_fix_9694fb3`) unchanged. They record what the snapshot did.
- No real personal data, contracts, or company material in this repository. It is public.
- Describe results as routing behavior, not legal conclusions.
