---
name: implement-spec
description: "Implement the result of /to-spec and /to-tickets in code."
disable-model-invocation: true
license: MIT
---

You have been provided a spec. This spec should have tickets associated with it, describing how to implement the spec.

The issue tracker should have been provided to you. If not, tell the user to run `/setup-matt-pocock-skills`.

The goal is the entire spec implemented on a single **integration branch**, with every ticket resolved the way the issue tracker closes work.

The tickets are not a list of steps. They are a **task graph** with blocking relationships between them. This means there is always a **frontier** of tickets which are ready to be grabbed.

You are the **lead**. Implementers working at the same time cannot see each other's code, so each one would write its own copy of any helper or module they both need. You prevent that: you decide where each ticket's code lives before anyone starts, you run tickets at the same time only when they live in different modules, and you merge nothing that breaks the repo's structure.

Start every subagent with a fresh context window.

Communication to and from subagents should be sparse. Communicate primarily through **context pointers**: to the spec, tickets, research notes, and previous commits. Don't duplicate information already available via pointers.

**Implementer subagents** should be run in the background where possible for maximum concurrency.

## Steps

1. Read the spec and tickets to understand the task graph.

2. **Place every ticket.** Write a **placement table**: one row per ticket with its **home** (the module that owns the knowledge it changes, from the repo's code map when it has one) and the interfaces it adds or changes. When two tickets need the same new interface, helper or module, add a prefactor ticket that creates it and blocks both. Done when every ticket has a home and no two rows add the same thing. Read the repo's `AGENTS.md` for its structure checks: when it has no duplicate-code check, set **one at a time**, and run the frontier one ticket at a time throughout.

3. (optional) Use an **exploration subagent** to conduct any exploration required by the tickets - relevant codebase files or external documentation. Ensure the exploration subagent can save files - it should save its markdown notes in a directory outside the repo, accessible by all future subagents. This lets **implementer subagents** focus on implementation rather than exploration.

4. Create the integration branch. If the issue tracker closes work through PRs, or the user asks for one, open a draft PR after the first merge in step 6 (a branch with no commits ahead of main can't open one), marked as closing the spec and tickets. Put the placement table in its body.

5. Use a fresh **implementer subagent** for each ticket, each in its own worktree on its own branch, with a pointer to its placement row. Each implementer subagent:
   - confirms its worktree is based on the integration branch before starting, and resets onto it if not, or merges it in when the branch already holds work;
   - builds the ticket test-first: a failing test for each behaviour, then the code that passes it;
   - keeps its code in the home its row names, and stops to report back when the ticket needs a home or interface the row lacks;
   - merges the integration branch tip into its own branch before reporting done, and reports a design note: _Home_ (the module that owns the change), _Reuse_ (existing code it built on, or what it searched for), _Interface_ (what callers must now learn) and _Debt_ (design problems already in the code it touched)

6. Once an **implementer subagent** completes, hand its branch and design note to a **merger subagent**. The merger runs the repo's structure checks, then a **design review** of the branch against the integration tip, and merges only when both pass. The design review uses the `design-review` skill when it is installed. Otherwise it checks every claim in the design note against the diff and looks for code outside its home, a second copy of something the repo already has, and interfaces wider than their callers need. A problem the branch adds or extends goes back to a fresh implementer for that ticket, with the finding as its brief; the ticket stays off the integration branch until it passes. A design problem that was already on the integration tip does not block the merge: give it to the user as a refactor proposal.

   When an implementer stops instead, correct its placement row as in step 2, or ask the user when the spec does not settle it. Keep the ticket's branch, and work out the **frontier** again from the updated dependencies: the ticket may now have to wait for another one. Tickets that do not depend on it keep going.

7. After every merge or correction, kick off **implementer subagents** for every **frontier** ticket that is not running. Start a ticket alongside the running ones only when its home differs from every running ticket's home; a ticket that shares a home waits for that ticket's merge, so it starts from the merged code.

8. Once all tickets are complete, run the same design review on the whole integration branch against its base, with every ticket's design note, then call the Skill tool with `code-review` on it. Fix all issues raised by both reviews, except older design problems, in a single fresh **implementer subagent**.

9. If a draft PR exists, mark it ready for review. Otherwise, resolve each ticket the way the issue tracker closes work, and report the integration branch.

10. Clean up all **implementer subagent** worktrees.
