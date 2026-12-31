## Releases

- Build every artifact from the same commit, with one MAJOR.MINOR.PATCH version and one v<version> tag. Never reuse older binaries. Let the workflow create the tag with the draft. Do not edit versions or push tags manually.
- Advance `MINOR` for a shipped pull request labeled `enhancement`, otherwise `PATCH`. Dependency-only and Markdown-only changes do not trigger a release. Change `MAJOR` only by explicit human decision.
- Use **New** and **Fixed** in draft notes, omitting empty sections. Use the shipped PRs as hints.
- Write each item for someone who has never seen the code. Name what they see and where, and say what changed when the sentence makes no sense without it. Open the code to confirm what the feature shows. Use plain sentences, with no PR numbers or internal details. Describe each fix as the problem the user had. Group related changes and omit invisible work.
- Before writing an item, check how the previous release behaved, not whether today's code existed there. A feature the user sees moved, restyled or rewritten goes under `New` and says how it worked before ("More actions now opens a small menu above its button instead of a panel from the bottom"). A bug introduced and fixed between the two tags is not a fix.
- Before reporting the draft ready, reread the notes one item at a time. Rewrite any item that needs the pull request to make sense, and remove any `New` item the previous release already did the same way.
- Leave every release as a draft. Only the owner publishes it.
