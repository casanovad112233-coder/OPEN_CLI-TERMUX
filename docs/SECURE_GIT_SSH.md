# Secure Git and SSH Setup

This guide is intentionally non-destructive. Inspect existing keys first; do not replace a working Termux key merely to standardize its filename.

## 1. Inspect current configuration

Run on each device:

    git config --show-origin --get-regexp '^(user\.|core\.sshCommand|credential\.)' || true
    ssh -V
    ssh-add -l
    ssh -T git@github.com

A successful GitHub SSH test normally reports that authentication succeeded and that GitHub does not provide shell access. Do not paste private-key contents, tokens, or credential files into chat or issues.

## 2. Inspect key files

Termux/Linux:

    ls -la ~/.ssh
    ssh-keygen -lf ~/.ssh/id_ed25519.pub

Windows PowerShell:

    Get-ChildItem "$HOME\.ssh"
    ssh-keygen -lf "$HOME\.ssh\id_ed25519.pub"

If the expected public-key file does not exist, inspect the directory before generating a new key. Never overwrite an existing private key.

## 3. Generate a device-specific key only if needed

Termux/Linux example:

    install -d -m 700 ~/.ssh
    ssh-keygen -t ed25519 -a 64 -C "github-termux-device" -f ~/.ssh/id_ed25519_github_termux

Windows PowerShell example:

    New-Item -ItemType Directory -Force "$HOME\.ssh" | Out-Null
    ssh-keygen -t ed25519 -a 64 -C "github-windows-device" -f "$HOME\.ssh\id_ed25519_github_windows"

Use a strong passphrase. Add only the corresponding .pub file to GitHub. Never upload or share the private-key file.

## 4. Configure GitHub SSH host

Create or carefully edit ~/.ssh/config. Preserve existing entries and use the exact identity file you selected:

    Host github.com
      HostName github.com
      User git
      IdentityFile ~/.ssh/id_ed25519_github_termux
      IdentitiesOnly yes

For Windows, use the Windows key path in the IdentityFile line. Do not add a second conflicting Host github.com block; merge the IdentityFile setting into the existing block.

## 5. Verify remote transport

    git remote -v
    ssh -T git@github.com
    git ls-remote origin

Prefer git@github.com:owner/repository.git for SSH remotes after SSH authentication is verified. Do not change remotes on repositories with uncommitted work.

## 6. Account-level controls

In GitHub Settings:
- Enable two-factor authentication or a passkey.
- Review SSH and GPG keys; remove only keys you positively identify as unused or compromised.
- Review authorized OAuth applications and GitHub Apps.
- Review active sessions and revoke unknown sessions.
- Enable secret scanning and push protection where available.

These account-level controls cannot be configured from this repository. Confirm each setting in GitHub before considering the account secured.
