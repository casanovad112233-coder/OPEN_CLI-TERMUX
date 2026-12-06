# Local API-key vault

## Scope and threat model

This is a local encrypted-file convenience vault for Termux. It is not a hardware-backed keystore and cannot protect secrets from a rooted/compromised device, malicious software running as the same Android app UID, screen/keyboard capture, or a malicious command launched through the runner.

The vault encrypts an allowlisted JSON payload with the upstream `age` CLI using a passphrase. The passphrase is entered at the terminal; API keys are entered with hidden input. Neither is accepted as a command-line argument.

## Install and initialize

```sh
pkg update
pkg install age
cd ~/OPEN_CLI-TERMUX
python scripts/vault-init.py --help
python scripts/vault-init.py
```

The default encrypted file is stored outside Git at `~/.local/share/open-cli-termux/vault.age`. Its parent directory must be private (mode 0700); the vault file is mode 0600. Existing vaults are never overwritten.

For a custom `OPEN_CLI_VAULT` path, its parent directory must already exist, must not contain symlink path components, must have private permissions (0700 or stricter), and the vault must remain outside the Git working tree.

## Run a command

```sh
python scripts/vault-run.py --help
python scripts/vault-run.py gemini --version
```

The runner decrypts in memory, validates the JSON schema and duplicate keys, checks file type, owner and permissions, then replaces itself with the requested command. It passes only a small allowlist of runtime environment variables plus the three vault keys; arbitrary inherited environment variables are not forwarded. Some tools may require additional environment settings; add any future exception only after security review.

## Security limitations

- The Python process cannot guarantee zeroization of immutable strings/bytes from memory.
- The child process necessarily receives the selected API keys in its environment. Child processes may inherit them.
- A process running under the same Android/Termux UID may have visibility depending on OS/device configuration.
- The passphrase cannot be recovered. Keep it separately from the encrypted backup.
- Back up only the encrypted file to an offline location you control. Never put the passphrase or decrypted content in Git, cloud sync, shell history, screenshots or chat.
- Provider spending limits, key revocation and rotation remain provider-console responsibilities.
- This tool does not create, rotate, revoke or validate provider credentials.

## Recovery and rotation

1. Verify the current vault can be unlocked before making changes.
2. Create a replacement key in the provider's official console.
3. Preserve a protected backup of the encrypted vault.
4. Move the old vault aside; initialization intentionally refuses overwrite.
5. Initialize the replacement vault and verify with a harmless CLI command without printing credentials.
6. Revoke the old key at the provider.
7. Replace the encrypted backup and securely dispose of obsolete copies.

## Verification boundary

The repository can run automated unit tests and syntax checks. A full end-to-end encryption/decryption test, terminal prompt test, file permission test and recovery test must still be performed on the target Termux device before production use.
