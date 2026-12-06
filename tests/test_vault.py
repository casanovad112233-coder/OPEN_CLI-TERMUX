from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts import vault_init, vault_run


ROOT = Path(__file__).resolve().parents[1]


class VaultInitializerTests(unittest.TestCase):
    def test_help_exits_without_prompting_for_secrets(self) -> None:
        result = subprocess.run(
            [sys.executable, str(ROOT / "scripts" / "vault-init.py"), "--help"],
            cwd=ROOT,
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Create an encrypted local API-key vault", result.stdout)
        self.assertNotIn("OPENAI_API_KEY:", result.stdout)

    def test_custom_parent_must_be_private(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            parent = Path(tmp) / "vault-dir"
            parent.mkdir(mode=0o700)
            os.chmod(parent, 0o755)
            with self.assertRaisesRegex(ValueError, "private permissions"):
                vault_init._prepare_parent(parent / "vault.age")

    def test_custom_parent_rejects_symlink(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            real = Path(tmp) / "real"
            real.mkdir(mode=0o700)
            os.chmod(real, 0o700)
            link = Path(tmp) / "link"
            link.symlink_to(real, target_is_directory=True)
            with self.assertRaisesRegex(ValueError, "symlink"):
                vault_init._prepare_parent(link / "vault.age")


class VaultRunnerTests(unittest.TestCase):
    def _vault(self, parent: Path, payload: bytes) -> Path:
        os.chmod(parent, 0o700)
        vault = parent / "vault.age"
        vault.write_bytes(b"encrypted-placeholder")
        os.chmod(vault, 0o600)
        return vault

    def test_duplicate_json_keys_rejected(self) -> None:
        with self.assertRaisesRegex(ValueError, "duplicate"):
            vault_run._unique_object([("OPENAI_API_KEY", "one"), ("OPENAI_API_KEY", "two")])

    def test_valid_allowlisted_payload_accepted(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            parent = Path(tmp)
            vault = self._vault(parent, b"")
            payload = json.dumps({"OPENAI_API_KEY": "test-value"}).encode()
            with patch.object(vault_run.subprocess, "run", return_value=subprocess.CompletedProcess(
                args=["age"], returncode=0, stdout=payload
            )):
                result = vault_run._load_vault(vault, "/usr/bin/age")
            self.assertEqual(result, {"OPENAI_API_KEY": "test-value"})

    def test_unlisted_environment_key_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            vault = self._vault(Path(tmp), b"")
            payload = json.dumps({"GH_TOKEN": "not-allowed"}).encode()
            with patch.object(vault_run.subprocess, "run", return_value=subprocess.CompletedProcess(
                args=["age"], returncode=0, stdout=payload
            )):
                with self.assertRaisesRegex(ValueError, "unsupported"):
                    vault_run._load_vault(vault, "/usr/bin/age")

    def test_insecure_parent_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            parent = Path(tmp)
            vault = self._vault(parent, b"")
            os.chmod(parent, 0o755)
            with self.assertRaisesRegex(ValueError, "parent directory permissions"):
                vault_run._load_vault(vault, "/usr/bin/age")

    def test_symlink_vault_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            parent = Path(tmp)
            real = self._vault(parent, b"")
            link = parent / "link.age"
            link.symlink_to(real)
            with self.assertRaisesRegex(ValueError, "symlink"):
                vault_run._load_vault(link, "/usr/bin/age")


if __name__ == "__main__":
    unittest.main()
