---
name: claude-model-choice
description: Which Claude model and effort level to give a task, picked from the Artificial Analysis cost frontier for a Claude subscription. Use before setting a model or effort on a subagent, delegate or workflow agent, when pinning `model:` or `effort:` in a skill or agent file, or when the user asks which Claude model to use.
license: MIT
---

# Claude model choice

Pick the model and effort for work you hand to another Claude: a subagent, a delegate, a workflow agent, or a `model:` / `effort:` pin in a skill or agent file. This reference covers which model to use once you delegate. Whether to delegate is a separate decision, and a model or effort the user names always wins.

## The budget

The work runs on a Claude subscription (Max or Ultra), so the budget is the weekly allowance. Nothing is billed per token until it runs out.

- Fable can spend at most half of the weekly allowance and draws it down faster than the other models. Past that half, Fable bills at API rates as usage credits.
- Whatever Fable leaves, at least half, can only go to Opus, Sonnet and Haiku. When you lead on Fable, a subagent on one of those spends allowance you cannot use yourself.
- On Max, a five-hour window also caps bursts on every model. Parallel subagents reach it first.
- Anthropic publishes no per-model draw rate. Use the Cost column below as the relative draw.

Fable is the scarce half. Keep it for the lead and for delegated work that needs it, and put the rest on Opus, Sonnet and Haiku.

## Model size

A larger model stores more patterns from training: domain knowledge, failure modes, idioms, styles. Effort buys more reasoning over that store, not a bigger store. The Intelligence Index scores tasks with known answers, so it understates the gap on open-ended work.

Judgment depends most on that breadth, so give it to Fable. Fable recalls as many facts at `low` as Opus does at `max`. When it does not know, it also states a wrong answer more often than Opus, so have it check the facts it relies on.

Grilling a plan, free-hand or unscoped work, and creative work depend on breadth too. Give them Opus at `medium` or above, or Fable when the work justifies spending the Fable half. When a larger model at lower effort and a smaller one at higher effort score about the same, take the larger model. Keep Haiku and Sonnet for work where the brief carries the knowledge: a specific, step-by-step brief and a way to check the result.

## Picks

The Haiku, Sonnet and Opus rows sit on the Artificial Analysis cost frontier: no setting of any Claude model scores higher for less. Index is the Intelligence Index score, Cost is dollars per index task at API prices, and Minutes is time per index task. Read Cost and Minutes as ratios between rows.

| Work | `model` | `effort` | Index | Cost | Minutes |
| --- | --- | --- | --- | --- | --- |
| Find files, run a command and report | `haiku` | `low` | 17 | \$0.18 | 2.9 |
| Search code, read logs or docs, then summarize, classify or extract | `sonnet` | `low` | 46 | \$0.56 | 2.7 |
| Scoped code against a clear spec, or a repeated agent task | `sonnet` | `medium` | 49 | \$0.74 | 3.4 |
| Everyday engineering, debugging, review, computer use, or scoped code that `sonnet` at `medium` gets wrong | `opus` | `medium` | 59 | \$1.62 | 4.6 |
| The same, where edge cases or verification decide the result | `opus` | `high` | 61 | \$2.20 | 5.7 |
| A major refactor or migration, or the work above after `high` falls short | `opus` | `xhigh` | 62 | \$3.48 | 8.8 |
| Judgment the brief cannot settle: architecture, weighing a design, a second opinion. Leading a large team of agents, days of unattended work, multistep deep research | `fable` | `medium` | 54 | \$4.61 | 8.6 |
| The same, after `medium` falls short | `fable` | `high` | 58 | \$11.00 | 18.7 |

The Fable rows go against the index, where both lose to `opus` at `medium` on score, cost and time. The index does not test what they are for: its tasks have known answers and average minutes, while judgment has no answer key and Anthropic picks Fable for runs that last hours or days.

Pass both `model` and `effort` on the call. A subagent on a different model from yours ignores the session's effort and runs at that model's default.

The table assumes that `opus` and `sonnet` mean version 5.6, which needs Claude Code 2.1.354 or later. A subagent of your own family runs your version, so from an Opus 5.5 session `opus` is Opus 5.5 and these rows do not describe it.

## Settings that lose

- `haiku` at `medium` or above. `sonnet` at `low` scores 46 against 34 for Haiku's best, in about half the time of `haiku` at `medium` (22, \$0.46, 5.1 minutes) for 20% more cost. From `high` up, Haiku also costs more than `sonnet` at `low`.
- `opus` at `low` (59, \$1.44, 4.2 minutes). Anthropic starts Opus at `medium`, and suggests `low` for a chat where you read every reply. A delegate has no such reader, and `low` saves only 11% of the cost.
- `sonnet` at `high` (54, \$1.42, 5.9 minutes). `opus` at `medium` scores five points more in less time for 14% more cost. `sonnet` at `xhigh` or `max` loses to an Opus setting on all three.
- `fable` at `low`, `xhigh` or `max`. An Opus setting scores at least as high for less cost and less time. `fable` at `max` (62, \$32.63, 51.3 minutes) costs about nine times `opus` at `xhigh` for the same score.
- `opus` at `max` (65, \$11.56, 26.1 minutes) has the top score, three points over `xhigh` for about three times the cost and time. Use it when `xhigh` fell short or the user asks for it.

## When a pick falls short

Work through Anthropic's order, one step at a time:

1. Give the agent a way to check its own work: a test, a build, a script.
2. Raise effort to the next row for that model. Effort buys verification and edge cases.
3. Move up a model and start it at a lower effort. A wrong approach or weak judgment needs the bigger model, and more effort will not supply it. From Opus, that is `fable` at `medium`.

## Briefing

Give Haiku short work where a wrong answer is cheap to spot. Its price is five times higher on prompts over 100,000 tokens, so a long agent loop erases its advantage. Send code edits to Sonnet or above. The lead makes the final call: delegate judgment for an opinion to weigh, never for the decision.

## Outside this table

Application code that calls the Claude API is billed per token, so the allowance reasoning above does not apply to it. Follow the application's own requirements there.

## Freshness

The numbers are from Artificial Analysis Intelligence Index v5.1, read on 2026-12-22. Scores from other index versions are not comparable with them. The full table, the frontier working, the sources and the refresh steps are in [references/evidence.md](references/evidence.md). Read it when a model here is no longer the newest of its family, when your session offers a model missing from the table, or before quoting a number to the user. When the table is stale, tell the user.
