# Argument Extraction

## Core Model

Model the document as an argument, not as a table of contents.

Capture:

| Field | Question |
| --- | --- |
| Thesis | What is the source trying to prove or make possible? |
| Diagnosis | What is true now, broken, risky, or newly observed? |
| Evidence | Which numbers, examples, or observations change belief? |
| Turn | Where does the document shift from context to insight, or from diagnosis to plan? |
| Recommendation | What should happen next? |
| So what | What decision or action should the reader carry away? |
| Reading path | Which original sections should a skeptical reader inspect first? |

## Extraction Rules

- Preserve exact metrics when they support the conclusion.
- For every prominent metric, keep the decision-critical denominator or scope:
  sample size, TopN, search type, date window, experiment arm, or geography.
- Compress repeated examples that prove the same point.
- Separate stated claims from inferred claims.
- Keep caveats that prevent a wrong decision.
- When the source says the sample is small, significance is weak, or a metric is unstable,
  carry that caveat into the guide instead of letting the number look decisive.
- Prefer one sharp thesis over several vague themes.

## Decision Metric Minimum Evidence Package

When a number changes the recommendation, keep the smallest context needed to
avoid a wrong decision. This is especially important for `显著`, `不显著`,
`Meet`, `Below`, `pvalue`, target gaps, `pp`, and launch or rollout calls.

Include at least the relevant items:
- Date window or experiment period.
- Experiment arm, segment, geography, or traffic scope.
- Sample size or denominator when the source provides one.
- Threshold, target, or baseline used to judge Meet/Below.
- Significance caveat, instability caveat, or "not independently recomputed".
- Unread linked source note if a linked report could change the interpretation.

Do not let a single green number imply "safe to launch" when the same source
shows country, segment, sample, or guardrail risks.

## Inference Labels

Use explicit labels when needed:

```text
Stated: The document says online and offline evaluation criteria diverge.
Inferred: The proposed guide likely aims to reduce reviewer disagreement.
Uncertain: The source does not show whether the metric is statistically stable.
```

## Triage

Keep:
- Section titles that define the reading path.
- Explicit conclusions and callouts.
- Metrics, owners, stages, loops, or thresholds that change the decision.
- Risks, assumptions, or open questions that affect adoption.
- Metric definitions that prevent confusing supply, ranking, quality, and outcome measures.

Drop or compress:
- SQL, sampling notes, raw table rows, and screenshots unless they are the evidence.
- Long examples that reinforce the same conclusion.
- Links that do not affect the visual argument.
- Minor branches that do not change the thesis.

## Output Sketch Before Drawing

Before rendering, write this in notes:

```text
Title:
One-line thesis:
Plain reader version:
Visual form:
Zones:
1.
2.
3.
So what:
Reading path:
```

The sketch fields may use English internally, but visible labels should be localized
to the source language. For a Chinese guide, render `Turn` as `转折点`,
`So what` as `这意味着什么` or `决策含义`, and `Reading path` as `建议阅读路径`.
