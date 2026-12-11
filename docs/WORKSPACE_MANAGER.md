# Personal Engineering Workspace Manager

The manager is a small Bash CLI for registering and operating local Git repositories from Termux, Linux, macOS (Bash), or Windows through Git Bash. It uses Git directly and does not replace GitHub.

## Install / update

From a clone of this repository:

    git pull --ff-only
    bash scripts/workspace.sh help

No package installation is required beyond Bash and Git.

## First-time setup

Register this repository:

    bash scripts/workspace.sh register open-cli-termux "$HOME/OPEN_CLI-TERMUX"

Register another project:

    bash scripts/workspace.sh register bcs-intelligence "$HOME/BCS-Exam-Intelligence"

List registered projects:

    bash scripts/workspace.sh list

The registry is stored in `$XDG_CONFIG_HOME/open-cli/projects.tsv`, or `$HOME/.config/open-cli/projects.tsv` when XDG_CONFIG_HOME is unset. It contains local project names and paths only. It does not contain credentials. The directory and registry are restricted to the current user where the platform supports Unix permissions.

## Commands

| Command | Behavior |
|---|---|
| `register [name] [path]` | Add or replace a project registry entry; defaults to current directory and its basename |
| `list` | Show registered projects |
| `status [project]` | Show branch, working-tree state, origin and latest commit |
| `sync [project]` | Require a clean tree and upstream; fetch, fast-forward pull, then normal push |
| `backup [project]` | Run the existing `scripts/backup.sh` or PowerShell backup script |
| `doctor [project]` | Check Git/SSH, origin, upstream, working tree and SSH-agent socket visibility |
| `release VERSION` | From the current repository, create and push an annotated `vVERSION` tag |

Omitting the project name for status, sync, backup or doctor applies the command to all registered projects.

## Safe operating rules

- Commit or stash work before sync. Sync refuses dirty working trees.
- Sync requires an upstream branch and never force-pushes.
- A fast-forward-only pull stops on divergence; resolve it manually and inspect the history.
- Backup delegates to the repository's own backup script. That script requires a clean tree and creates/verifies a Git bundle before pushing branches and tags.
- Git bundles contain committed Git history and refs, not uncommitted/untracked files, ignored files, external databases or Git LFS objects.
- Release requires a clean tree, a valid SemVer version and a tag that does not already exist. It creates an annotated tag and pushes only that tag. If the push fails, the local tag remains; inspect it before retrying.
- Never store private keys, tokens, passwords or passphrases in the registry or repository.

## Examples

    bash scripts/workspace.sh status
    bash scripts/workspace.sh doctor open-cli-termux
    bash scripts/workspace.sh sync open-cli-termux
    bash scripts/workspace.sh backup open-cli-termux
    bash scripts/workspace.sh release 1.0.0

## Tests

Run:

    bash -n scripts/workspace.sh tests/test_workspace.sh
    bash tests/test_workspace.sh

The smoke test creates a disposable local Git repository and temporary registry. It does not contact GitHub or modify real project repositories.
