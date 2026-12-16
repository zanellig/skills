# Audit it yourself

The steps for a single auditor: an auditor whose brief led here, or the orchestrator when no auditor could start. Apply the trace rule from SKILL.md step 3 to every claim you check.

## Fetch

Download into a new, empty temporary directory and keep it the only thing you write there. Fetch the pinned files directly, with a download that runs nothing: some package managers' download commands run the package's build code. Check the file against the pin's checksum, or confirm the checked-out commit is the pinned one.

Never run, import, build or `source` anything you fetched, and never run an interpreter from inside the directory. Delete the directory at the end, also when the review fails.

## Read

Find out what installing and running the artifact does to the user's machine and accounts. You are done when everything that runs at install or first launch has been read, or listed as not checked. Follow every credential and session token it loads to each host it can reach. SKILL.md step 4 covers dependencies whose install runs code.

## Provenance

Check maintainer or publisher changes, download count, and whether the published artifact matches its source repo at the tagged commit (diff the published files against the repo at that commit). A mismatch, a missing repo or a fresh maintainer change is evidence against.

## Report

Report each finding with file:line, and list what you did not check.
