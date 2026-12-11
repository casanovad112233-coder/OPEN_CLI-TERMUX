# Security Policy

## Reporting
Do not publish exploitable vulnerabilities, credentials, private keys, or sensitive personal data in public issues. Use GitHub private vulnerability reporting if enabled; otherwise contact the owner privately through a verified channel.

Include affected path, impact, reproduction steps, and mitigation. Redact secrets and personal data.

## Credential handling
- Never commit secrets or private SSH keys.
- Protect private keys with restrictive permissions and a passphrase where practical.
- Use separate, revocable credentials for automation.
- Prefer least-privilege and short-lived credentials.
- If a secret is exposed, revoke/rotate it immediately. Removing it from the latest commit does not remove it from history.
- Treat Git bundles and backup archives as sensitive.

This policy does not certify third-party tools, Termux, Android, Windows, or GitHub.
