"""Phase 1 execution policy: classify proposed actions; do not execute them."""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Decision:
    allowed: bool
    requires_approval: bool
    reason: str


DENIED = {"rm", "sudo", "su", "dd", "mkfs", "shutdown", "reboot", "poweroff", "chown", "chmod", "mount", "umount", "kill", "pkill"}
READ_ONLY_GIT = {"status", "log", "diff", "show", "branch"}
APPROVAL_GIT = {"add", "commit", "fetch", "pull", "push", "tag", "switch", "restore"}
SENSITIVE = (".ssh", ".env", "credentials", "secrets", ".gnupg", "id_rsa", "id_ed25519")


def classify_action(argv: list[str]) -> Decision:
    if not argv or any(not isinstance(x, str) or not x or "\\x00" in x for x in argv):
        return Decision(False, False, "Empty or invalid command.")
    command = argv[0].rsplit("/", 1)[-1]
    if command in DENIED:
        return Decision(False, False, f"Command '{command}' is blocked by policy.")
    lowered = [x.lower() for x in argv]
    if any(any(secret in token for secret in SENSITIVE) for token in lowered):
        return Decision(False, False, "Sensitive credential paths are blocked from AI-directed access.")
    if command == "git":
        if len(argv) < 2:
            return Decision(False, False, "Git subcommand is required.")
        sub = argv[1]
        if sub in READ_ONLY_GIT:
            return Decision(True, False, "Read-only Git operation.")
        if sub in APPROVAL_GIT:
            if any(flag in lowered for flag in ("--force", "-f", "--hard", "--force-with-lease", "--mirror")):
                return Decision(False, False, "Force or destructive Git flags are blocked.")
            if sub == "pull" and "--ff-only" not in argv:
                return Decision(False, False, "Git pull must include --ff-only.")
            return Decision(True, True, "Git operation changes repository state; explicit approval required.")
        return Decision(False, False, f"Git subcommand '{sub}' is not in the execution policy.")
    if command in {"pwd", "ls", "cat", "head", "tail", "find", "grep", "python", "python3"}:
        return Decision(True, True, "Command requires user approval; arbitrary shell evaluation is not supported.")
    return Decision(False, False, f"Executable '{command}' is not allowlisted.")
