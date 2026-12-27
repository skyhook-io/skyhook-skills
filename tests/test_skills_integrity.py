from pathlib import Path
import re
import unittest

REPO = Path(__file__).resolve().parent.parent
COMMANDS_DIR = REPO / "plugins/skyhook-skills/commands"
CODEX_SKILLS_DIR = REPO / "codex/skills"

ALLOWED_PIN_FILES = {
    "plugins/skyhook-skills/commands/cross-review.md",
    "plugins/skyhook-skills/commands/codex-review.md",
    "README.md",
}

MODEL_PIN_RE = re.compile(r"\b(?:gpt-6\.\d+-[\w-]+|gpt-5\.\d+-[\w-]+|gemini-4-[\w-]+)\b")


def github_slug(heading: str) -> str:
    text = heading.strip().lower()
    text = re.sub(r"[`*_~]", "", text)
    text = re.sub(r"[^\w\s-]", "", text)
    text = re.sub(r"\s+", "-", text)
    return text


def strip_fenced_blocks(text: str) -> str:
    return re.sub(r"```.*?```", "", text, flags=re.DOTALL)


class SkillsIntegrityTest(unittest.TestCase):
    def test_every_canonical_command_has_description_frontmatter(self):
        commands = sorted(COMMANDS_DIR.glob("*.md"))
        self.assertGreaterEqual(len(commands), 20)
        for cmd in commands:
            text = cmd.read_text()
            match = re.match(r"\A---\n(.*?)\n---\n", text, re.DOTALL)
            self.assertIsNotNone(match, f"Missing YAML frontmatter in {cmd.name}")
            desc = re.search(r"^description:\s*\S.+$", match.group(1), re.MULTILINE)
            self.assertIsNotNone(desc, f"Missing description frontmatter in {cmd.name}")

    def test_every_codex_skill_has_matching_frontmatter_and_valid_command_refs(self):
        skill_dirs = sorted(p for p in CODEX_SKILLS_DIR.iterdir() if p.is_dir())
        self.assertGreaterEqual(len(skill_dirs), 10)
        for skill_dir in skill_dirs:
            skill_md = skill_dir / "SKILL.md"
            self.assertTrue(skill_md.is_file(), f"Missing {skill_md}")
            text = skill_md.read_text()
            match = re.match(r"\A---\n(.*?)\n---\n", text, re.DOTALL)
            self.assertIsNotNone(match, f"Missing YAML frontmatter in {skill_md}")
            fm = match.group(1)
            name_match = re.search(r"^name:\s*(\S+)\s*$", fm, re.MULTILINE)
            desc_match = re.search(r"^description:\s*\S.+$", fm, re.MULTILINE)
            self.assertIsNotNone(name_match, f"Missing name in {skill_md}")
            self.assertIsNotNone(desc_match, f"Missing description in {skill_md}")
            self.assertEqual(name_match.group(1), skill_dir.name)

            refs = re.findall(
                r"`(?:\.\./|~/.codex/skills/)skyhook-skills-commands/([^`/]+\.md)`",
                text,
            )
            for ref in refs:
                self.assertTrue(
                    (COMMANDS_DIR / ref).is_file(),
                    f"Broken canonical command ref {ref} in {skill_md}",
                )

    def test_model_pins_stay_centralized_and_no_stale_sol(self):
        candidates = (
            list(COMMANDS_DIR.glob("*.md"))
            + list(CODEX_SKILLS_DIR.glob("*/SKILL.md"))
            + list((REPO / "antigravity/skills").glob("*/SKILL.md"))
            + [REPO / "README.md"]
        )
        for path in candidates:
            rel = path.relative_to(REPO).as_posix()
            text = path.read_text()
            self.assertNotIn("gpt-6.2-sol", text, f"Stale Sol pin found in {rel}")
            pins = MODEL_PIN_RE.findall(text)
            if rel not in ALLOWED_PIN_FILES:
                self.assertEqual(
                    pins,
                    [],
                    f"Unexpected hardcoded model pin(s) {pins} in {rel}; reference cross-review.md instead",
                )

    def test_internal_markdown_anchors_resolve(self):
        for cmd in sorted(COMMANDS_DIR.glob("*.md")):
            body = strip_fenced_blocks(cmd.read_text())
            headings = {
                github_slug(m.group(1))
                for m in re.finditer(r"^#{1,6}\s+(.+?)\s*$", body, re.MULTILINE)
            }
            for match in re.finditer(r"\[[^\]]+\]\(#([a-z0-9-]+)\)", body):
                anchor = match.group(1)
                self.assertIn(
                    anchor,
                    headings,
                    f"Broken internal anchor #{anchor} in {cmd.name} (headings: {sorted(headings)})",
                )

    def test_readme_codex_skill_list_matches_disk(self):
        readme = (REPO / "README.md").read_text()
        match = re.search(
            r"companion entry points\s+(.*?); those skills",
            readme,
            re.DOTALL,
        )
        self.assertIsNotNone(match, "Could not find Codex companion skill list in README.md")
        listed = set(re.findall(r"`([a-z0-9-]+)`", match.group(1)))
        on_disk = {p.name for p in CODEX_SKILLS_DIR.iterdir() if p.is_dir()}
        self.assertEqual(
            listed,
            on_disk,
            f"README Codex skill list drifts from codex/skills/: listed={sorted(listed)} disk={sorted(on_disk)}",
        )

    def test_claude_reviewer_recipes_share_restricted_readonly_flags(self):
        claude_recipe_files = [
            COMMANDS_DIR / "cross-review.md",
            COMMANDS_DIR / "devils-advocate.md",
            COMMANDS_DIR / "interface-scorecard.md",
            CODEX_SKILLS_DIR / "claude-review/SKILL.md",
        ]
        for path in claude_recipe_files:
            text = path.read_text()
            self.assertIn("--restricted", text, f"Missing --restricted in {path.name}")
            self.assertIn("--strict-mcp-config", text, f"Missing --strict-mcp-config in {path.name}")
            self.assertIn('--tools "Read,Grep,Glob"', text, f"Missing read-only --tools in {path.name}")
            self.assertNotIn("Bash(git", text, f"Found Bash git allowance in {path.name}; use parent-generated diff + Read/Grep/Glob")


if __name__ == "__main__":
    unittest.main()
