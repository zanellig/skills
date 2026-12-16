# Audit it yourself

The steps for a single auditor: an auditor whose brief led here, or the orchestrator when no auditor could start. Apply the trace rule from SKILL.md step 3 to every claim you check.

## Fetch

Download into a new, empty `mktemp -d` directory and keep it the only thing you write there. Fetch the pinned files directly, with a download that runs nothing: some package managers' download commands run the package's build code. Check the file against the pin's checksum, or confirm the checked-out commit is the pinned one.

Never run, import, build or `source` anything you fetched, and never run an interpreter from inside the directory. Delete the directory at the end, also when the review fails.

## Read

Cover every item; mark each one "read", "absent" or "not checked":

- **Runs at install or first launch:** install scripts, build hooks, installer script steps, extension activation events, MCP server start command.
- **Touches:** filesystem reads and writes outside its own directory, environment variables and credentials it reads, network destinations, spawned processes, obfuscated or minified code that hides the above, and the permissions or tool grants it requests.
  - **Credential scope:** where credentials and session tokens are loaded, and every host they can reach: cookie domain and secure flags, shared HTTP clients, redirect and form targets, temp files.
- **Dependencies:** new or unpinned transitive installs, git or URL dependencies, and packages whose install runs code (SKILL.md step 4).

## Provenance

Check maintainer or publisher changes, download count, and whether the published artifact matches its source repo at the tagged commit (diff the published files against the repo at that commit). A mismatch, a missing repo or a fresh maintainer change is evidence against.

## Report

Report each finding with file:line, and list every Read item marked "not checked".
