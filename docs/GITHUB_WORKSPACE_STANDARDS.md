# GitHub Workspace Standards

## Repository naming
Use lowercase kebab-case for new repositories: product-purpose or domain-purpose, for example termux-dev-workspace or bcs-question-bank. Avoid version numbers in repository names; use Git tags and releases for versions. Preserve existing names until project ownership, remote dependencies, and migration impact are verified.

## Repository lifecycle
Classify each project as one of:
- active: maintained and receiving changes
- experimental: prototype or exploration; no stability promise
- archived: read-only and no longer maintained

Do not archive, delete, or change visibility solely to make the profile look tidy. Confirm ownership, data retention, downstream clones, and legal constraints first.

## Required project files
Every maintained code repository should have:
- README.md: purpose, status, supported platforms, setup, usage, tests, and limitations
- .gitignore: generated files, local settings, secrets, and build outputs
- CONTRIBUTING.md: branch, commit, review, and test process
- SECURITY.md: private vulnerability reporting and secret handling
- CHANGELOG.md: user-visible changes
- LICENSE: only after the owner confirms the intended rights and scope

For data repositories, document provenance, schema, update method, attribution, and the separate rights status of third-party data. A code license must not be represented as licensing third-party data.

## Git history and versioning
- Keep main releasable; use short-lived feature/fix/docs branches.
- Use focused commits and meaningful messages.
- Use Semantic Versioning only when a stable interface exists.
- Publish immutable tags such as v1.2.3; never move a published tag.
- Do not force-push shared branches or rewrite history for cosmetic cleanup.

## Security baseline
- Enable account 2FA or passkeys.
- Review SSH keys, OAuth authorizations, and active sessions periodically.
- Use separate SSH keys per device where practical.
- Use least-privilege credentials; rotate exposed tokens immediately.
- Enable secret scanning and push protection where available.
- Protect the default branch and require CI checks when the project maturity warrants it.

## Backup baseline
Maintain at least one verified local Git bundle outside the repository and one remote copy. Git bundles do not include untracked/ignored files, external data, or Git LFS objects. Test restoration into a separate directory.
