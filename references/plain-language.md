# Plain Language

## Goal

Make the guide sound like a reliable colleague explaining the source after reading it, not like a consulting report, strategy slogan, or GPT-generated abstraction.

## Feedback This Addresses

When readers say "black jargon", "too GPT", "not plain enough", or "make it more direct", they usually mean:
- The output repeats internal meeting terms without explanation.
- It turns ordinary discussion into abstract frameworks.
- It says "path", "upgrade", "prove value", or "guardrail" when the source only means "what changed", "how to count it", or "what to avoid".
- It labels itself as simple instead of simply being clear.

## Required Pass Before Drawing

Before writing the visible SVG text:

1. List source terms that may be internal jargon.
2. For each term, choose one action:
   - Replace with direct wording.
   - Keep because it is a real metric or team name, and explain once.
   - Move to a small glossary if it must remain.
3. Rewrite headings and card copy around:
   - What happened.
   - What is stuck.
   - Why it matters.
   - How success will be counted.
   - What needs to happen next.
   - What risk to avoid.
4. Scan the visible copy for packaging words and remove them unless they are source-critical.
5. Match structural labels to the source language. If the guide is mostly Chinese,
   localize labels such as `So what`, `Turning point`, `Recommended reading path`,
   `Source`, and `Label note`.
6. Explain unavoidable abbreviations once, either inline or in a compact
   `关键口径` / `术语说明` note. Do this before using several internal tokens
   such as `LT`, `Q-P RAG`, `US/ROW`, `ADSO`, `USTS`, `GSB`, `CUPED`,
   `GMV`, or `AOV` in visible copy.

## Avoid In Visible Output

Avoid labels that call attention to the style:
- "plain language"
- "simple version"
- "in other words"
- "plain explanation"
- "jargon translation"

Avoid English structural labels in a Chinese guide unless they are source terms:
- "So what" -> "这意味着什么" or "决策含义"
- "Turning point" -> "转折点"
- "Recommended reading path" -> "建议阅读路径"
- "Source" -> "来源"
- "Label note" -> "标签说明"

Avoid defaulting to abstract packaging words:
- value proof / 价值证明
- path / 路径
- lever / 抓手
- closed loop / 闭环
- guardrail / 守门
- cognitive upgrade / 认知升级
- transformation / 转向
- methodology / 方法论
- framework / 框架
- sedimentation / 沉淀

These words are not banned. If one is the actual source concept, keep it only when the surrounding sentence explains the concrete thing.

## Prefer

Use direct sentences:
- "不能只看图文数字好不好看，要看搜索整体有没有变好。"
- "先查清楚：内容不够好，还是系统没有把好内容排出来。"
- "这件事能做，但要先说清楚怎么算成功。"
- "短期点击涨了，不代表长期收益一定安全。"

Use section labels that name the real issue:
- "现状是什么"
- "真正卡住的地方"
- "先说清楚怎么算成功"
- "接下来补哪些材料"
- "要防什么"

## Examples

| Too packaged | Better |
| --- | --- |
| 从规模追赶到价值证明 | 不能只问能不能涨，要问涨得值不值 |
| 建立内外流统一口径与 LT 守门 | 先定清楚内流和外流怎么算一笔账 |
| Q3 OKR 建议拆法 | Q3 可以拆成四件事 |
| 决策守门 | 要防什么 |
| 图文优势价值是否成立 | 图文是不是真的更适合某些搜索 |

## Final Copy Check

Before rendering, check:
- Would a non-attendee who understands the business know what happened?
- Are unavoidable abbreviations explained once, such as `LT`, `US`, or `query`?
- If the guide keeps 3+ internal abbreviations, does it include a glossary or
  first-use explanation?
- Are structural labels in the same language as the guide?
- Are section titles useful without the body text?
- Did the output remove visible "plain version" labels?
- Does each card say a concrete thing, not only a category?
