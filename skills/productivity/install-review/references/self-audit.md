# Audit it yourself

The steps for a single auditor: an auditor whose brief led here, or the orchestrator when no auditor could start. Apply the trace rule from SKILL.md step 3 to every claim you check.

## Fetch

Download into a new, empty `mktemp -d` directory and keep it the only thing you write there. Use the fetch-only form of the tool:

- Registry package: the pinned file itself, with `curl -o` from its registry URL or `npm pack <name>@<version> --ignore-scripts`, then check its checksum. Fetch it directly, since an installer's download command can run the package's build code (`pip download` does, for a source distribution).
- Git source (skills, MCP servers, PKGBUILD, install scripts): `git clone --depth 1 --branch <tag> <url>`, or with no tag `git init`, then `git fetch --depth 1 <url> <commit>` and `git checkout FETCH_HEAD`; confirm `git rev-parse HEAD` is the pinned commit
- Extension: download the `.vsix` and unzip it
- Shell installer: `curl -o` the script, then read it

Never run, import, build or `source` anything you fetched, and never run an interpreter from inside the directory. Delete the directory at the end, also when the review fails.

## Read

Cover every item; mark each one "read", "absent" or "not checked":

- **Runs at install or first launch:** lifecycle scripts (`preinstall`, `postinstall`, `prepare`), `setup.py`, build hooks, PKGBUILD, shell installer steps, extension activation events, MCP server start command.
- **Touches:** filesystem reads and writes outside its own directory, environment variables and credentials it reads, network destinations, spawned processes, obfuscated or minified code that hides the above, and the permissions or tool grants it requests.
  - **Credential scope:** where credentials and session tokens are loaded, and every host they can reach: cookie domain and secure flags, shared HTTP clients, redirect and form targets, temp files.
- **Dependencies:** new or unpinned transitive installs, git or URL dependencies, and packages whose install runs code (SKILL.md step 4).

## Provenance

Check maintainer or publisher changes, download count, and whether the published artifact matches its source repo at the tagged commit (diff the packed tarball against the clone). A mismatch, a missing repo or a fresh maintainer change is evidence against.

## Report

Report each finding with file:line, and list every Read item marked "not checked".
