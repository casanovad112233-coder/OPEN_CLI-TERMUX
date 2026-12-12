import tempfile
import unittest
from pathlib import Path

from opencli.config import default_config, init_config, load_config
from opencli.policy import classify_action
from opencli.router import generate
from opencli.providers.base import ProviderError


class ConfigTests(unittest.TestCase):
    def test_init_is_private_and_does_not_overwrite(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "cfg" / "ai.toml"
            init_config(target)
            self.assertEqual(target.read_text(), default_config())
            self.assertEqual(target.stat().st_mode & 0o777, 0o600)
            self.assertEqual(load_config(target)["chat"]["default_provider"], "local")
            with self.assertRaises(FileExistsError):
                init_config(target)

    def test_load_validates_timeout(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "ai.toml"
            target.write_text("[chat]\ntimeout_seconds = 2\n")
            with self.assertRaises(ValueError):
                load_config(target)


class PolicyTests(unittest.TestCase):
    def test_read_only_git_is_allowed_without_approval(self):
        result = classify_action(["git", "status"])
        self.assertTrue(result.allowed)
        self.assertFalse(result.requires_approval)

    def test_mutating_git_requires_approval(self):
        result = classify_action(["git", "push"])
        self.assertTrue(result.allowed)
        self.assertTrue(result.requires_approval)

    def test_force_push_and_force_with_lease_are_blocked(self):
        self.assertFalse(classify_action(["git", "push", "--force"]).allowed)
        self.assertFalse(classify_action(["git", "push", "--force-with-lease"]).allowed)

    def test_pull_requires_fast_forward_only(self):
        self.assertFalse(classify_action(["git", "pull"]).allowed)
        self.assertTrue(classify_action(["git", "pull", "--ff-only"]).requires_approval)

    def test_sensitive_path_is_blocked(self):
        self.assertFalse(classify_action(["cat", ".ssh/id_ed25519"]).allowed)

    def test_shell_and_unknown_executables_are_not_allowed(self):
        self.assertFalse(classify_action(["bash", "-c", "echo unsafe"]).allowed)
        self.assertFalse(classify_action(["unknown-command"]).allowed)

    def test_null_byte_is_rejected(self):
        self.assertFalse(classify_action(["git", "status\x00"]).allowed)


class RouterTests(unittest.TestCase):
    def test_unknown_provider_fails_closed(self):
        with self.assertRaises(ProviderError):
            generate("unknown", [], {})

    def test_local_requires_model_configuration(self):
        with self.assertRaises(ProviderError):
            generate("local", [], {"local": {}, "chat": {}})


if __name__ == "__main__":
    unittest.main()
