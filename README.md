# OPEN_CLI-TERMUX

Termux-based project scaffold for running and managing command-line AI tools on Android.

## Current state

- Termux base tooling and GitHub SSH access were verified on the maintainer's device.
- Gemini CLI was installed; provider authentication status is not yet confirmed.
- Codex CLI compatibility remains unresolved.
- A local passphrase-encrypted API-key vault is under review on the `security/advanced-age-vault` branch.
- A unified multi-agent orchestrator is **not implemented**.
- End-to-end vault encryption/decryption and Android device tests are still required.

## Repository contents

- `scripts/doctor.sh` — basic Termux tool presence and SSH fingerprint check.
- `scripts/vault-init.py` — initialize the local encrypted vault.
- `scripts/vault-run.py` — run a command with allowlisted vault credentials.
- `docs/SECURITY-VAULT.md` — vault design, limitations and recovery notes.
- `tests/test_vault.py` — unit tests for validation and filesystem safety.

## Local vault

See [Vault security and usage](docs/SECURITY-VAULT.md).

API keys, passphrases, private keys, plaintext vaults and decrypted backups must never be committed. The encrypted vault is stored outside this repository.

## Tests

Run from the repository root:

```sh
python -m compileall -q scripts tests
python -m unittest discover -s tests -v
```

These unit tests do not replace end-to-end encryption/decryption tests on the target Termux device.
