# Evidence for OpenAI model choice

Checked on 2026-12-12. The plan estimates describe included usage. The benchmark measures quality and time. Neither source reports the percentage of Plus consumed by a specific effort level.

## Included usage on Plus

[Codex pricing](https://learn.chatgpt.com/docs/pricing) estimates local messages per five-hour window. These ranges are estimates, and weekly limits may also apply. Pro currently has no five-hour limit.

| Checkpoint | Estimated local messages on Plus |
| --- | --- |
| GPT-6.3 Astra | 18–150 |
| GPT-6.2 Astra | 6–50 |
| GPT-6.2 Sol | 17–180 |
| GPT-6.1 Terra | 35–285 |
| GPT-6 Luna | 350–3,000 |

[OpenAI announced](https://openai.com/index/introducing-gpt-6-3-astra/) three times the included usage for GPT-6.3 Astra compared with GPT-6.2 Astra on Plus, Pro and Business. The Plus ranges already reflect the increase. Their overlap with Sol leaves the relative consumption of a particular task unresolved. Context, caching, reasoning, tool calls and cloud execution can all affect consumption.

The same pricing page lists identical Standard rates for both Astra checkpoints in purchased credits per million tokens (200 input, 10 cached input, 1,000 output). Sol 6.2 costs a quarter as many credits at each rate. Those rates cannot explain the change in included usage. Fast currently draws twice the included usage of Standard on Plus for both GPT-6.3 Astra and GPT-6.2 Sol.

## Quality and time

The linked Artificial Analysis pages report Intelligence Index v5.0.2 scores and minutes per index task. Each cell gives **score / minutes**. A dash means the source did not report a time or the setting was absent. Times reflect API measurements across a mix of tasks. The score includes coding alongside other domains and does not measure success in a particular repository.

| Checkpoint | low | medium | high | xhigh | max | persistent |
| --- | --- | --- | --- | --- | --- | --- |
| [GPT-6.3 Astra](https://artificialanalysis.ai/models/gpt-6-3-astra) | 43 / 0.9 | 57 / 2.2 | 61 / 4.0 | 62 / 5.5 | 64 / 11.7 | 63 / — |
| [GPT-6.2 Sol](https://artificialanalysis.ai/models/gpt-6-2-sol) | 41 / 1.8 | 52 / 4.1 | 55 / 6.3 | 56 / 7.4 | 57 / 12.4 | — |
| [GPT-6.1 Terra](https://artificialanalysis.ai/models/gpt-6-1-terra) | 29 / 1.3 | 38 / 3.1 | 43 / 4.6 | 45 / 7.1 | 51 / 16.3 | — |
| [GPT-6 Luna](https://artificialanalysis.ai/models/gpt-6-luna) | 10 / 0.5 | 18 / 2.5 | 21 / 4.1 | 23 / 5.2 | 28 / 8.5 | — |

Among timed settings, keep a row on the time frontier if no faster setting scores at least as high. In increasing time order, that leaves Luna low, then Astra low, medium, high, xhigh and max. Terra and Luna remain useful for volume given their wider message budgets. A subscription cost frontier would require comparable usage measurements by effort.

[OpenAI's model guide](https://learn.chatgpt.com/docs/models) suggests Sol for everyday work and Astra for demanding tasks. The Plus recommendation gives more weight to the measured time advantage and the updated included usage ranges. OpenAI describes Persistent as a mode for autonomous multi-stage work. There is no comparable Ultra row in these tables.

## Task measurements

A benchmark on 2026-12-15 ran 25 audits of one PyPI package, one run per configuration, and scored each against six known issues. A Sol-family model at `high`, given a bare prompt, found 4 of the 6 with no errors, the best result, and sets the audit row. A single package and single runs make this provisional: repeat the comparison when a Sol or Astra checkpoint changes.

## Refresh steps

1. Check the target catalog and runner for exact model IDs and supported efforts. Keep earlier checkpoints only when needed to interpret a change.
2. Check the plan, window, speed and local or cloud scope on the pricing page. Verify any usage announcement against its named baseline. Record separately billed rates only when they help explain a distinction.
3. Read each linked family page for scores and times under the same index version. Recompute the time frontier, excluding missing times. Keep unknown values explicit.
4. Compare representative tasks at the same speed and quality threshold when usage records are available. Include retries and record uncertainty from shared windows. Update the date, index version, tables and affected picks together.
