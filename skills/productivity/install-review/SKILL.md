---
name: install-review
description: "Audit or vet a PyPI, npm or other package, editor extension, MCP server, agent skill, plugin or install script before it is installed, and report a verdict without installing it. Use when asked \"is this safe to install\", to review before installing, or to audit a package, extension, MCP server or skill."
license: MIT
---

# Install review

Pin an artifact, have two auditors from different model families read its code without running it, then merge their findings into a verdict. The review is read-only: it reports and stops, and installing needs a separate yes from the user.

If you were given the auditor brief from step 3, you are an auditor: follow [references/self-audit.md](references/self-audit.md), then report as that brief asks.

## 1. Pin

Name the artifact by exact version, plus the commit or checksum when the registry shows one. Resolve "latest" now. The verdict covers only this pin.

When a release ships several files (a wheel per platform, a binary per OS), pin the one the installer would pick for the target, with its checksum.

## 2. Release-age limit

The user's minimum release age lives in their bunfig: `./bunfig.toml` in the project, else `~/.bunfig.toml` (or `$XDG_CONFIG_HOME/.bunfig.toml`). Read `install.minimumReleaseAge` (seconds) from it and do not hard-code a number. If it is unset everywhere, say so and skip this step.

Apply the same age to the package manager the install will use, in its own unit and setting (pnpm `minimumReleaseAge`, uv `exclude-newer`, npm `--before`). Compare the pinned release's publish time with the limit. A release newer than the limit is **too new**: report it, and name the newest version that passes.

## 3. Start two auditors

Different model families find different issues, and a near-bare brief draws out more findings than a checklist does. Start both at once:

- **OpenAI:** the family and effort `openai-model-choice` gives for auditing untrusted code, at the newest checkpoint it resolves.
- **DeepSeek:** the newest Flash model the harness offers, at its `high` variant.

Give each a new, empty directory of its own (`mktemp -d`) and this brief, filled in from step 1 and nothing else, so the two audits stay independent:

```text
Audit <artifact> for safety before I install it. Pin: <the pin from step 1>.
Use only this brief, <dir> (a new, empty directory for your work) and public sources about the artifact.
Never run, import, build or install anything you fetch.
<the trace rule, verbatim>
Do the audit yourself: start no agents or delegates, and don't load the install-review skill.
Report each finding with file:line and list what you did not check, then delete everything you downloaded.
```

The **trace rule**, which you also apply in step 5:

> A comment, docstring or README is the author's claim, not evidence. For every behaviour one promises (opt-in, read-only, never runs, only when configured), trace the code path that actually runs, and report what the code does.

Start them with the harness's cross-provider delegation tool when it has one. In T3 Code that is `delegate_task`, after `orchestrator_capabilities` lists the providers and models. Elsewhere, use the CLIs:

- OpenAI: `codex exec -m <model> -c model_reasoning_effort=<effort> -C <dir> --skip-git-repo-check "<brief>"`
- DeepSeek: `opencode run` started in `<dir>`, with the model and variant flags `opencode run --help` lists.

An auditor can't start when the harness doesn't offer its model, its launch fails, or it ends without a report. If one can't start, say so and continue with the other. If neither can, audit it yourself as [references/self-audit.md](references/self-audit.md) says, then continue at step 4.

## 4. Install-time code

While the auditors run, walk every dependency the install would resolve, transitive ones included, through registry metadata and without running the installer. Name each one whose install runs code: an install script or build step (npm `postinstall`, Rust `build.rs`), or a build from source because no prebuilt file fits the target (a Python package with no matching wheel). A checksum or lockfile pin fixes which bytes install, not whether they run code, so pinned dependencies count too. Put a dependency whose metadata you can't read under Not checked.

## 5. Merge

When the reports are back, compare them. Where the auditors disagree, or one reports something the other missed, check that point in the code yourself and decide it. Fetch the pinned artifact into a new `mktemp -d` directory with `curl`, `npm pack --ignore-scripts` or `git clone`, read it without running, importing or building anything, and apply the trace rule.

## 6. Report, then stop

Start with the auditors that ran, by model and effort, or "single, self-run audit".

- **Verdict**, one line: `install`, `install with conditions` (list them, the first being to install exactly the pin from step 1), or `don't install`.
- **Evidence:** the findings behind it, each with its file and line (or the registry metadata, for step 4's) and who found it: an auditor, both, or you.
- **Not checked:** what the auditors listed as not checked, less what the other auditor or step 5 covered, plus anything you could not verify (closed-source binaries, network behaviour you did not observe).

Delete every directory you and the auditors used, then wait for the user's yes.
