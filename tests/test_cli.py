from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from llm_brain_kit.cli import bundled_skill_names, main


class CliTest(unittest.TestCase):
    def test_init_doctor_graph_and_raw(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td) / "brain"
            self.assertEqual(main(["init", str(root), "--agent", "all", "--name", "Test Brain", "--owner", "Tester"]), 0)
            self.assertEqual(main(["doctor", str(root)]), 0)
            self.assertEqual(main(["agent", "doctor", "--root", str(root)]), 0)
            self.assertEqual(main(["privacy", "audit", "--root", str(root)]), 0)
            self.assertEqual(main(["graphify", str(root), "--promote"]), 0)
            self.assertTrue((root / "graphify-out/graph.json").exists())
            graph = json.loads((root / "graphify-out/graph.json").read_text())
            self.assertGreater(len(graph["nodes"]), 0)
            self.assertEqual(main(["graph", "info", "--root", str(root)]), 0)
            self.assertEqual(main(["graph", "search", "llm wiki", "--root", str(root)]), 0)

            source = Path(td) / "source.md"
            source.write_text("# Source\n\nA small source.\n", encoding="utf-8")
            self.assertEqual(main(["raw", "add", str(source), "--root", str(root), "--kind", "file", "--privacy-tier", "public_safe"]), 0)
            manifest = json.loads((root / "raw/.manifest.json").read_text())
            self.assertEqual(len(manifest["sources"]), 1)
            entry = manifest["sources"][0]
            self.assertEqual(manifest["schema_version"], "brain-source-capture-manifest/v1")
            self.assertEqual(entry["schema_version"], "brain-source-capture-manifest/v1")
            self.assertEqual(entry["source_id"], entry["id"])
            self.assertEqual(entry["source_type"], "file")
            self.assertEqual(entry["privacy_tier"], "public_safe")
            self.assertEqual(entry["raw_artifacts"][0]["role"], "primary_raw")
            self.assertEqual(entry["pages_touched"], [])
            self.assertEqual(entry["links_added"], [])
            self.assertIn("timestamps", entry)
            self.assertIn("verification", entry)

    def test_index_write(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td) / "brain"
            self.assertEqual(main(["init", str(root)]), 0)
            self.assertEqual(main(["index", str(root), "--write"]), 0)
            text = (root / "index.md").read_text(encoding="utf-8")
            self.assertIn("[[example-project]]", text)

    def test_work_init_adds_scope_files(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td) / "work-brain"
            self.assertEqual(main(["init", str(root), "--work", "--name", "Work Brain", "--owner", "Tester"]), 0)
            scope = (root / "WORK-SCOPE.md").read_text(encoding="utf-8")
            agents = (root / "AGENTS.md").read_text(encoding="utf-8")
            self.assertIn("employer-approved work context", scope)
            self.assertIn("local-only", scope)
            self.assertIn("Work-Scoped Vault Rules", agents)
            self.assertIn("Do not publish, sync, or push", agents)
            self.assertIn("Customer context", agents)
            self.assertEqual(main(["doctor", str(root)]), 0)

    def test_agent_ready_init_creates_contract(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td) / "brain"
            self.assertEqual(main(["init", str(root), "--agent", "all", "--name", "Friend Brain", "--owner", "Friend"]), 0)
            for path in [
                "AGENTS.md",
                "CLAUDE.md",
                "HERMES.md",
                "config/brain-kit.toml",
                "operations/inbox/README.md",
                "operations/tasks/README.md",
                "operations/receipts/README.md",
                "operations/telemetry/README.md",
                "queue/README.md",
                "status/README.md",
                "receipts/README.md",
                "raw/cleaned/README.md",
                "raw/sources/README.md",
            ]:
                self.assertTrue((root / path).exists(), path)
            config = (root / "config/brain-kit.toml").read_text(encoding="utf-8")
            self.assertIn("[vault]", config)
            self.assertIn("[privacy]", config)
            self.assertIn("[agent]", config)
            self.assertIn('agent_mode = "all"', config)
            self.assertEqual(main(["agent", "doctor", "--root", str(root)]), 0)

    def test_privacy_audit_fails_on_secret(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td) / "brain"
            self.assertEqual(main(["init", str(root)]), 0)
            secret = "OPENAI_API_" + "KEY=" + "sk-" + "testsecret000000000000\n"
            (root / "notes.md").write_text(secret, encoding="utf-8")
            self.assertEqual(main(["privacy", "audit", "--root", str(root)]), 1)

    def test_skills_install_to_custom_destination(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            dest = Path(td) / "skills"
            self.assertEqual(main(["skills", "list"]), 0)
            self.assertEqual(main(["skills", "install", "--target", "claude", "--dest", str(dest)]), 0)
            expected = [
                "brain-agent-loop",
                "brain-graph",
                "brain-hermes-bridge",
                "brain-ingest",
                "brain-maintenance",
                "brain-privacy-audit",
                "brain-search",
                "brain-source-capture",
                "brain-wiki",
                "brain-work-safety",
            ]
            self.assertEqual(bundled_skill_names(), expected)
            for name in expected:
                self.assertTrue((dest / name / "SKILL.md").exists(), name)


if __name__ == "__main__":
    unittest.main()
