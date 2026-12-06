# OPEN_CLI-TERMUX — Local API Secret Vault

## Design

- Uses the upstream `age` encryption tool with passphrase-based encryption.
- Stores the encrypted vault outside the repository at:
  `~/.local/share/open-cli-termux/vault.age`
- The vault contains only an allowlist of provider environment variables:
  `OPENAI_API_KEY`, `GEMINI_API_KEY`, and `ANTHROPIC_API_KEY`.
- `vault-init.py` collects keys with hidden terminal input and pipes JSON directly to age. It does not intentionally create a plaintext secrets file.
- `vault-run.py` decrypts to process memory, validates the JSON and variable names, then replaces itself with the requested command. It does not write decrypted data to a file.

## Install and initialize (Termux)

```bash
pkg update
pkg install age
cd ~/OPEN_CLI-TERMUX
python scripts/vault-init.py
```

The age passphrase prompt is handled by age. Use a unique, long passphrase and store recovery information offline. Losing the passphrase means the encrypted vault cannot be recovered.

## Run a provider CLI

Examples (only after the relevant CLI is installed and authenticated/configured for API-key use):

```bash
python scripts/vault-run.py codex --version
python scripts/vault-run.py gemini --version
```

To launch any other command with the same allowlisted provider variables, place the command and arguments after `vault-run.py`.

## Controls and limitations

- The vault directory is created with mode `0700`; the vault file is set to `0600`.
- The runner refuses symlink vault paths and vault files with group/other permission bits.
- The runner accepts only the three named provider variables; it rejects other JSON keys.
- The decrypted values exist in process memory and in the child process environment while that command runs. Processes running as the same Android/Termux app UID may have additional visibility depending on OS configuration. This is not protection against a compromised or rooted device, malware running with the same UID, screen capture, keyboard compromise, or a malicious child process.
- Environment variables can be inherited by child processes. Run only trusted commands through the wrapper.
- Do not put API keys in shell commands, shell history, source files, screenshots, chat messages, or Git.
- Do not sync the plaintext vault or its passphrase to cloud storage. Back up only the encrypted vault to an offline location you control, and keep the passphrase separately.
- This is a local encrypted-file vault, not a hardware-backed keystore, enterprise secrets manager, or automatic key-rotation service.
- Provider-side usage limits, spending caps and key revocation must be configured in each provider console. Rotation is manual unless a provider offers a suitable management API.

## Recovery and rotation

1. Before changing credentials, confirm the vault can be unlocked and a test command can run.
2. Create a replacement provider key in that provider's official console.
3. Re-run vault initialization only after moving the current encrypted vault to a protected backup path; the initializer deliberately refuses to overwrite an existing vault.
4. Verify the replacement key using the provider CLI without printing it.
5. Revoke the old provider key in the provider console.
6. Update the encrypted backup and securely remove obsolete local encrypted copies when no longer needed.

## Verification

After installation, verify:

```bash
age --version
python scripts/vault-init.py --help
python scripts/vault-run.py --help
```

The help commands do not unlock or expose the vault. Full encryption/decryption testing must be performed on the target Termux device.
