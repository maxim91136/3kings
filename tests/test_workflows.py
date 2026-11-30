"""Regeln für die Workflows: Actions gepinnt, Rechte gesetzt, Zugangsdaten nur dort, wo ein Workflow ins Repo schreibt.

Hält die Begründung der Ausnahme in .github/zizmor.yml fest (artipacked): Kein Workflow lädt Artefakte hoch
oder nutzt einen Cache, und nur Workflows mit git push behalten die Zugangsdaten aus actions/checkout.
"""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WF = {p.name: p.read_text(encoding="utf-8") for p in sorted((ROOT / ".github" / "workflows").glob("*.y*ml"))}


def ausnahmen():
    text = (ROOT / ".github" / "zizmor.yml").read_text(encoding="utf-8")
    return set(re.findall(r"^\s+- (\S+\.ya?ml)\s*$", text, re.M))


class Workflows(unittest.TestCase):
    def test_es_gibt_workflows(self):
        self.assertTrue(WF)

    def test_actions_auf_commit_gepinnt(self):
        for name, text in WF.items():
            for ziel in re.findall(r"uses:\s*(\S+)", text):
                self.assertRegex(ziel, r"@[0-9a-f]{40}$", f"{name}: {ziel} ist nicht auf einen Commit gepinnt")

    def test_rechte_gesetzt(self):
        for name, text in WF.items():
            self.assertRegex(text, r"(?m)^permissions:", f"{name}: permissions fehlt")

    def test_keine_artefakte_kein_cache(self):
        for name, text in WF.items():
            for wort in ("upload-artifact", "actions/cache", "cache:"):
                self.assertNotIn(wort, text, f"{name}: {wort} würde die Ausnahme artipacked entwerten")

    def test_ausnahmen_nur_fuer_schreibende_workflows(self):
        liste = ausnahmen()
        self.assertTrue(liste <= set(WF), f"zizmor.yml nennt unbekannte Workflows: {sorted(liste - set(WF))}")
        for name, text in WF.items():
            schreibt = "git push" in text
            if name in liste:
                self.assertTrue(schreibt, f"{name}: steht in der Ausnahme, schreibt aber nicht ins Repo")
                self.assertRegex(text, r"(?m)^\s+contents: write", f"{name}: schreibt ohne contents: write")
            else:
                self.assertFalse(schreibt, f"{name}: schreibt ins Repo, fehlt aber in .github/zizmor.yml")
                self.assertIn("persist-credentials: false", text, f"{name}: Zugangsdaten bleiben ohne Grund erhalten")


if __name__ == "__main__":
    unittest.main()
