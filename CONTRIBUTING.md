# Contributing

## Before changing files
1. Read the README and relevant documentation.
2. Keep changes focused and preserve existing behavior.
3. Never add credentials, private keys, tokens, device identifiers, or private backup archives.
4. Avoid generated output and dependency folders unless required.

## Branches and commits
- Use descriptive branches: feat/..., fix/..., docs/..., chore/...
- Prefer Conventional Commit prefixes: feat, fix, docs, test, chore, security.
- Do not rewrite shared history or force-push to the default branch.
- Keep commits reviewable and explain operationally significant changes.

## Validation
Run:
    bash -n scripts/*.sh
    git diff --check

For backup-script changes, test in a disposable Git repository with a disposable remote. Never test restore behavior against the only copy of important data.

## Pull requests
Include what changed and why, relevant context, commands/tests and results, platform compatibility impact, and security or migration considerations. Do not claim a platform is tested unless it was actually tested.
