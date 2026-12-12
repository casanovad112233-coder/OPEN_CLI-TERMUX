# Open CLI — Termux Workspace

A reproducible development workspace for Android Termux, with Git/GitHub tooling, SSH authentication, Python/Node.js runtimes, and project automation.

No API credentials, private keys, or model weights are bundled. AI provider adapters use credentials supplied at runtime by the user.

## Supported environment
- Android with Termux (aarch64 tested by maintainer)
- Bash and Git
- Python 3.11+ for the AI assistant (standard library only)
- Optional: OpenSSH, Node.js/npm, GitHub CLI

Other Linux environments may work but are not yet claimed as tested.

## Layout
- .github/workflows: CI checks
- agents: agent configuration and notes
- config: non-secret configuration templates
- docs: operational documentation
- opencli: AI assistant core and provider adapters
- scripts: diagnostics and backup scripts
- workspace: workspace-specific content

## Quick start
    git clone git@github.com:casanovad112233-coder/OPEN_CLI-TERMUX.git
    cd OPEN_CLI-TERMUX
    bash -n scripts/*.sh
    bash scripts/doctor.sh

The diagnostic script reports whether expected tools are installed. SSH fingerprint output requires a public key to exist.

## Personal Engineering Workspace Manager

Manage multiple local Git repositories from one CLI:

    bash scripts/workspace.sh register open-cli-termux "$HOME/OPEN_CLI-TERMUX"
    bash scripts/workspace.sh list
    bash scripts/workspace.sh status
    bash scripts/workspace.sh doctor
    bash scripts/workspace.sh sync open-cli-termux
    bash scripts/workspace.sh backup open-cli-termux

The manager keeps a local project registry outside Git, refuses unsafe syncs, never force-pushes, and delegates backups to each project's existing backup script. See [docs/WORKSPACE_MANAGER.md](docs/WORKSPACE_MANAGER.md).

## Hybrid AI assistant — Phase 1

Python 3.11+ is required. Initialize a private configuration file and inspect provider readiness:

    python -m opencli init
    python -m opencli status

Start a conversation with an explicitly selected provider:

    python -m opencli chat --provider local
    python -m opencli chat --provider openai
    python -m opencli chat --provider gemini

See [docs/AI_CHATBOT.md](docs/AI_CHATBOT.md) for model configuration, API credentials, privacy, and execution-policy boundaries. Provider selection is explicit; the application never silently sends local prompts to a paid cloud provider. Phase 1 classifies proposed actions but does not execute AI-generated commands.

## Safe backup
After committing changes, run:
- Termux/Linux: bash scripts/backup.sh
- Windows PowerShell: ./scripts/backup.ps1

Both scripts create and verify a local Git bundle, then push branches and tags to origin without force-pushing. See docs/BACKUP.md. Bundles contain repository history and must be stored privately.

## Security
Never commit passwords, API keys, tokens, private keys, or credential exports. Keep secrets outside the repository. See SECURITY.md.

## Development
See CONTRIBUTING.md for branch, commit, test, and review conventions. Release notes are in CHANGELOG.md.

## License
No license is declared yet. Until the owner intentionally selects and adds one, do not assume permission to reuse or redistribute this repository's contents.
