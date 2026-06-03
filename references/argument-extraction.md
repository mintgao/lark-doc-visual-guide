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
- Compress repeated examples that prove the same point.
- Separate stated claims from inferred claims.
- Keep caveats that prevent a wrong decision.
- Prefer one sharp thesis over several vague themes.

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
