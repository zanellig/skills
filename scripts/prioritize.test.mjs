import { expect, test } from "bun:test";
import { mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";

const SKILL = join(import.meta.dir, "../skills/productivity/prioritize/SKILL.md");

// Runs the skill's own command. The stub answers with GitHub's response shape and applies the command's --jq to it.
test("counts each open PR's unresolved review threads", () => {
  const command = [...readFileSync(SKILL, "utf8").matchAll(/```sh\r?\n([\s\S]*?)```/g)]
    .map(([, block]) => block)
    .find((block) => block.includes("gh api graphql"));
  const pr = (number, ...resolved) => ({ number, reviewThreads: { nodes: resolved.map((isResolved) => ({ isResolved })) } });
  const response = { data: { repository: { pullRequests: { nodes: [pr(7, true, false, false), pr(8, true), pr(9)] } } } };
  const dir = mkdtempSync(join(tmpdir(), "prioritize-"));
  try {
    writeFileSync(join(dir, "response.json"), JSON.stringify(response));
    const stub = `gh() { while [ "$1" != --jq ]; do shift; done; jq -c "$2" response.json; }`;
    const { stdout } = Bun.spawnSync(["bash", "-c", `${stub}\n${command}`], { cwd: dir });
    const counts = stdout.toString().split("\n").filter(Boolean).map((line) => JSON.parse(line));
    expect(counts).toEqual([{ number: 7, unresolved: 2 }, { number: 8, unresolved: 0 }, { number: 9, unresolved: 0 }]);
  } finally {
    rmSync(dir, { recursive: true, force: true });
  }
});
