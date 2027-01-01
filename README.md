# Shared agent instructions

`AGENTS.md` is the common policy. Technology modules come from tracked Cargo manifests, TypeScript configs, npm dependencies, iOS source paths and Android manifests or sources. A repository with no recognized stack gets only the common policy. Operational modules such as releases are explicit choices in the consumer's `.agent-rules.json` under `modules`.

## Enroll a project

For UI projects, use [Lu’s Design](https://github.com/lu-scot/lus-design) and [register the app’s required CI check](https://github.com/lu-scot/lus-design/blob/main/INTEGRATION.md#register-an-app). Running `sync.py` generates agent instructions only. It does not register the app in Lu’s Design.

Clone this repository alongside the project. From the project root, stage any new manifests first. Use Python 3 and Git.

```sh
python3 ../.github/sync.py .
```

Exit 1 with a diff means review is needed. After approving the exact changes, run

```sh
python3 ../.github/sync.py . --write
mkdir -p .github/workflows
cp -n ../.github/templates/sync-agents.yml .github/workflows/
```

Review and commit AGENTS.md, .agent-rules.json and the workflow. For an existing unmanaged file, review its contents and move local instructions below the generated block during manual enrollment. Do not discard existing instructions.

## Updates

The consumer checks main on push, each day at 05:37 UTC and on manual dispatch. The read-only job executes the public generator from lu-scot/.github main. It prints a proposed diff in the consumer's own logs. No consumer content is sent back to this repository. No automatic commits or PRs.

Pull the latest rules and rerun the review and write commands locally. Keep local rules after the end marker. A digest mismatch blocks replacement. Compare the edits with the last approved block before restoring that block or proposing a shared change. The version increases once per generated change. Unknown technologies require a new detector and approved module.

Run `python3 -m unittest` from the rules repository before publishing changes.
