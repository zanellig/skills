## Writing skills

Each skill installs **standalone**: a user may add one skill alone, beside skills from other authors, on any machine. This repo is a set of separate skills, not a framework or plugin whose parts rely on each other. A skill works from its own folder, and the model reaches it through its description.

These rules cover skills written here. A vendored skill keeps its upstream text, and an edit you make to one follows these rules.

When you write or edit a skill:

- **Skills may work together, never depend on each other.** A skill may mention another or hand work to it, as long as every step still works when that skill is missing. For a new skill, prefer leaving others out: state what the step needs ("choose a model for this task"), and the harness's list of installed skills lets the model reach a matching one through its own trigger.
- **Keep the author's setup out:** personal names, paths, config files, installed tools, machine, and instructions the author gave for their own workflow. When a step depends on a user setting, have the skill look for it and carry on without it.
- **Stay agnostic** to platform, language, package manager and model checkpoint, unless one of them is the skill's subject. A skill runs wherever its harness runs: Linux, macOS, Windows, Android under Termux. Say what a step needs ("make a temporary directory", "run this every hour"); the model knows each platform's and tool's commands or looks them up.
- **Point at the goal; script what must be exact.** For work that rests on the model's judgement, state the goal and what done looks like, and let the model choose the method. Write steps where the result must be deterministic. A playbook is fine when observed behaviour shows the task needs one. Add any other instruction only to correct an observed behaviour, or because the user asked for it, and word it for every model, not only the one that failed.
- **Harness specifics are fine.** A skill may name a harness's tools, such as T3 Code's `delegate_task`, since it needs them to act.

Check before you finish: someone who installed only this skill, on any platform and with none of the author's config, can run every step.

## Codex Code review settings

Review trigger: Smart detect (account setting for @zanellig).
