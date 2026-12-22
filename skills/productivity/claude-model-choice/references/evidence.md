# Evidence for Claude model choice

Everything here was read on 2026-12-22. The Artificial Analysis figures were parsed from the data embedded in its pages, not transcribed from a rendered table.

## Artificial Analysis table

Source: the [Artificial Analysis model leaderboard](https://artificialanalysis.ai/leaderboards/models), Intelligence Index v5.1. Cost is the weighted average cost per Intelligence Index task at API list prices. Minutes is output tokens divided by end-to-end output speed, per task. The index mixes reasoning, knowledge and coding evaluations, so it is not an agentic coding benchmark.

Artificial Analysis says v5.1 scores are not directly comparable with v5.0.2. The 2026-11-12 version of this table used v5.0.1, so a changed number for Haiku or Fable does not mean the model changed.

Rows are sorted by cost.

| Setting | Index | Cost | Minutes | First answer token (s) | Position |
| --- | --- | --- | --- | --- | --- |
| Haiku 5.5 low | 17 | $0.18 | 2.9 | 4.51 | Frontier |
| Haiku 5.5 medium | 22 | $0.46 | 5.1 | 9.12 | Frontier, but Sonnet low doubles the score in half the time for 20% more cost |
| Sonnet 5.6 low | 46 | $0.56 | 2.7 | 5.63 | Frontier, and the fastest setting |
| Sonnet 5.6 medium | 49 | $0.74 | 3.4 | 9.09 | Frontier |
| Haiku 5.5 high | 26 | $0.84 | 8.1 | 17.43 | Loses to Sonnet low on score, cost and time |
| Haiku 5.5 xhigh | 31 | $1.33 | 11.4 | 42.75 | Loses to Sonnet low on all three |
| Sonnet 5.6 high | 54 | $1.42 | 5.9 | 14.47 | Frontier by two cents. Opus low scores five points more in less time |
| Opus 5.6 low | 59 | $1.44 | 4.2 | 6.65 | Frontier |
| Opus 5.6 medium | 59 | $1.62 | 4.6 | 6.97 | Frontier, 0.2 points over low |
| Opus 5.6 high | 61 | $2.20 | 5.7 | 13.48 | Frontier |
| Haiku 5.5 max | 34 | $2.28 | 18.3 | 170.88 | Loses to Sonnet low on all three |
| Sonnet 5.6 xhigh | 57 | $2.83 | 10.3 | 39.64 | Loses to Opus low on all three |
| Opus 5.6 xhigh | 62 | $3.48 | 8.8 | 23.75 | Frontier |
| Fable 5.2 low | 51 | $3.74 | 7.0 | 9.88 | Loses to Opus low on all three |
| Fable 5.2 medium | 54 | $4.61 | 8.6 | 11.84 | Loses to Opus low on all three |
| Sonnet 5.6 max | 59 | $7.89 | 21.9 | 147.83 | Loses to Opus high on all three |
| Fable 5.2 high | 58 | $11.00 | 18.7 | 22.61 | Loses to Opus low on all three |
| Opus 5.6 max | 65 | $11.56 | 26.1 | 120.74 | Frontier, three points for 3.3 times Opus xhigh |
| Fable 5.2 xhigh | 59 | $18.26 | 30.3 | 67.32 | Loses to Opus high on all three |
| Fable 5.2 max | 62 | $32.63 | 51.3 | 243.73 | Loses to Opus xhigh on all three, by 0.4 points on score |

Haiku's cost is mostly input. About three quarters of it is cached context that an agent loop writes and reads again. Haiku 5.5 is also the only current model [priced by prompt length](https://platform.claude.com/docs/en/about-claude/pricing#long-context-pricing): $0.10 in and $0.50 out per million tokens up to 100,000 prompt tokens, and five times that above. A short task costs far less than the index average suggests.

## How the frontier was worked out

A setting is on the cost frontier when no cheaper setting scores as high. Sorted by cost, that is every row whose score beats all rows above it, using unrounded scores.

- On cost: Haiku low and medium, Sonnet low, medium and high, then Opus low, medium, high, xhigh and max. No Fable setting is on it, so the frontier without Fable is the same.
- On time: Sonnet low and medium, then Opus low, medium, high, xhigh and max.

The skill picks from the cost frontier. It skips Haiku medium and Sonnet high for the reasons in the table, and Opus low because Anthropic starts Opus at medium. It adds Fable rows for judgment and for the work Anthropic picks Fable for.

The steps up the frontier cost very different amounts per point. Sonnet medium to Opus medium buys ten points for $0.88. Opus medium to high buys two points for $0.58. Opus high to xhigh buys one point for $1.28. Opus xhigh to max buys three points for $8.08.

## Stored knowledge

Anthropic publishes no model sizes, so that Fable is larger than Opus is an inference. It rests on Fable's price, twice that of Opus, on Anthropic calling it "Anthropic's most capable model open to all customers", and on factual recall. Recall comes from [AA-Omniscience v1.1](https://artificialanalysis.ai/evaluations/omniscience), 3,000 questions, read from the same leaderboard data. Accuracy is the share of all questions answered correctly. Hallucination rate is the share of the remaining questions answered wrongly instead of declined. Each range runs over the five effort levels.

| Model | Accuracy | Hallucination rate |
| --- | --- | --- |
| Fable 5.2 | 76% to 79% | 56% to 60% |
| Opus 5.6 | 74% to 76% | 31% to 36% |
| Sonnet 5.6 | 69% to 72% | 35% to 43% |
| Haiku 5.5 | 30% to 35% | 34% to 40% |

Fable at low (76.3%) matches Opus at max (76.2%), and effort moves each model by five points at most. That fits effort adding reasoning, not knowledge. No source here measures judgment. Sending it to Fable is the skill owner's decision, and the recall figures are consistent with it.

## Plan rules

Source: [Claude Fable models on your plan](https://support.claude.com/en/articles/15424964-claude-fable-models-on-your-plan).

- On Max, Ultra and premium seats, up to half of the weekly usage limit can go to Fable at no extra cost. The half is a share of the weekly limit and adds nothing to it.
- Fable models "draw from your plan's regular weekly usage limits and use them faster than other Claude models". The article gives no multiplier.
- Past the Fable share, the choices are usage credits at API rates or another model.
- On Pro and standard seats, Fable runs on usage credits from the first request. This skill assumes Max or Ultra.
- The article covers Fable 5.2, 5.1 and 5 as one group. It does not mention Opus 5.6 or Sonnet 5.6.

[claude.com/pricing](https://claude.com/pricing) gives Max a five-hour limit as well as a weekly one, and says Ultra has no five-hour limit for verified accounts.

Treating Artificial Analysis cost as the relative draw on the allowance is an assumption. Anthropic does not publish how each model is weighted.

## Anthropic's guidance by task

Sources, newest first:

- [Getting the most out of Opus 5.6](https://claude.dev/blog/getting-the-most-out-of-opus-5-6/) (Addy Osmani, 2026-12-21), "blog" below.
- [Choosing the right model](https://platform.claude.com/docs/en/about-claude/models/choosing-a-model) and the [effort guide](https://platform.claude.com/docs/en/build-with-claude/effort), "docs" below. Both name the 5.6 models and carry no date.
- [Which Claude model should you build with?](https://claude.dev/blog/which-claude-model-should-you-build-with/) (Addy Osmani, 2026-11-09), "November" below. It predates the 5.6 models, so read its Opus and Sonnet rows as a family pick.

| Task | Anthropic's starting model and effort | Source |
| --- | --- | --- |
| Classification, routing, tagging, high-volume extraction | Haiku 5.5 at its default | November |
| Subagents that search files, read logs or summarize | Haiku or Sonnet at the model's default | November |
| Fast back-and-forth where you read every reply | Opus 5.6 or Sonnet 5.6 at low | Blog |
| Well-scoped coding, data analysis, agentic tool use | Sonnet 5.6 at medium, then high and xhigh before max | Docs |
| Common features and bug fixes | Opus 5.6 at medium | Blog |
| Large-scale refactoring, complex systems engineering, multihour coding agents, computer use and vision | Opus 5.6 at medium | Docs |
| Open problems with a score to beat | Opus 5.6 | Blog |
| Architecture planning, major refactors and migrations | Fable 5.2 at medium, then high | November, superseded for refactors by the docs |
| Agent sessions that run for hours, multistep deep research | Fable 5.2 | Docs |
| Managing a large team of agents, or days of unattended work | Fable 5.2 | Blog |
| Not sure yet | Opus 5.6 at medium | Docs |

The docs move from Opus 5.6 to Fable 5.2 when "your evals at `xhigh` or `max` effort still fall short on demanding reasoning or long-horizon agentic work".

Other points the skill relies on:

- Try effort before changing models. Past high, one more level can cost as much as a bigger model, so test the next model up at a lower effort.
- Fix order when a model falls short: self-verification, then one effort level, then the next model at lower effort.
- Keep small models on work where a mistake is cheap to spot. Keep code edits and judgment calls on the main model.
- From [Spending your effort](https://claude.dev/blog/spending-your-effort/) (Thariq Shihipar, 2026-09-25): effort mainly changes how much verification and edge-case testing the model does. It cuts missed-case failures and does not fix a wrong approach.
- From [Claude model and effort level in Claude Code](https://claude.com/blog/claude-model-and-effort-level-in-claude-code) (Lydia Hallie, 2026-07-07): smaller models do better with specific, step-by-step instructions. If the model tried and failed with the right context, use a larger model. If it did not try hard enough, raise effort.
- From the [Claude Code subagent docs](https://code.claude.com/docs/en/sub-agents): the Agent tool takes a `model` alias (`sonnet`, `opus`, `haiku`, `fable`) and an `effort` level per call. A subagent on a different model from the session does not get the session's effort. An alias of the session's own family runs the session's version.
- From the [model configuration docs](https://code.claude.com/docs/en/model-config): on the Anthropic API `opus` is Opus 5.6, `sonnet` is Sonnet 5.6, `haiku` is Haiku 5.5 and `fable` is Fable 5.2. The 5.6 models need Claude Code 2.1.354 or later. Organization restrictions and fast mode can give an earlier version.
- From [Optimizing for cost and intelligence](https://platform.claude.com/docs/en/about-claude/models/optimizing-for-cost-and-intelligence): a lead that hands work to cheaper models came out ahead only for work larger than one context window and for routine work with a long cost tail. For one chain of dependent steps, the lead's model alone at lower effort did better.

## Where the two sources disagree

- **Fable.** Artificial Analysis puts every Fable 5.2 setting behind an Opus 5.6 setting on score, cost and time. Anthropic still picks Fable for leading other agents, days of unattended work and multistep deep research. The skill follows Anthropic for those, because index tasks average minutes and cannot test them. It also gives Fable architecture and other judgment, for the reasons under "Stored knowledge". Opus gets the rest. Major refactors and migrations start at xhigh by the skill owner's choice, where Anthropic starts Opus at medium.
- **Sonnet above medium.** Anthropic raises Sonnet to high and xhigh. Artificial Analysis has Opus medium ahead of both on score and time, so the skill moves to Opus instead.
- **Opus at low.** Artificial Analysis scores it level with medium for 11% less cost. The effort guide says "Start with `medium`, the default" and to use low "where quality holds". The blog suggests low for fast back-and-forth, "since you're doing the checking", which does not describe a delegate. The skill starts Opus at medium.
- **Haiku for subagents.** Anthropic lists Haiku at its default, medium, for search and summaries. Artificial Analysis has Sonnet low at twice the score in half the time for 20% more cost, so the skill keeps Haiku for short lookups at low.

The skill follows Artificial Analysis for effort, as its owner asked, and Anthropic for which model suits a task except where noted above.

The [cost guide](https://platform.claude.com/docs/en/about-claude/models/optimizing-for-cost-and-intelligence) measures agentic work directly but has no 5.6 figures yet. If delegated results disagree with the table, trust the results and tell the user.

## Refresh steps

1. Download the [leaderboard](https://artificialanalysis.ai/leaderboards/models) and parse the JSON embedded in the page. For every Claude row, read `intelligenceIndex`, `intelligenceIndexCostPerTask` and `intelligenceIndexTimePerTask` (seconds), and `omniscience-accuracy` and `omniscience-non-hallucination` under `scores`. Both are fractions, and the hallucination rate in "Stored knowledge" is 1 minus `omniscience-non-hallucination`. The rendered table shows cost only at max effort, so a page summary misses the rest.
2. Check the index version. When it changed, replace every row, including models that did not change.
3. Recompute the frontiers as described above.
4. Re-read the plan article for changes to the Fable share, and Anthropic's guidance for changed picks.
5. Check which versions the aliases mean in the [model configuration docs](https://code.claude.com/docs/en/model-config).
6. Update the picks, the version note and the date in `SKILL.md`, and this file.
