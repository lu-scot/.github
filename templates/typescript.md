## TypeScript

- No `any` without an inline `// reason: ...` comment explaining why a narrower type is impossible.
- No `// @ts-ignore` or `// @ts-nocheck` in new code. Fix the type.
- Prefer `unknown` to `any` when the input shape is genuinely unknown.
