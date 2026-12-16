---
name: openai-model-choice
description: Choose an OpenAI model family, its newest available checkpoint, and reasoning effort for a ChatGPT subscription. Use before setting a model or effort for a Codex delegate or subagent, pinning a model in Codex config or an agent file, or answering which OpenAI model to use.
license: MIT
---

# OpenAI model choice

Choose a model and reasoning effort for a delegate, a subagent or a configuration file. Decide whether to delegate separately. Honor any model or effort the user names.

## Choose a starting point

For everyday engineering on ChatGPT Plus, start with Astra at `medium`. The included message estimates for Astra and Sol overlap substantially. On the measured checkpoints, Astra at `medium` matched Sol at `max` on the Intelligence Index in about a fifth of the time. A general benchmark cannot predict the outcome or quota cost of a particular coding task.

| Work | Family | Effort |
| --- | --- | --- |
| Repeated tagging, routing or simple extraction | Luna | `low` |
| Finding files, searching logs or summarizing supplied material | Terra | `low` |
| A scoped fix with a regression test or computer use with a clear outcome | Terra | `high` |
| A quick first pass when someone is waiting | Astra | `low` |
| Everyday engineering, open-ended writing or planning | Astra | `medium` |
| Debugging across services, reviewing architecture or testing edge cases | Astra | `high` |
| Auditing untrusted code for safety before it is installed | Sol | `high` |
| A difficult decision with conflicting evidence or a deliverable with exacting requirements | Astra | `xhigh` |

Use Sol at `medium` for everyday work when Astra is unavailable or when comparable runs show Sol meets the quality bar with less included usage or delay. On other plans, check the plan's own limits before applying the Plus tradeoff.

## Account for included usage

Use the plan's included usage estimates for a first comparison. For repeated work, prefer observed allowance spent per satisfactory result on similar inputs, including retries. Compare the same speed and account for concurrent work. If usage cannot be attributed to a run, leave the difference unknown.

API prices and purchased credit rates apply to separately billed work. Never convert either into a share of the subscription or apply an announced usage increase as a discount to benchmark costs. Keep the default speed unless the user requests another.

## Resolve the checkpoint

1. Run `codex debug models` in the target environment. Read `models[].slug` and `supported_reasoning_levels`. Check the executing runner's model list when available. If the CLI catalog is unavailable, use the runner's list.
2. Pick the newest checkpoint in the chosen family that the runner accepts. Compare version components numerically, treating an omitted minor version as zero. Use the exact catalog ID. If neither source confirms a usable ID, say what you could verify.
3. Set the ID and effort together. If the suggested effort is unavailable, choose a supported one that fits the task. Report an unsupported explicit user choice before substituting.

## When a pick falls short

First supply missing inputs, requirements and a way to check the result. If a scoped task turns out to require broader judgment, use the corresponding Astra row. For harder reasoning on the same task, raise effort one step at a time through `xhigh`.

Reserve `max` and `ultra` for explicit requests. Treat `persistent` as a separate option for sustained autonomous work across several stages when the runner supports it. Do not select it just because it appears last in the catalog.

## Check the evidence

Read [the evidence and refresh steps](references/evidence.md) before quoting numbers, comparing plans or updating the picks. Match the plan, checkpoint and effort to the claim. When a checkpoint changes, flag stale comparisons and use the family picks provisionally until matching measurements are available.
