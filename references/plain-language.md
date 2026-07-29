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
7. Run the Humanizer workflow below on every visible title, section label,
   card sentence, table cell, conclusion, research boundary, reading path, and
   source note before rendering.

## Humanizer Workflow

Use the named Humanizer skill when it is available, especially when the user
explicitly requests Humanizer or asks for a portrait long-form guide.

1. Draft the complete visible copy before drawing.
2. Pass every visible string through Humanizer, including small labels and
   provenance text. Do not humanize only the headline paragraphs.
3. Compare the revised copy against the extraction notes.
4. Restore any changed metric, denominator, time window, sample, scope,
   qualification, inference label, or source name.
5. Scan the final visible copy for punctuation or style constraints required by
   the installed Humanizer skill.

Humanizer may improve wording and rhythm. It must not:
- strengthen an observation into proof;
- turn qualitative evidence into a population estimate;
- remove a caveat to make a card shorter;
- replace a real metric, product, team, or experiment name with casual wording;
- add personality, humor, or first-person opinion to an executive guide.

If no Humanizer skill is available, run the built-in audit below and say in the
final response that the fallback audit was used.

## Humanized Copy Audit

Use this as a final pass to remove AI-sounding or consultant-sounding residue.
The goal is not to add personality. The goal is to make the guide sound like a
colleague who understood the source and is saying the concrete point.

Replace or remove:
- Significance inflation: do not turn a small observation into a "pivotal
  transformation", "deep change", or "strategic milestone".
- Vague authority: avoid "experts believe", "data shows", or "the team proved"
  unless the source names the owner, metric, or evidence.
- Formulaic contrast: replace "not only X, but also Y" with the actual decision
  or tradeoff.
- Rule-of-three filler: avoid three-part lists that sound balanced but do not
  reflect three source-backed points.
- Promotional verbs: replace "empower", "unlock", "showcase", "boast",
  "赋能", "释放", "打造", and "彰显" with what changed, who acts, or what
  result moved.
- Signposting: remove "here is", "let's look at", "in conclusion", "下面从",
  and similar visible setup text.
- Generic endings: avoid "future looks bright", "持续推进", "迈向成功", or
  "形成闭环" unless the source says what will happen next and how it will be
  checked.

Do not:
- Drop a denominator, time window, target, baseline, confidence caveat, or
  unread-source note just to make a sentence shorter.
- Replace a precise source term with a casual phrase when the term is a real
  metric, product name, team name, experiment arm, or legal/compliance label.
- Add emotional warmth, jokes, or first-person voice to executive or decision
  guides unless the source itself uses that voice.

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
| AI Search 正在开启搜索体验的深度变革 | AI Search 现在卡在两件事：答案质量不稳，评估口径还没统一 |
| 这不仅是指标提升，更是业务价值闭环 | 点击涨了还不够，要看长期留存和负反馈有没有变坏 |
| 在复杂挑战下持续推进高质量增长 | 现在的问题是好内容不够，排序也没有稳定把它推上去 |

## Final Copy Check

Before rendering, check:
- Would a non-attendee who understands the business know what happened?
- Are unavoidable abbreviations explained once, such as `LT`, `US`, or `query`?
- If the guide keeps 3+ internal abbreviations, does it include a glossary or
  first-use explanation?
- Are structural labels in the same language as the guide?
- Are section titles useful without the body text?
- Did the output remove visible "plain version" labels?
- Did the output remove AI-sounding inflation, vague authority, formulaic
  contrast, promotional verbs, and generic endings?
- Does each card say a concrete thing, not only a category?
- Did Humanizer preserve the strength and boundaries of every source claim?
- Does the research-boundary note read as clearly as the main conclusion?
