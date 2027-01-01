---
name: ship-slice
description: Implement a vertical slice, complete Codex review rounds, and merge the PR.
argument-hint: "<slice issue or handoff path> [passes] [--no-merge]"
disable-model-invocation: true
license: MIT
---

# Ship slice

Requires authenticated `gh` access and the Codex GitHub app installed.

## Process

1. **Load the work.** Read the handoff first if supplied, then the slice issue and parent spec/PRD. Establish acceptance criteria before coding. The second argument sets the review pass count, default 3. `--no-merge` stops at the merge gate; see [no-merge mode](#no-merge-mode). Read the repo's recorded review trigger; use a repo override or an account setting matching `gh api user -q .login`. For a missing, unscoped, or different-account setting, follow [review-trigger setup](references/workflow-details.md#review-trigger-setup).

2. **Implement and open the PR.** Before the first edit, write a design note: _Home_ (the module that owns the change), _Reuse_ (existing code you build on, or what you searched for), _Interface_ (what callers must now learn) and _Debt_ (red flags, meaning design problems such as duplicated knowledge or pass-through layers, already in the code you touch). When the slice would copy or extend a red flag, stop and ask as in [stopping early](#stopping-early), offering the refactor as a prefactor PR ahead of the slice. Implement to acceptance criteria. Every behavior change gets a test. Run the project's tests/checks, review the diff for red flags (with the `design-review` skill when it is installed), fix what they find, format, and commit by scope with conventional-commit messages, including any review-setting update. Push the implementation before opening the PR. Every push uses an explicit remote and branch, such as `git push origin <branch>`; verify `git ls-remote origin refs/heads/<branch>` equals `git rev-parse HEAD`. Title the PR `Slice <id>: <summary>`; reference the parent spec, name the issues it closes with closing keywords, and include the design note. Use "Codex" without an `@` in the body. Note `git diff --shortstat origin/<base>...HEAD` when the PR opens. Apply the activation rules below when creating the PR or making an authorized draft-to-ready transition. For an existing PR, resume its latest round for the remote head; if pending, choose a `SINCE` preceding that activity and wait.

3. **Complete review rounds.** Activate and wait according to the tables below. Triage each finding before changing code:

   - **Code-evident**: the cited lines are wrong with no runtime assumption. Confirm by reading them, then fix.
   - **Behavior-dependent**: the claim rests on runtime, data shape, config, environment, concurrency, or external services. Reproduce it first with a test, script, or command that goes red on the claim; it is confirmed once red, and the reproduction becomes its regression test. For several such findings, follow [delegated validation](references/workflow-details.md#delegated-validation).

   A claim that holds only "probably" or "usually" is behavior-dependent. Grade each confirmed finding yourself, whatever severity the bot gave it:

   - **Blocker**: the intended case is wrong.
   - **Should**: a real bug callers will hit within the acceptance criteria.
   - **Nit**: everything else. Another code path, a rare case, or a small cost is a nit.

   A design red flag the slice introduces is a should. One the slice only touches is debt: record its refactor proposal in the follow-up issue.

   Fix blockers and shoulds with the smallest change; prefer a fix that deletes or narrows code over a new guard, cache, helper, or option. Decline nits in their threads and collect them for the follow-up issue below: unneeded tests, guards for edge cases that do not matter, extra integration or compatibility, small performance costs. Add or update tests for observable behavior changes or meaningful regression risks.

   Answer every finding in its own thread with the fix commit and change, or the substantive reason for no code change. For behavior-dependent findings, name the reproduction or what failed to reproduce; the thread already anchors the cited lines. Use [thread operations](references/workflow-details.md#thread-operations) to reply and resolve bot-opened threads. Hand human-opened threads to the user as in [stopping early](#stopping-early). Keep replies plain; the bot reads them only when @-mentioned, and a mention starts an in-thread task that spends Codex usage. Escalate with `@codex` only when a later round repeats a declined finding.

   Commit fixes, then compare `git diff --shortstat origin/<base>...HEAD` with its size when the PR opened. If review grew the diff, cut before pushing. Push fixes using the push checks in step 2, then continue until Codex reports a clean round or the pass count is spent. After the last pass's fixes, obtain a review of the resulting head using the same activation rules. This final review consumes no pass and its findings do not block merge. Validate its findings as above; collect validated, relevant ones and the declined nits in one follow-up issue with links to their threads, then reply with the issue link and resolve those threads. The user can continue with `/ship-slice #<issue> <passes>`.

4. **Verify and merge.** Require green CI, the current head reviewed under the response criteria below, all review threads resolved, and a branch that is neither behind nor conflicting. Route any CI fixes through step 3, since a new head needs review. Check with `gh pr checks <n>`, the thread query in [thread operations](references/workflow-details.md#thread-operations), and `gh pr view <n> --json mergeStateStatus`. On `BEHIND` or `DIRTY`, rebase onto the fetched base, rerun checks, and push with `--force-with-lease=<branch>:<previous head>`; the new head goes through step 3. When GraphQL is used up, read through REST as in [GitHub rate limits](references/workflow-details.md#github-rate-limits). Merge with `gh pr merge <n> --merge --delete-branch --match-head-commit <sha>`, passing the head the review covered so GitHub refuses the merge if the PR moved since; use `--squash` if the repo prefers it.

5. **Close the work.** Check issue states after merge. Summarize delivery and its location on each issue, linking any follow-up issue. Close those still open, including umbrella and duplicate issues; comment on those GitHub already closed. Report the PR, the merge commit, findings fixed and declined, and the diff size at PR open and at merge.

## No-merge mode

With `--no-merge`, run steps 1–4 and stop at the merge gate. Never merge, enable auto-merge, or push to the base branch. As soon as the PR exists or is resumed, and again before each push, turn off auto-merge if it is on (`gh pr merge <n> --disable-auto`) and report that you did. At the gate, report one verdict:

- **Ready**: step 4's gate passes. Print the merge command step 4 would run, pinned to the reviewed head.
- **Waiting for approval**: only a required human approval remains.
- **Blocked**: what fails the gate, what you tried, and what is needed.

Skip step 5; the closing keywords close the issues when the user merges.

## Stopping early

A question in a plain message reads as a finished run. When you stop before the gate (a human-opened thread, a notice, a gate you cannot pass), ask with the harness's question tool, `AskUserQuestion` in Claude Code or `request_user_input` in Codex: the PR link, the blocker, and the options with your recommendation first. Without a question tool or an answer, leave the PR open and start the final message with the question.

## Review activation

Use one normal activation per round. A recovery request after a timeout can overlap a slow review; use the commit requirement below so its late reaction cannot cover a newer head. Duplicate requests spend usage limits. Immediately before the activating event, capture `SINCE=$(date -u +%Y-%m-%dT%H:%M:%SZ)`; keep it for every wait rerun in that round.

| Event | Activation |
| --- | --- |
| New PR opened for review | Creation activates round 1. |
| Draft PR | The authorized ready transition activates round 1. |
| Fix push under On every push or Smart detect | The push activates the round. Wait before considering a request. |
| Fix push under On PR open | Post the pinned request below after pushing. |
| All findings declined, with no fix commit to push | Post one pinned request containing the justifications. |
| Smart detect skipped a push, or a task summary arrived instead of a review | Post one pinned request. |
| Response names a stale commit | Re-request pinned to the current head. The intended round never happened. |

A pinned request uses a fresh `SINCE` and the verified remote head:

```bash
gh pr comment <n> --body "@codex review the latest fixes on commit <sha>: <fixes or substantive reasons for no code change>."
```

For declined findings, include the justification in an On PR open request; under On every push or Smart detect, keep it in the plain thread reply unless the all-declined row applies. Re-review a SHA with a completed, identifiable review only with a new substantive justification for a finding requiring no code change.

## Review response

Use `REQUIRE_COMMIT=0` for a new PR with one activation. On a resumed PR, use `REQUIRE_COMMIT=1` unless its history proves every earlier activation finished before the current one began. After any timeout or stale response, keep `REQUIRE_COMMIT=1` for the rest of the PR, including CI-fix waits. In this mode, reactions alone provide no head coverage; require a response or review summary naming the reviewed commit, or leave the PR open and hand off for commit verification.

Wait on `REQUIRE_COMMIT="$REQUIRE_COMMIT" scripts/wait-for-codex.sh <n> "$SINCE"` as one blocking wait: it polls GitHub itself and prints only when it exits, so its exit is the next thing you act on. In Claude Code, run it with `run_in_background`. In Codex, run it from one `exec` cell as in [blocking wait in Codex](references/workflow-details.md#blocking-wait-in-codex). Use its printed review, findings, comment ids, and reviewed commits.

| Exit | Action |
| --- | --- |
| 0: response | Confirm head coverage below, then address findings or accept a clean round. |
| 1: timeout | Enable the commit requirement before any retry or push. On PR open: activate the next round with a pinned request. On every push: rerun once, then hand off. Smart detect push round: request a pinned review; the automatic review may still be running. A timeout provides no clean-review evidence. |
| 2: pending | The review summary shows the head running, or a fresh 👀 remains. Rerun once, then handle a second exit 2 as exit 1. Use the same bound for directly observed 👀; its age does not prove an activation ended. |
| 3: unreadable repo/PR | Repair `gh` authentication or arguments, then rerun. |
| 4: notice | Report usage-limit or missing-environment notices, keep the PR open, and hand off until the cause clears. For a task summary, use the task-summary activation instead. |

Head coverage requires the waiter to list the current SHA among the reviewed commits, report the review summary's clean completion of it, or report a clean 👍 with `REQUIRE_COMMIT=0` for the head pushed or requested at `SINCE`. A 👍 names no commit; the waiter handles its attribution. A stale response enables the commit requirement before the stale-commit activation. Push a new head only after the current wait returns a response covering that head or a notice; a timeout does not resolve an activation.

Only a genuine response covering the intended head completes a pass; notices and tasks consume none. A clean round is Codex's `Didn't find any major issues` comment naming that SHA, the waiter's clean review summary for that SHA, or its clean 👍 with `REQUIRE_COMMIT=0`, regardless of fixes or declined findings. On a PR without a review summary, a later clean round may add no fresh 👍, since GitHub retains one reaction per user and type; use the timeout rules when that happens.

Before changing a Codex behavior claim, consult the documented sources in [references/README.md](references/README.md).
