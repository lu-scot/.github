## Repowise

- Apply only with an indexed checkout and Repowise on PATH.
- Before a commit, run Repowise's `get_change_risk` on the change. Read the files and tests it names and check each finding in the code before fixing it. When the Repowise MCP tools are not available or the index is behind `HEAD`, say so and continue with `git grep` and the tests.
- When the owner authorizes the merge of a pull request that adds or changes tests, regenerate the coverage before merging, from the repository root with the pull request's branch checked out, and check that the import prints `Ingested coverage for`. If a test fails, do not merge: report the test and the error to the owner.
