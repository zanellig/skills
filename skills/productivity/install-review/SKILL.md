---
name: install-review
description: "Audit or vet a PyPI, npm or other package, editor extension, MCP server, agent skill, plugin or install script before it is installed, and report a verdict without installing it. Use when asked \"is this safe to install\", to review before installing, or to audit a package, extension, MCP server or skill."
license: MIT
---

# Install review

Pin an artifact, have two auditors from different model families read its code without running it, then merge their findings into a verdict. The review is read-only: it reports and stops, and installing needs a separate yes from the user.

If you were given the auditor brief from step 3, you are an auditor: follow only [Audit it yourself](#audit-it-yourself), then report as that brief asks.

## 1. Pin

Name the artifact by exact version, plus the commit or checksum when the registry shows one. Resolve "latest" now. The verdict covers only this pin.

For Python, pin the file pip would install: in `https://pypi.org/pypi/<name>/<version>/json`, the `urls` entry that is the `bdist_wheel` whose tags fit the target, else the `sdist`, with its `digests.sha256`.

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
<the trace rule below, verbatim>
Do the audit yourself: start no agents or delegates, and don't load the install-review skill.
Report each finding with file:line, then delete everything you downloaded.
```

Start them with the harness's cross-provider delegation tool when it has one. In T3 Code that is `delegate_task`, after `orchestrator_capabilities` lists the providers and models. Elsewhere, use the CLIs:

- OpenAI: `codex exec -m <model> -c model_reasoning_effort=<effort> -C <dir> --skip-git-repo-check "<brief>"`
- DeepSeek: `opencode run` started in `<dir>`, with the model and variant flags `opencode run --help` lists.

An auditor can't start when the harness doesn't offer its model, its launch fails, or it ends without a report. If one can't start, say so and continue with the other. If neither can, follow [Audit it yourself](#audit-it-yourself) and continue at step 4.

## 4. Python install conditions

For a Python artifact, settle these while the auditors run:

- Install the pinned file by path with its hash pinned: `./<file> --hash=sha256:<digest>` in a requirements file, plus a pinned, hashed line for every dependency, since `--require-hashes` refuses any requirement without one; then `pip install --require-hashes -r requirements.txt`.
- Name every package that builds from source. Walk the dependencies that would be installed through each package's JSON (`info.requires_dist`, at the version pip would pick), without running pip, and check each one's `urls` as in step 1. A package without a wheel that fits, an sdist pin included, builds from source at install, so its build code runs; a hashed line does not stop that. A missing `requires_dist` means unknown, not none: list that package's dependencies as not checked.

## 5. Merge

When the reports are back, compare them. Where the auditors disagree, or one reports something the other missed, check that point in the code yourself: fetch as in [Fetch](#fetch), apply the [trace rule](#trace-rule), and decide it. Then mark each item under [Read](#read) from the reports and your checks: "read", "absent" or "not checked".

## 6. Report, then stop

Start with the auditors that ran, by model and effort, or "single, self-run audit".

- **Verdict**, one line: `install`, `install with conditions` (list them, with step 4's for Python), or `don't install`.
- **Evidence:** the findings behind it, each with a file and line and who found it: an auditor, both, or you in step 5.
- **Not checked:** every Read item marked "not checked", plus anything you could not verify (closed-source binaries, network behaviour you did not observe).

Delete every directory you and the auditors used, then wait for the user's yes.

## Audit it yourself

The auditor's steps, for you when neither auditor starts and for an auditor whose brief led here. Step 5 uses Fetch and the trace rule too.

### Trace rule

A comment, docstring or README is the author's claim, not evidence. For every behaviour one promises (opt-in, read-only, never runs, only when configured), trace the code path that actually runs, and report what the code does.

### Fetch

Download into a new, empty `mktemp -d` directory and keep it the only thing you write there. Use the fetch-only form of the tool:

- npm: `npm pack <name>@<version> --ignore-scripts`
- Python: `curl -o` the pinned file's `url` and check its `digests.sha256`. pip prepares an sdist's metadata, which runs its build code; a wheel is a zip you can unzip safely.
- Git source (skills, MCP servers, PKGBUILD, install scripts): `git clone --depth 1 --branch <tag> <url>`, or with no tag `git init`, then `git fetch --depth 1 <url> <commit>` and `git checkout FETCH_HEAD`; confirm `git rev-parse HEAD` is the pinned commit
- Extension: download the `.vsix` and unzip it
- Shell installer: `curl -o` the script, then read it

Never run, import, build or `source` anything you fetched, and never run an interpreter from inside the directory. Delete the directory at the end, also when the review fails.

### Read

Cover every item; mark each one "read", "absent" or "not checked":

- **Runs at install or first launch:** lifecycle scripts (`preinstall`, `postinstall`, `prepare`), `setup.py`, build hooks, PKGBUILD, shell installer steps, extension activation events, MCP server start command.
- **Touches:** filesystem reads and writes outside its own directory, environment variables and credentials it reads, network destinations, spawned processes, obfuscated or minified code that hides the above, and the permissions or tool grants it requests.
  - **Credential scope:** where credentials and session tokens are loaded, and every host they can reach: cookie domain and secure flags, shared HTTP clients, redirect and form targets, temp files.
- **Dependencies:** new or unpinned transitive installs, git or URL dependencies, and packages that build from source (step 4).

### Provenance

Check maintainer or publisher changes, download count, and whether the published artifact matches its source repo at the tagged commit (diff the packed tarball against the clone). A mismatch, a missing repo or a fresh maintainer change is evidence against.
