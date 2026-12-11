# Release and Versioning Policy

## When to version
Use Semantic Versioning (MAJOR.MINOR.PATCH) only after a project has a stable, documented interface:
- MAJOR: incompatible changes
- MINOR: backward-compatible functionality
- PATCH: backward-compatible fixes

For prototypes and datasets without a stable interface, use dated milestones or clearly named prereleases instead of implying stability.

## Release checklist
1. Confirm the default branch is clean and CI passes.
2. Update CHANGELOG.md.
3. Verify README setup and compatibility statements.
4. Review dependencies, licensing, provenance, and secret exposure.
5. Create an annotated, immutable Git tag (for example v1.2.3).
6. Publish release notes with known limitations and upgrade notes.
7. Verify the tag and release point to the intended commit.

Never force-update or reuse a published version tag.
