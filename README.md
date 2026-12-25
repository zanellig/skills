# Agent Skills

A small collection of reusable agent skills.

## Quickstart

Install all skills:

```sh
bunx skills add zanellig/skills
```

Install selected skills:

```sh
bunx skills add zanellig/skills --skill bump --skill commit
```

Install from a local checkout:

```sh
bunx skills add ~/projects/skills --skill bump --skill commit --full-depth
```

## Explicit-only skills

A skill that should never fire on its own — one that spends usage, writes to version control, or schedules recurring work — has to say so twice, because each harness reads its own key:

```yaml
# SKILL.md frontmatter — Claude Code
disable-model-invocation: true
```

```yaml
# agents/openai.yaml — Codex
policy:
  allow_implicit_invocation: false
```

Either one alone leaves the skill self-selectable in the other harness. Both keep it out of the model-visible catalog while `/skill-name` and `$skill-name` still work.

To check what Codex actually sees, without spending a request:

```sh
codex debug prompt-input | grep -A200 skills_instructions
```

## Reference

See [skills/README.md](./skills/README.md) for the full list, generated from each skill's frontmatter:

```sh
bun scripts/gen-reference.mjs
```

The same command updates generated skill-reference sections in existing category and subcategory `README.md` files. It preserves content outside the generated markers and does not create new category READMEs.

Run this once after cloning to activate the pre-commit hook through the package's `prepare` script:

```sh
bun install
```

The hook regenerates and stages the reference on every commit. A generator failure aborts the commit. No additional dependencies are needed.

CI runs `bun scripts/gen-reference.mjs --check` and fails if the committed reference is stale, so this stays a backstop rather than the thing you rely on.

## License

Skills written here are MIT, © Gonzalo Zanelli. Each ships its own `LICENSE`, because `bunx skills add` copies only the skill directory, and declares it in `license:` frontmatter. [modernize](./skills/productivity/modernize/LICENSE) and [babysit-pr](./skills/productivity/babysit-pr/LICENSE) keep their upstream MIT license (Theo Browne). [grilling](./skills/productivity/grilling/LICENSE), [codebase-design](./skills/engineering/codebase-design/LICENSE), [domain-modeling](./skills/engineering/domain-modeling/LICENSE), [research](./skills/engineering/research/LICENSE), [diagnosing-bugs](./skills/engineering/diagnosing-bugs/LICENSE), [to-spec](./skills/engineering/to-spec/LICENSE) and [implement-spec](./skills/engineering/implement-spec/LICENSE) are from `mattpocock/skills` and keep their upstream MIT license (Matt Pocock). [stop-slop](./skills/misc/stop-slop/LICENSE) keeps its upstream MIT license (Hardik Pandya). [unslop](./skills/misc/unslop/SKILL.md) is from poteto's pstack and keeps its upstream terms. [no-comments](./skills/engineering/no-comments/LICENSE) adapts pstack's `no-comments` skill and `comment-sicko` agent and keeps their MIT license (Lauren Tan). [loop](./skills/productivity/loop/SKILL.md) is Anthropic's Claude Code skill and is not covered by this repo's license.
