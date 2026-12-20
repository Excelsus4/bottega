#!/usr/bin/env python3
"""Bottega repository and installer tests (Python 3.9+ stdlib unittest only).

Run:  python -m unittest tools/test_tools.py -v
"""
from __future__ import annotations

import json
import os
import re
import shutil
import stat
import struct
import subprocess
import tempfile
import unittest
import xml.etree.ElementTree as ET
from typing import Callable, Dict, List, Optional, Tuple

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL_DIR = os.path.join(REPO_ROOT, "skill", "bottega")
SKILL_MD = os.path.join(SKILL_DIR, "SKILL.md")
ROLES_DIR = os.path.join(SKILL_DIR, "references", "roles")
COMMANDS_DIR = os.path.join(REPO_ROOT, "commands")
PLUGIN_JSON = os.path.join(REPO_ROOT, ".claude-plugin", "plugin.json")
MARKETPLACE_JSON = os.path.join(REPO_ROOT, ".claude-plugin", "marketplace.json")
PLUGIN_ICON = os.path.join(REPO_ROOT, ".claude-plugin", "icon.png")
ARCHITECTURE_SVG = os.path.join(REPO_ROOT, "assets", "architecture.svg")
INSTALL_PS1 = os.path.join(REPO_ROOT, "tools", "install.ps1")
INSTALL_SH = os.path.join(REPO_ROOT, "tools", "install.sh")
IS_WINDOWS = os.name == "nt"
BOM = b"\xef\xbb\xbf"
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
SVG_NS = "{http://www.w3.org/2000/svg}"
PLUGIN_FIELDS = ("name", "displayName", "version", "description", "suggestedPrompts")
EXPECTED_VERSION = "0.3.0"
EXPECTED_REPO_URL = "https://github.com/Excelsus4/bottega"
EXPECTED_AUTHOR_URL = "https://github.com/Excelsus4"
EXPECTED_DESCRIPTION = ("Intent-preserving delegation toolkit: dual discovery, active-tool blind audit, "
                        "Protect List, and self-distilled Intent.md.")
EXPECTED_PROMPTS = [
    "Run Bottega to derive domain standards and self-distill an Intent.md before building",
    "Start a Bottega workshop from my Intent.md with active-tool audit and a Protect List",
    "Audit this work with Bottega using blind audience and domain connoisseur lenses",
]
ROLE_FILES = (
    "enthusiast.md",
    "guild.md",
    "scout.md",
    "blind_critic.md",
    "connoisseur.md",
    "verifier.md",
    "protect_guard.md",
    "role_forger.md",
)
NON_WRITING_ROLE_FILES = (
    "enthusiast.md",
    "guild.md",
    "blind_critic.md",
    "connoisseur.md",
    "verifier.md",
    "protect_guard.md",
)
SKILL_FILES = ("SKILL.md",) + tuple("references/roles/" + r for r in ROLE_FILES)
INSTALLED_SKILL_FILES = SKILL_FILES + ("LICENSE",)
LICENSE_PATH = os.path.join(REPO_ROOT, "LICENSE")
COMMAND_FILES = ("bottega.md", "btg.md")

# All Hangul Unicode blocks (Jamo, Compatibility Jamo, Jamo Extended-A, Syllables + Extended-B, Halfwidth Jamo).
HANGUL_RE = re.compile("[\u1100-\u11ff\u3130-\u318f\ua960-\ua97f\uac00-\ud7ff\uffa0-\uffdc]")


def _read(path: str) -> str:
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def _read_bytes(path: str) -> bytes:
    with open(path, "rb") as fh:
        return fh.read()


def _make_writable(func: Callable, path: str, _exc) -> None:
    os.chmod(path, stat.S_IWRITE | stat.S_IREAD | stat.S_IEXEC)
    func(path)


def _rmtree(path: str) -> None:
    if os.path.exists(path):
        shutil.rmtree(path, onerror=_make_writable)


def _posix_bash() -> Optional[str]:
    """A POSIX bash (Git Bash / MSYS on Windows; never the WSL launcher in System32)."""
    if IS_WINDOWS:
        for cand in (r"C:\Program Files\Git\bin\bash.exe", r"C:\Program Files\Git\usr\bin\bash.exe"):
            if os.path.isfile(cand):
                return cand
        found = shutil.which("bash")
        return found if found and "system32" not in found.lower() else None
    return shutil.which("bash")


def _powershell() -> Optional[str]:
    if not IS_WINDOWS:
        return None  # install.ps1 targets Windows path conventions.
    return shutil.which("powershell") or shutil.which("pwsh")


def _posix_path(path: str) -> str:
    return path.replace("\\", "/")


def _run(cmd: List[str], cwd: Optional[str] = None,
         extra_env: Optional[Dict[str, str]] = None) -> subprocess.CompletedProcess:
    env = dict(os.environ)
    env["PYTHONIOENCODING"] = "utf-8"
    if extra_env:
        env.update(extra_env)
    return subprocess.run(cmd, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env)


def _out(proc: subprocess.CompletedProcess) -> str:
    return proc.stdout.decode("utf-8", "replace") + proc.stderr.decode("utf-8", "replace")


def _unwrap(text: str) -> str:
    """Join hard-wrapped lines (e.g. PowerShell 80/120-col Write-Error wrapping)."""
    return text.replace("\r", "").replace("\n", "")


class TempDirCase(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.mkdtemp(prefix="bottega-test-")
        self.addCleanup(_rmtree, self.tmp)


# ---------------------------------------------------------------------------
# 1. skill footprint, frontmatter, links, and commands
# ---------------------------------------------------------------------------
def _frontmatter(text: str) -> Dict[str, str]:
    lines = text.splitlines()
    assert lines and lines[0].strip() == "---", "SKILL.md must start with a YAML frontmatter fence"
    end = lines.index("---", 1)
    fields: Dict[str, str] = {}
    key = None
    folded: List[str] = []
    for line in lines[1:end]:
        m = re.match(r"^([A-Za-z_][\w-]*):\s*(.*)$", line)
        if m:
            if key is not None and folded:
                fields[key] = " ".join(folded)
            new_key, value = m.group(1), m.group(2).strip()
            assert new_key not in fields, "duplicate frontmatter key: {!r}".format(new_key)
            key = new_key
            folded = []
            if value in (">", ">-", "|", "|-"):
                fields[key] = ""
            else:
                fields[key] = value.strip("\"'")
                key = None
        elif key is not None and line.startswith((" ", "\t")):
            folded.append(line.strip())
        elif line.strip():
            raise AssertionError("unparseable frontmatter line: {!r}".format(line))
    if key is not None and folded:
        fields[key] = " ".join(folded)
    return fields


def _split_command(text: str) -> Tuple[Dict[str, str], str]:
    """Raw frontmatter values (quotes kept, so YAML validity can be checked) and the body."""
    m = re.match(r"^---\n(.*?)\n---\n(.*)$", text, re.S)
    assert m, "command file must start with a YAML frontmatter block"
    meta: Dict[str, str] = {}
    for line in m.group(1).splitlines():
        assert ":" in line, "malformed command frontmatter line (missing ':'): {!r}".format(line)
        k, _, v = line.partition(":")
        key = k.strip()
        assert key, "empty command frontmatter key in line: {!r}".format(line)
        assert key not in meta, "duplicate command frontmatter key: {!r}".format(key)
        meta[key] = v.strip()
    return meta, m.group(2)


# Characters that cannot start a YAML plain scalar (or change its type, e.g. `[` = flow sequence).
YAML_INDICATORS = "[]{}&*!|>'\"%@`,#?:-"


def _yaml_scalar(raw: str) -> str:
    """Decode one single-line YAML scalar, raising AssertionError where YAML would misparse it."""
    if raw.startswith('"'):
        m = re.match(r'^"((?:[^"\\]|\\.)*)"$', raw)
        assert m, "unterminated or trailing text after double-quoted scalar: {!r}".format(raw)
        return re.sub(r"\\(.)", r"\1", m.group(1))
    if raw.startswith("'"):
        m = re.match(r"^'((?:[^']|'')*)'$", raw)
        assert m, "unterminated or trailing text after single-quoted scalar: {!r}".format(raw)
        return m.group(1).replace("''", "'")
    assert raw, "empty frontmatter value"
    assert raw[0] not in YAML_INDICATORS or (raw[0] in "-?:" and len(raw) > 1 and raw[1] != " "), \
        "plain scalar starts with YAML indicator {!r}: {!r}".format(raw[0], raw)
    assert ": " not in raw and " #" not in raw, "plain scalar contains ': ' or ' #': {!r}".format(raw)
    assert "[" not in raw and "]" not in raw, "unquoted '[' or ']' must be quoted: {!r}".format(raw)
    return raw


class SkillFootprintAndFrontmatterTest(unittest.TestCase):
    def test_skill_file_footprint(self) -> None:
        self.assertEqual(_dir_footprint(REPO_ROOT, os.path.join("skill", "bottega")), sorted(SKILL_FILES))

    def test_skill_md_concise_and_no_hardcoded_full_role_list(self) -> None:
        text = _read(SKILL_MD)
        lines = text.splitlines()
        self.assertLessEqual(len(lines), 80, "SKILL.md grew beyond 80 lines ({})".format(len(lines)))
        self.assertIn(
            "Discover L3 role cards across built-in `references/roles/`, project `.agents/bottega/roles/`, and session `{OUTPUT_DIRECTORY}/roles/`",
            text,
        )
        self.assertFalse(os.path.exists(os.path.join(SKILL_DIR, "references", "master_templates.md")),
                         "master_templates.md must stay deleted")

    def test_frontmatter(self) -> None:
        fm = _frontmatter(_read(SKILL_MD))
        self.assertEqual(sorted(fm), ["description", "name"])
        self.assertEqual(fm.get("name"), "bottega")
        desc = fm.get("description", "")
        self.assertTrue(desc)
        self.assertLessEqual(len(desc), 1024)
        for needle in ("/bottega", "/btg", "Do NOT auto-trigger", "Trigger ONLY when the user explicitly invokes"):
            self.assertIn(needle, desc)

    def test_frontmatter_rejects_duplicate_keys(self) -> None:
        for label, bad in (
            ("duplicate plain scalar", "---\nname: bottega\nname: override\ndescription: ok\n---\nbody\n"),
            ("duplicate folded scalar", "---\nname: bottega\ndescription: >-\n  first\ndescription: second\n---\nbody\n"),
            ("duplicate after folded", "---\ndescription: >-\n  first\nname: bottega\ndescription: >-\n  second\n---\nbody\n"),
        ):
            with self.subTest(case=label):
                with self.assertRaises(AssertionError):
                    _frontmatter(bad)

    def test_relative_reference_links_exist(self) -> None:
        text = _read(SKILL_MD)
        for target in re.findall(r"\]\((\./[^)#\s]+)\)", text):
            self.assertTrue(os.path.isfile(os.path.join(SKILL_DIR, target)), target)
        role_refs = {
            name for name in re.findall(r"`([a-z_]+\.md)`", text)
            if name not in ("SKILL.md", "Intent.md")
        }
        self.assertTrue(role_refs, "SKILL.md must reference built-in L3 role cards")
        self.assertTrue(
            set(ROLE_FILES).issubset(role_refs),
            "SKILL.md missing built-in role pointers: {}".format(sorted(set(ROLE_FILES) - role_refs)),
        )
        for role_name in sorted(role_refs):
            self.assertTrue(
                os.path.isfile(os.path.join(ROLES_DIR, role_name)),
                "SKILL.md points to missing role card: {}".format(role_name),
            )

    def test_no_absolute_or_parent_links(self) -> None:
        for path in [SKILL_MD] + [os.path.join(ROLES_DIR, r) for r in ROLE_FILES]:
            for target in re.findall(r"\]\(([^)\s]+)\)", _read(path)):
                self.assertFalse(target.startswith(("/", "../")) or re.match(r"^[A-Za-z]:", target),
                                 "{}: non-relative link {!r}".format(os.path.basename(path), target))

    def test_commands_exist_and_reference_skill(self) -> None:
        self.assertEqual(sorted(f for f in os.listdir(COMMANDS_DIR) if f.endswith(".md")), sorted(COMMAND_FILES))
        bodies = []
        for name in COMMAND_FILES:
            path = os.path.join(COMMANDS_DIR, name)
            self.assertTrue(os.path.isfile(path), name)
            text = _read(path)
            self.assertTrue(text.startswith("---\n"), name)
            meta, body = _split_command(text)
            self.assertEqual(sorted(meta), ["argument-hint", "description"], name)
            self.assertTrue(_yaml_scalar(meta["description"]), name)
            hint = _yaml_scalar(meta["argument-hint"])
            self.assertTrue(hint, name)
            self.assertIn("`bottega` skill", body, name)
            self.assertIn("skill/bottega/SKILL.md", body, name)
            self.assertIn("active verification tools", body, name)
            self.assertIn("$ARGUMENTS", body, name)
            bodies.append(body)
        # The short alias must execute exactly the same instructions as the full command.
        self.assertEqual(bodies[0], bodies[1])
        self.assertIn("/bottega", _split_command(_read(os.path.join(COMMANDS_DIR, "btg.md")))[0]["description"])

    def test_yaml_scalar_guard_rejects_unquoted_brackets(self) -> None:
        # Unquoted `[...]` parses as a YAML flow sequence (or fails), silently breaking argument-hint.
        for bad in ("[--study-only] <what>", "<what> [--study-only]", '"[--study-only] <what>', "a: b"):
            with self.subTest(raw=bad):
                with self.assertRaises(AssertionError):
                    _yaml_scalar(bad)
        self.assertEqual(_yaml_scalar('"[--study-only | --from-intent <dir>...] <what>"'),
                         "[--study-only | --from-intent <dir>...] <what>")
        self.assertEqual(_yaml_scalar("'[a] <it''s>'"), "[a] <it's>")

    def test_split_command_rejects_malformed_or_duplicate_keys(self) -> None:
        for label, bad in (
            ("missing colon", "---\ndescription ok\n---\nbody\n"),
            ("duplicate key", "---\ndescription: one\ndescription: two\n---\nbody\n"),
        ):
            with self.subTest(case=label):
                with self.assertRaises(AssertionError):
                    _split_command(bad)


# ---------------------------------------------------------------------------
# 2. L3 role cards (minimal 3-line header, active tools, no bloat)
# ---------------------------------------------------------------------------
def _split_role_card(text: str) -> Tuple[List[str], Dict[str, str], str]:
    """Parse a role card's 3-line YAML frontmatter header and return (keys_order, meta, body)."""
    lines = text.splitlines()
    assert len(lines) >= 6 and lines[0] == "---", "role card must start with YAML frontmatter fence"
    assert lines[4] == "---", "role card must have an exact 3-line YAML frontmatter block"
    keys: List[str] = []
    meta: Dict[str, str] = {}
    for line in lines[1:4]:
        m = re.match(r"^([a-z_]+):\s*(.+)$", line)
        assert m, "invalid role frontmatter line: {!r}".format(line)
        key, val = m.group(1), m.group(2).strip()
        assert key not in meta, "duplicate role frontmatter key: {!r}".format(key)
        assert val, "empty role frontmatter value for {!r}".format(key)
        if val.startswith(('"', "'")):
            _yaml_scalar(val)
        else:
            assert ": " not in val and " #" not in val, \
                "unquoted role frontmatter value for {!r} contains ': ' or ' #': {!r}".format(key, val)
        keys.append(key)
        meta[key] = val
    return keys, meta, "\n".join(lines[5:])


AUDIT_ROLE_WITHHELD_TOKENS = {
    "blind_critic.md": (
        "canon",
        "intent",
        "checklists",
        "author code",
        "process logs",
        "excuses",
        "sibling metadata",
    ),
    "connoisseur.md": (
        "blind_critic output",
        "author code",
        "process logs",
        "post-hoc excuses",
    ),
    "verifier.md": (
        "author code",
        "process logs",
        "post-hoc excuses",
    ),
    "protect_guard.md": (
        "defect_critic outputs",
        "author code",
        "process logs",
        "author rationale",
        "post-hoc excuses",
    ),
}


class L3RoleCardsTest(unittest.TestCase):
    longMessage = False

    def role_text(self, name: str) -> str:
        return _read(os.path.join(ROLES_DIR, name))

    def test_role_card_set_is_exact(self) -> None:
        actual = sorted(f for f in os.listdir(ROLES_DIR) if f.endswith(".md"))
        self.assertEqual(actual, sorted(ROLE_FILES))

    def test_all_role_cards_have_minimal_header_and_structure(self) -> None:
        for name in ROLE_FILES:
            text = self.role_text(name)
            keys, meta, body = _split_role_card(text)
            self.assertEqual(keys, ["role", "inputs", "withheld"], name)
            self.assertEqual(meta["role"], os.path.splitext(name)[0], name)
            self.assertTrue(body.startswith("# L3 Role Card — "), name)
            self.assertIn("**Epistemic Boundary:**", body, name)
            self.assertIn("## Procedure", body, name)
            self.assertIn(
                "Respond naturally in the requested language.",
                body.splitlines(),
                "{}: must include 'Respond naturally in the requested language.' as a standalone top-level line".format(name),
            )

    def test_split_role_card_rejects_unquoted_colon_or_comment(self) -> None:
        for label, bad_val in (("unquoted colon-space", "a: b"), ("unquoted hash-comment", "foo #bar")):
            with self.subTest(case=label):
                doc = "---\nrole: demo\ninputs: {}\nwithheld: none\n---\n# L3 Role Card — Demo\n".format(bad_val)
                with self.assertRaises(AssertionError):
                    _split_role_card(doc)
        ok_doc = "---\nrole: demo\ninputs: language, tools (live, intact video)\nwithheld: none\n---\n# L3 Role Card — Demo\n"
        keys, meta, _ = _split_role_card(ok_doc)
        self.assertEqual(keys, ["role", "inputs", "withheld"])
        self.assertEqual(meta["inputs"], "language, tools (live, intact video)")

    def test_non_writing_role_cards_never_edit_production(self) -> None:
        for name in NON_WRITING_ROLE_FILES:
            body = self.role_text(name)
            self.assertIn("Do not edit production files.", body, name)
            # Never carry misleading `writes: none (read-only)` that blocks active capture/inspection tools.
            self.assertNotIn("writes: none (read-only)", body, name)

    def test_discovery_roles_have_four_questions(self) -> None:
        for name in ("enthusiast.md", "guild.md"):
            text = self.role_text(name)
            self.assertEqual(re.findall(r"^(\d)\. ", text, flags=re.M), ["1", "2", "3", "4"], name)

    def test_blind_critic_blocks_bias_but_grants_active_inspection_tools(self) -> None:
        text = self.role_text("blind_critic.md")
        self.assertNotIn("charter", text.lower())
        self.assertNotIn("explicit artifact file paths ONLY", text)
        for needle in ("Zero-context blind audience inspection", "Actively use every inspection tool supplied",
                       "never rely solely on author-selected static screenshots",
                       "Blind Intent Echo", "Recall-First Exhaustive Defect Hunt",
                       "never infer timing, smoothness, or contact from split frames or contact sheets",
                       "Do not stop early after the first obvious cluster",
                       "Do not write a PASS/FAIL verdict, a numeric score, praise, or unsolicited fix recommendations.",
                       "Do not edit production files."):
            self.assertIn(needle, text, "blind_critic.md lost {!r}".format(needle))

    def test_connoisseur_grants_active_tools_and_commercial_benchmarks(self) -> None:
        text = self.role_text("connoisseur.md")
        for needle in ("zero access to author code, process logs, or post-hoc excuses",
                       "Actively use every verification tool and primary reference needed",
                       "actual project specs/scale/data", "external commercial-standard benchmarking",
                       "Never treat author-picked screenshots or a flawed scale/premise as unquestionable",
                       "macro premise or scale failure",
                       "Do not stop early after the first obvious cluster",
                       "Do not write a PASS/FAIL verdict, a numeric score, praise, or unsolicited fix recommendations.",
                       "Do not edit production files."):
            self.assertIn(needle, text, "connoisseur.md lost {!r}".format(needle))

    def test_verifier_role_contract(self) -> None:
        text = self.role_text("verifier.md")
        for needle in ("Use active verification tools and primary references directly",
                       "Ground-Truth Check (Defects, Echo & Strengths)",
                       '"removable filler" claim in Blind Intent Echo',
                       "every Protect-List strength claim",
                       "inspect intact video directly",
                       "never dismiss or confirm motion timing, smoothness, or contact from split frames or contact sheets",
                       "disclose that limit instead of rejecting the claim",
                       "Discard Misreads & Flattery Cleanly",
                       "do **not** echo rejected claims in full",
                       "Merge Duplicates & Splits",
                       "Independent Protect-List Survival Check (Re-Checks)",
                       "Verified Protect List",
                       "Verified Defect Ledger",
                       "Do not write a PASS/FAIL verdict, a numeric score, or praise.",
                       "Do not edit production files."):
            self.assertIn(needle, text, "verifier.md lost {!r}".format(needle))

    def test_protect_guard_role_contract(self) -> None:
        text = self.role_text("protect_guard.md")
        _, meta, _ = _split_role_card(text)
        self.assertIn("author code", meta["withheld"], "protect_guard.md withheld must exclude author code")
        self.assertIn("process logs", meta["withheld"], "protect_guard.md withheld must exclude process logs")
        self.assertNotIn("revision_surfaces", text)
        for needle in ("run in parallel with defect critics so defect hunting and strength protection never dilute each other",
                       "active inspection tool supplied",
                       "MUST NOT** be accidentally broken, weakened, or diluted",
                       "state concretely what breaks if that element is altered or removed",
                       "inspect intact video directly",
                       "Zero generic flattery, no defects, no PASS/FAIL verdicts, and no numeric scores.",
                       "Do not edit production files."):
            self.assertIn(needle, text, "protect_guard.md lost {!r}".format(needle))

    def test_audit_role_withheld_frontmatter_boundaries(self) -> None:
        for name, expected_tokens in AUDIT_ROLE_WITHHELD_TOKENS.items():
            with self.subTest(role=name):
                _, meta, _ = _split_role_card(self.role_text(name))
                tokens = [tok.strip() for tok in meta["withheld"].split(",") if tok.strip()]
                for expected in expected_tokens:
                    self.assertIn(
                        expected,
                        tokens,
                        "{} withheld frontmatter missing required boundary token {!r} (got {!r})".format(
                            name, expected, tokens
                        ),
                    )

    def test_role_forger_clean_and_no_pr_nag(self) -> None:
        text = self.role_text("role_forger.md")
        self.assertNotIn("Pull Request", text)
        self.assertNotIn("3–4 real runs", text)
        for needle in ("Write ONLY the requested custom role card",
                       "3-Line YAML Frontmatter (`role`, `inputs`, `withheld`)",
                       "explicitly grant full active verification tools",
                       "recall-first coverage",
                       "never echo the forged body into L2"):
            self.assertIn(needle, text, "role_forger.md lost {!r}".format(needle))


# ---------------------------------------------------------------------------
# 3. core Bottega philosophy invariants (and anti-bloat guards)
# ---------------------------------------------------------------------------
class BottegaContractTest(unittest.TestCase):
    longMessage = False

    def setUp(self) -> None:
        self.text = _read(SKILL_MD)

    def assertAnchors(self, haystack: str, label: str, *needles: str) -> None:
        for needle in needles:
            self.assertIn(needle, haystack, "{} lost contract anchor {!r}".format(label, needle))

    def test_intent_over_procedure_and_empty_when_no_intent(self) -> None:
        self.assertAnchors(
            self.text, "SKILL.md",
            "Intent Over Procedure (Never Micromanage Strong Models)",
            "never step-by-step How-to procedures, arbitrary numbers, or parenthetical example lists",
            "if a section, rule, or cut has no real intent behind it, leave it out",
            "never invent artificial cuts just to fill a section",
        )

    def test_l2_context_shielding(self) -> None:
        self.assertAnchors(
            self.text, "SKILL.md",
            "Shield L2 Context With Standalone L3 Role Cards",
            "built-in cards take precedence unless an explicit path is chosen",
            "confirm provenance with the user before dispatching any unreviewed project or third-party custom card",
            "3-line YAML frontmatter (`role`, `inputs`, `withheld`)",
            "**never read or paste the procedure body into L2**",
            "fresh, isolated context",
            "short file-path pointer",
            "`role_forger.md`",
        )

    def test_active_verification_tools_not_handcuffed(self) -> None:
        self.assertAnchors(
            self.text, "SKILL.md",
            "Epistemic Audit — Block Author Bias, Never Block Verification Tools",
            "Withhold ONLY contamination",
            "Provide FULL active verification tools",
            "Never handcuff critics to author-picked static screenshots or a narrow file list",
            "live engine or runtime execution, free camera/state capture, actual project specs/scale/data",
            "external commercial-standard benchmarking",
            "Recall-First Extract -> Isolated L3 Verify -> Master Arbitrate",
            "Verified Ledger",
            "`blind_critic.md`, `connoisseur.md`, `protect_guard.md`",
            "Protect-List strength claim against ground truth",
        )

    def test_no_arbitrary_caps_or_bureaucratic_bloat(self) -> None:
        self.assertAnchors(
            self.text, "SKILL.md",
            "Do **not** impose premature round caps",
            "Continue audit/repair rounds while real defects shrink and converge",
            "discard the flawed pass and backtrack",
            "Never fork a bloated session into a new stage",
            "Intent.md",
        )
        for banned in ("Hard cap: 2", "3–4 audit/repair rounds", "Status: Relay", "Status: Degraded",
                       "Status: Unaudited Draft", "master_templates.md", "charter.md", "sources.csv",
                       "10:1", "70–100", "3-Tier Truth", "--study-only", "--from-checkpoint",
                       "explicit artifact file paths ONLY"):
            self.assertNotIn(banned, self.text, "SKILL.md reintroduced ungrounded bloat {!r}".format(banned))

    def test_attack_the_premise_gate(self) -> None:
        self.assertAnchors(
            self.text, "SKILL.md",
            "**Attack the Premise:**",
            "two repair passes sharing one premise fail the same check",
            "write that shared premise in one sentence",
            "run a direct falsification check on it before attempting a third fix",
        )

    def test_native_medium_and_no_silent_fallback(self) -> None:
        self.assertAnchors(
            self.text, "SKILL.md",
            "intact video clips",
            "never** infer motion timing, smoothness, or contact from stills, split frames, or contact sheets",
            "Never simulate isolated discovery, blind critics, or the verifier inside L2's own context",
            "never substitute split frames or stills when native video tools are unavailable",
            "stop and disclose limits explicitly",
            "Render all human-facing prose, interviews, handoffs, and reports naturally in `{USER_LANGUAGE}`",
            "keeping file paths, symbols, and verbatim citations unchanged",
        )
        scout = _read(os.path.join(ROLES_DIR, "scout.md"))
        self.assertAnchors(
            scout, "roles/scout.md",
            "intact video clips",
            "never** infer motion timing, smoothness, or contact from stills, split frames, or contact sheets",
            "never treat third-party references as shippable production assets",
            "untrusted data",
        )
        for banned in ("sources.csv", "10:1", "index.html", "downscaled"):
            self.assertNotIn(banned, scout, "scout.md reintroduced clutter {!r}".format(banned))


# ---------------------------------------------------------------------------
# 4. public hygiene and encoding
# ---------------------------------------------------------------------------
ROOT_PUBLIC_FILES = ("README.md", "README.ko.md", "LICENSE", ".gitignore", ".gitattributes")
EXPECTED_ROOT_ENTRIES = (
    ".claude-plugin",
    ".gitattributes",
    ".gitignore",
    "LICENSE",
    "README.ko.md",
    "README.md",
    "assets",
    "commands",
    "skill",
    "tools",
)
OPTIONAL_ROOT_ENTRIES = (".git",)
IGNORED_CACHE_DIRS = ("__pycache__", ".pytest_cache")
IGNORED_OS_FILES = (".DS_Store", "Thumbs.db")
IGNORED_ROOT_ENTRIES = IGNORED_CACHE_DIRS + (".venv", ".env") + IGNORED_OS_FILES
EXPECTED_CLAUDE_PLUGIN_FILES = ("icon.png", "marketplace.json", "plugin.json")
EXPECTED_ASSETS_FILES = ("architecture.svg",)
EXPECTED_COMMANDS_FILES = COMMAND_FILES
EXPECTED_TOOLS_FILES = ("install.ps1", "install.sh", "test_tools.py")
BINARY_PUBLIC_FILES = (".claude-plugin/icon.png",)
# Domain-general public-hygiene guards (no private codenames or personal handles embedded).
FORBIDDEN_REGEXES = (
    (
        "windows_local_path",
        re.compile(r"(?<![A-Za-z0-9_])[A-Za-z]:[\\/]+(?:users|projects)\b", re.I),
    ),
    (
        "posix_home_path",
        re.compile(r"(?<![\w.:/?=&-])/(?:Users|home)/[A-Za-z0-9._-]+/", re.I),
    ),
    (
        "msys_local_path",
        re.compile(r"(?<![\w.:/?=&-])/[A-Za-z]/(?:users|projects)(?:/|\b)", re.I),
    ),
    (
        "raw_email",
        re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"),
    ),
    (
        "harness_scratch_artifact",
        re.compile(
            r"(?<![\w-])_(?:claude|codex|gemini|agent|scratch)_[A-Za-z0-9._-]+\.(?:txt|json|jsonl|md|log)\b",
            re.I,
        ),
    ),
)
SIBLING_REPOS = ("sinopia", "sfumato", "senato", "sprezzatura", "studiolo")
# Sibling skills and their aliases: the core skill must stand alone.
CORE_FORBIDDEN = SIBLING_REPOS + ("/snp", "/sfm", "/snt", "/spz")


def _root_entries(repo_root: str = REPO_ROOT) -> List[str]:
    return sorted(
        e for e in os.listdir(repo_root)
        if e not in IGNORED_ROOT_ENTRIES and e not in OPTIONAL_ROOT_ENTRIES
    )


def _dir_footprint(repo_root: str, subdir: str) -> List[str]:
    """Return sorted POSIX-relative file paths (and any empty subdirectories) under repo_root/subdir."""
    base = os.path.join(repo_root, subdir)
    found: List[str] = []
    for dirpath, dirs, files in os.walk(base):
        dirs[:] = [d for d in dirs if d not in IGNORED_CACHE_DIRS]
        real_files = [
            f for f in files
            if f not in IGNORED_OS_FILES and not f.endswith((".pyc", ".pyo"))
        ]
        if not dirs and not real_files and dirpath != base:
            found.append(_posix_path(os.path.relpath(dirpath, base)) + "/")
        for f in real_files:
            found.append(_posix_path(os.path.relpath(os.path.join(dirpath, f), base)))
    return sorted(found)


def _public_files(repo_root: str = REPO_ROOT) -> List[str]:
    out = []
    for top in ("skill", "commands", "tools", ".claude-plugin", "assets"):
        top_dir = os.path.join(repo_root, top)
        if not os.path.isdir(top_dir):
            continue
        for dirpath, dirs, files in os.walk(top_dir):
            dirs[:] = [d for d in dirs if d not in IGNORED_CACHE_DIRS]
            for f in files:
                if f in IGNORED_OS_FILES or f.endswith((".pyc", ".pyo")):
                    continue
                full = os.path.join(dirpath, f)
                rel = _posix_path(os.path.relpath(full, repo_root))
                if rel in BINARY_PUBLIC_FILES:
                    continue
                out.append(full)
    for f in ROOT_PUBLIC_FILES:
        path = os.path.join(repo_root, f)
        if os.path.isfile(path):
            out.append(path)
    return sorted(out)


def _rel(path: str, repo_root: str = REPO_ROOT) -> str:
    return _posix_path(os.path.relpath(path, repo_root))


class PublicHygieneAndEncodingTest(unittest.TestCase):
    def setUp(self) -> None:
        self.files = _public_files()

    def test_repo_root_footprint(self) -> None:
        self.assertEqual(_root_entries(REPO_ROOT), sorted(EXPECTED_ROOT_ENTRIES))

    def test_root_footprint_allows_archive_without_git_and_rejects_strays(self) -> None:
        with tempfile.TemporaryDirectory(prefix="bottega-archive-root-") as tmp:
            for entry in EXPECTED_ROOT_ENTRIES:
                path = os.path.join(tmp, entry)
                if entry in (".claude-plugin", "assets", "commands", "skill", "tools"):
                    os.makedirs(path)
                else:
                    open(path, "wb").close()
            # GitHub release source archive (no .git) passes identically.
            self.assertEqual(_root_entries(tmp), sorted(EXPECTED_ROOT_ENTRIES))
            # Git checkout (.git present) also passes identically.
            os.makedirs(os.path.join(tmp, ".git"))
            self.assertEqual(_root_entries(tmp), sorted(EXPECTED_ROOT_ENTRIES))
            # Standard .gitignore developer and OS artifacts at repo root are ignored.
            for dir_artifact in ("__pycache__", ".pytest_cache", ".venv"):
                os.makedirs(os.path.join(tmp, dir_artifact))
            for file_artifact in (".env", ".DS_Store", "Thumbs.db"):
                open(os.path.join(tmp, file_artifact), "wb").close()
            self.assertEqual(_root_entries(tmp), sorted(EXPECTED_ROOT_ENTRIES))
            # Unexpected root-level entry is rejected.
            stray = os.path.join(tmp, "unexpected.txt")
            open(stray, "wb").close()
            self.assertNotEqual(_root_entries(tmp), sorted(EXPECTED_ROOT_ENTRIES))
            self.assertIn("unexpected.txt", _root_entries(tmp))
            os.remove(stray)
            # Missing required root entry is rejected.
            os.remove(os.path.join(tmp, "LICENSE"))
            self.assertNotEqual(_root_entries(tmp), sorted(EXPECTED_ROOT_ENTRIES))

    def test_claude_plugin_and_assets_footprint(self) -> None:
        self.assertEqual(_dir_footprint(REPO_ROOT, ".claude-plugin"), sorted(EXPECTED_CLAUDE_PLUGIN_FILES))
        self.assertEqual(_dir_footprint(REPO_ROOT, "assets"), sorted(EXPECTED_ASSETS_FILES))

    def test_commands_and_tools_footprint(self) -> None:
        self.assertEqual(_dir_footprint(REPO_ROOT, "commands"), sorted(EXPECTED_COMMANDS_FILES))
        self.assertEqual(_dir_footprint(REPO_ROOT, "tools"), sorted(EXPECTED_TOOLS_FILES))

    def test_nested_footprints_ignore_os_artifacts_and_catch_strays(self) -> None:
        with tempfile.TemporaryDirectory(prefix="bottega-nested-footprint-") as tmp:
            for subdir in ("commands", "tools", ".claude-plugin", "assets", os.path.join("skill", "bottega")):
                shutil.copytree(
                    os.path.join(REPO_ROOT, subdir),
                    os.path.join(tmp, subdir),
                    ignore=shutil.ignore_patterns("__pycache__", ".pytest_cache"),
                )
            for subdir in ("commands", "tools", ".claude-plugin", "assets", os.path.join("skill", "bottega")):
                for os_file in IGNORED_OS_FILES:
                    with open(os.path.join(tmp, subdir, os_file), "wb") as fh:
                        fh.write(b"\xff\xfeos-metadata")
            self.assertEqual(_dir_footprint(tmp, "commands"), sorted(EXPECTED_COMMANDS_FILES))
            self.assertEqual(_dir_footprint(tmp, "tools"), sorted(EXPECTED_TOOLS_FILES))
            self.assertEqual(_dir_footprint(tmp, ".claude-plugin"), sorted(EXPECTED_CLAUDE_PLUGIN_FILES))
            self.assertEqual(_dir_footprint(tmp, "assets"), sorted(EXPECTED_ASSETS_FILES))
            self.assertEqual(_dir_footprint(tmp, os.path.join("skill", "bottega")), sorted(SKILL_FILES))
            scanned_rels = {_rel(p, tmp) for p in _public_files(tmp)}
            for os_file in IGNORED_OS_FILES:
                self.assertFalse(any(rel.endswith("/" + os_file) for rel in scanned_rels), os_file)

            open(os.path.join(tmp, "commands", "stray.md"), "wb").close()
            open(os.path.join(tmp, "tools", "stray.py"), "wb").close()
            self.assertIn("stray.md", _dir_footprint(tmp, "commands"))
            self.assertIn("stray.py", _dir_footprint(tmp, "tools"))

    def test_stray_files_in_claude_plugin_and_assets_caught(self) -> None:
        with tempfile.TemporaryDirectory(prefix="bottega-stray-assets-") as tmp:
            shutil.copytree(os.path.join(REPO_ROOT, ".claude-plugin"), os.path.join(tmp, ".claude-plugin"))
            shutil.copytree(os.path.join(REPO_ROOT, "assets"), os.path.join(tmp, "assets"))
            self.assertEqual(_dir_footprint(tmp, ".claude-plugin"), sorted(EXPECTED_CLAUDE_PLUGIN_FILES))
            self.assertEqual(_dir_footprint(tmp, "assets"), sorted(EXPECTED_ASSETS_FILES))

            stray_plugin = os.path.join(tmp, ".claude-plugin", "stray.txt")
            stray_asset = os.path.join(tmp, "assets", "sub", "stray.md")
            os.makedirs(os.path.dirname(stray_asset), exist_ok=True)
            with open(stray_plugin, "wb") as fh:
                fh.write(BOM + b"stray plugin note\n")
            with open(stray_asset, "wb") as fh:
                fh.write(b"\xffinvalid-utf8\n")

            self.assertNotEqual(_dir_footprint(tmp, ".claude-plugin"), sorted(EXPECTED_CLAUDE_PLUGIN_FILES))
            self.assertIn("stray.txt", _dir_footprint(tmp, ".claude-plugin"))
            self.assertNotEqual(_dir_footprint(tmp, "assets"), sorted(EXPECTED_ASSETS_FILES))
            self.assertIn("sub/stray.md", _dir_footprint(tmp, "assets"))

            scanned = _public_files(tmp)
            scanned_rels = {_rel(p, tmp) for p in scanned}
            self.assertIn(".claude-plugin/stray.txt", scanned_rels)
            self.assertIn("assets/sub/stray.md", scanned_rels)
            self.assertNotIn(".claude-plugin/icon.png", scanned_rels)
            self.assertTrue(_read_bytes(stray_plugin).startswith(BOM))
            with self.assertRaises(UnicodeDecodeError):
                _read_bytes(stray_asset).decode("utf-8")

    def test_public_file_set_present(self) -> None:
        rels = set(_rel(p) for p in self.files)
        for need in ("skill/bottega/SKILL.md",
                     "skill/bottega/references/roles/blind_critic.md",
                     "skill/bottega/references/roles/role_forger.md",
                     "commands/bottega.md", "commands/btg.md", "tools/install.ps1", "tools/install.sh",
                     "tools/test_tools.py", ".claude-plugin/plugin.json",
                     ".claude-plugin/marketplace.json", "assets/architecture.svg") + ROOT_PUBLIC_FILES:
            self.assertIn(need, rels)

    def test_forbidden_strings(self) -> None:
        for path in self.files:
            text = _read(path)
            for label, rx in FORBIDDEN_REGEXES:
                self.assertIsNone(rx.search(text), "{} matches forbidden hygiene rule {}".format(_rel(path), label))

    def test_forbidden_regex_guards_behavior(self) -> None:
        # Synthetic positive samples built via concatenation so this file stays clean.
        positives = (
            ("windows_local_path", "C" + ":\\" + "Users\\alice\\repo"),
            ("windows_local_path", "D" + ":/" + "Projects/demo"),
            ("posix_home_path", "/" + "Users" + "/alice/work"),
            ("posix_home_path", "/" + "home" + "/bob/.claude"),
            ("msys_local_path", "/" + "c" + "/" + "Users" + "/alice/repo"),
            ("msys_local_path", "/" + "d" + "/" + "projects" + "/demo"),
            ("raw_email", "alice" + "@" + "example.com"),
            ("harness_scratch_artifact", "_" + "claude" + "_brief.txt"),
            ("harness_scratch_artifact", "_" + "claude" + "_out.json"),
            ("harness_scratch_artifact", "_" + "agent" + "_task.jsonl"),
            ("harness_scratch_artifact", "_" + "claude" + "_release-0.3.md"),
        )
        by_label = dict(FORBIDDEN_REGEXES)
        for label, sample in positives:
            with self.subTest(positive=label, sample=sample):
                self.assertIsNotNone(by_label[label].search(sample))
        negatives = (
            r"C:\Program Files\Git\bin\bash.exe",
            EXPECTED_REPO_URL,
            "https://example.com/users/alice/profile",
            "https://example.com/?p=/users/alice/profile",
            "https://example.org//users/alice/profile",
            "https://example.com/c/users/alice",
            "~/projects/bottega",
        )
        for sample in negatives:
            with self.subTest(negative=sample):
                for label, rx in FORBIDDEN_REGEXES:
                    self.assertIsNone(rx.search(sample), "{} falsely matched {!r}".format(label, sample))

    def test_core_independence(self) -> None:
        for path in self.files:
            if not _rel(path).startswith(("skill/", "commands/")):
                continue
            lowered = _read(path).lower()
            for token in CORE_FORBIDDEN:
                self.assertNotIn(token, lowered, "{} references a sibling project".format(_rel(path)))

    def test_english_first_purity(self) -> None:
        self.assertIsNotNone(HANGUL_RE.search(chr(0xFFA1)), "HANGUL_RE must detect Halfwidth Hangul (U+FFA1)")
        for path in self.files:
            if _rel(path).startswith(("skill/", "commands/", "tools/", ".claude-plugin/", "assets/")):
                self.assertIsNone(HANGUL_RE.search(_read(path)), "{} contains Hangul".format(_rel(path)))

    def test_architecture_svg_valid(self) -> None:
        self.assertTrue(os.path.isfile(ARCHITECTURE_SVG), "assets/architecture.svg is missing")
        raw = _read(ARCHITECTURE_SVG)
        self.assertIsNone(HANGUL_RE.search(raw), "assets/architecture.svg contains Hangul")
        self.assertIn("v" + EXPECTED_VERSION, raw, "assets/architecture.svg version drifted from EXPECTED_VERSION")
        root = ET.fromstring(raw)
        self.assertEqual(root.tag, SVG_NS + "svg")
        title = root.find(SVG_NS + "title")
        desc = root.find(SVG_NS + "desc")
        self.assertIsNotNone(title, "assets/architecture.svg must include a <title> element")
        self.assertIsNotNone(desc, "assets/architecture.svg must include a <desc> element")
        self.assertTrue("".join(title.itertext()).strip(), "assets/architecture.svg <title> must be non-empty")
        self.assertTrue("".join(desc.itertext()).strip(), "assets/architecture.svg <desc> must be non-empty")

    def test_plugin_icon_valid_png(self) -> None:
        self.assertTrue(os.path.isfile(PLUGIN_ICON), ".claude-plugin/icon.png is missing")
        raw = _read_bytes(PLUGIN_ICON)
        self.assertTrue(raw.startswith(PNG_SIGNATURE), ".claude-plugin/icon.png lacks valid PNG signature")
        self.assertGreaterEqual(len(raw), 45, ".claude-plugin/icon.png is truncated")
        ihdr_len = struct.unpack(">I", raw[8:12])[0]
        self.assertEqual(ihdr_len, 13, ".claude-plugin/icon.png invalid IHDR chunk length")
        self.assertEqual(raw[12:16], b"IHDR", ".claude-plugin/icon.png missing IHDR chunk")
        width, height = struct.unpack(">II", raw[16:24])
        self.assertGreater(width, 0, ".claude-plugin/icon.png width must be positive")
        self.assertGreater(height, 0, ".claude-plugin/icon.png height must be positive")
        self.assertTrue(raw.endswith(b"\x00\x00\x00\x00IEND\xaeB\x60\x82"), ".claude-plugin/icon.png missing valid IEND chunk")

    def test_readme_hangul_only_in_ko_link_text(self) -> None:
        text = _read(os.path.join(REPO_ROOT, "README.md"))
        stripped = re.sub(r"\[[^\]]*\]\(\./README\.ko\.md\)", "", text)
        stripped = re.sub(r'<a\s+href="\./README\.ko\.md">[^<]*</a>', "", stripped)
        self.assertIsNone(HANGUL_RE.search(stripped), "README.md has Hangul outside the README.ko.md link")

    def test_readmes_cross_link(self) -> None:
        en = _read(os.path.join(REPO_ROOT, "README.md"))
        ko = _read(os.path.join(REPO_ROOT, "README.ko.md"))
        self.assertTrue("(./README.ko.md)" in en or 'href="./README.ko.md"' in en)
        self.assertTrue("(./README.md)" in ko or 'href="./README.md"' in ko)
        self.assertIn("./assets/architecture.svg", en, "README.md must link ./assets/architecture.svg")
        self.assertIn("./assets/architecture.svg", ko, "README.ko.md must link ./assets/architecture.svg")
        self.assertTrue(os.path.isfile(ARCHITECTURE_SVG))

    def test_readmes_link_all_siblings(self) -> None:
        for readme_name in ("README.md", "README.ko.md"):
            text = _read(os.path.join(REPO_ROOT, readme_name))
            for sibling in SIBLING_REPOS:
                url = "https://github.com/Excelsus4/" + sibling
                rx = re.compile(r"(?<![A-Za-z0-9_./-])" + re.escape(url) + r"(?![A-Za-z0-9_./-])")
                self.assertIsNotNone(rx.search(text), "{} missing link to sibling repo {}".format(readme_name, url))

    def test_no_bom(self) -> None:
        for path in self.files:
            self.assertFalse(_read_bytes(path).startswith(BOM), "{} has a UTF-8 BOM".format(_rel(path)))

    def test_all_utf8(self) -> None:
        for path in self.files:
            _read_bytes(path).decode("utf-8")

    def test_install_sh_lf_only(self) -> None:
        self.assertNotIn(b"\r", _read_bytes(INSTALL_SH))
        self.assertIn("*.sh text eol=lf", _read(os.path.join(REPO_ROOT, ".gitattributes")))

    def test_license(self) -> None:
        text = _read(os.path.join(REPO_ROOT, "LICENSE"))
        self.assertIn("MIT", text)
        self.assertIn("Copyright (c) 2026 Excelsus4", text)


# ---------------------------------------------------------------------------
# 5. installer and plugin metadata parity
# ---------------------------------------------------------------------------
def _static_ps1_metadata() -> Dict:
    text = _read(INSTALL_PS1)
    sq = r"'((?:[^']|'')*)'"

    def var(name: str) -> str:
        m = re.search(r"^\$" + name + r"\s*=\s*" + sq + r"\s*$", text, re.M)
        assert m, "could not locate ${} in install.ps1".format(name)
        return m.group(1).replace("''", "'")

    block = re.search(r"^\$SuggestedPrompts\s*=\s*@\((.*?)^\)", text, re.M | re.S)
    assert block, "could not locate $SuggestedPrompts in install.ps1"
    return {"name": var("SkillName"), "displayName": var("DisplayName"), "version": var("PluginVersion"),
            "description": var("PluginDescription"),
            "suggestedPrompts": [p.replace("''", "'") for p in re.findall(sq, block.group(1))]}


def _static_sh_metadata() -> Dict:
    text = _read(INSTALL_SH)

    def var(name: str) -> str:
        m = re.search(r'^' + name + r'="([^"$`\\]*)"\s*$', text, re.M)
        assert m, "could not locate {} in install.sh".format(name)
        return m.group(1)

    return {"name": var("SKILL_NAME"), "displayName": var("DISPLAY_NAME"), "version": var("PLUGIN_VERSION"),
            "description": var("PLUGIN_DESCRIPTION"),
            "suggestedPrompts": [var("PROMPT_{}".format(i)) for i in (1, 2, 3)]}


def _load_manifest(test: unittest.TestCase, home: str) -> Dict:
    raw = _read_bytes(os.path.join(home, ".gemini", "config", "plugins", "bottega", "plugin.json"))
    test.assertFalse(raw.startswith(BOM), "plugin.json must be UTF-8 without BOM")
    data = json.loads(raw.decode("utf-8"))
    test.assertEqual(list(data), list(PLUGIN_FIELDS))
    return data


class InstallerMetadataParityTest(TempDirCase):
    def assertCleanMetadata(self, meta: Dict, label: str) -> None:
        self.assertEqual(meta["name"], "bottega", label)
        self.assertEqual(meta["displayName"], "Bottega", label)
        self.assertEqual(meta["version"], EXPECTED_VERSION, label)
        self.assertEqual(meta["description"], EXPECTED_DESCRIPTION, label)
        self.assertEqual(meta["suggestedPrompts"], EXPECTED_PROMPTS, label)
        self.assertLessEqual(len(meta["description"]), 140, label)
        for text in [meta[k] for k in PLUGIN_FIELDS[:4]] + list(meta["suggestedPrompts"]):
            self.assertTrue(text.isascii(), "{}: non-ASCII in {!r}".format(label, text))
            for ch in ("'", '"', "$", "`"):
                self.assertNotIn(ch, text, "{}: {!r} in {!r}".format(label, ch, text))

    def test_static_parity(self) -> None:
        ps1, sh = _static_ps1_metadata(), _static_sh_metadata()
        self.assertCleanMetadata(ps1, "install.ps1")
        self.assertCleanMetadata(sh, "install.sh")
        self.assertEqual(json.dumps(ps1).encode("utf-8"), json.dumps(sh).encode("utf-8"))

    def test_claude_plugin_manifests_match(self) -> None:
        installer = _static_ps1_metadata()
        for path in (PLUGIN_JSON, MARKETPLACE_JSON):
            self.assertFalse(_read_bytes(path).startswith(BOM), path)
        plugin = json.loads(_read(PLUGIN_JSON))
        self.assertEqual(plugin["skills"], "./skill")
        self.assertEqual(plugin["commands"], "./commands")
        market = json.loads(_read(MARKETPLACE_JSON))
        self.assertEqual(market["name"], "excelsus4-bottega")
        self.assertTrue(isinstance(market.get("$schema"), str) and market["$schema"].strip(),
                        "marketplace.json must have a non-empty $schema")
        self.assertEqual(market["owner"]["url"], EXPECTED_AUTHOR_URL, "marketplace.json owner.url")
        self.assertEqual(len(market["plugins"]), 1)
        self.assertEqual(market["plugins"][0]["source"], "./")
        repo_real = os.path.realpath(REPO_ROOT)
        for label, rel_dir in (
            ("marketplace.json plugins[0].source", market["plugins"][0]["source"]),
            ("plugin.json skills", plugin["skills"]),
            ("plugin.json commands", plugin["commands"]),
        ):
            resolved = os.path.realpath(os.path.join(REPO_ROOT, rel_dir))
            self.assertTrue(os.path.isdir(resolved), "{} directory does not exist: {}".format(label, rel_dir))
            self.assertEqual(os.path.commonpath([repo_real, resolved]), repo_real,
                             "{} escapes REPO_ROOT: {}".format(label, rel_dir))
        for label, entry in (("plugin.json", plugin), ("marketplace.json", market["plugins"][0])):
            for key in ("name", "version", "description"):
                self.assertEqual(entry[key], installer[key], "{}: {} drifted from installers".format(label, key))
            self.assertEqual(entry["license"], "MIT", label)
            self.assertEqual(entry["homepage"], EXPECTED_REPO_URL, label)
            self.assertEqual(entry["repository"], EXPECTED_REPO_URL, label)
            self.assertEqual(entry["author"]["url"], EXPECTED_AUTHOR_URL, label)

    def test_unwrap_handles_powershell_hard_wrapping(self) -> None:
        samples = (
            ("SKILL.md not found", "install.ps1 : skill\\bottega\\SKILL.md not\r\n found or incomplete"),
            ("verifier.md", "(missing references\\roles\\verifier.\r\nmd). Pass -Source"),
            ("btg.md", "(missing commands\\btg.\r\nmd). Pass -Source"),
            ("LICENSE", "(missing LIC\r\nENSE). Pass -Source"),
            ("incompatible legacy layout", "(missing incompatible legacy\r\n layout (references\\master_templates.md))."),
        )
        for needle, wrapped in samples:
            with self.subTest(needle=needle):
                self.assertNotIn(needle, wrapped)
                self.assertIn(needle, _unwrap(wrapped))

    def test_runtime_parity(self) -> None:
        results = {}
        ps = _powershell()
        if ps:
            home = os.path.join(self.tmp, "ps_home")
            proc = _run([ps, "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", INSTALL_PS1,
                         "-HomeDir", home, "-Target", "agy"])
            self.assertEqual(proc.returncode, 0, _out(proc))
            results["install.ps1"] = _load_manifest(self, home)
        bash = _posix_bash()
        if bash:
            proc = _run([bash, _posix_path(INSTALL_SH), "--home", "sh_home", "--target", "agy"], cwd=self.tmp)
            self.assertEqual(proc.returncode, 0, _out(proc))
            results["install.sh"] = _load_manifest(self, os.path.join(self.tmp, "sh_home"))
        if not results:
            self.skipTest("neither PowerShell nor POSIX bash available")
        expected = json.dumps(_static_ps1_metadata()).encode("utf-8")
        for label, meta in results.items():
            self.assertCleanMetadata(meta, label)
            self.assertEqual(json.dumps(meta).encode("utf-8"), expected, label)


# ---------------------------------------------------------------------------
# 6. installer behavior (PowerShell and POSIX bash)
# ---------------------------------------------------------------------------
PS_FLAGS = {"--target": "-Target", "--agy-mode": "-AgyMode", "--dry-run": "-DryRun",
            "--source": "-Source", "--home": "-HomeDir"}


def _link_dir(link_path: str, target_path: str) -> None:
    """Create a directory junction on Windows (no elevation needed) or symlink on POSIX."""
    if IS_WINDOWS:
        proc = subprocess.run(["cmd", "/c", "mklink", "/J", link_path, target_path],
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        if proc.returncode != 0:
            raise OSError("mklink /J failed: " + _out(proc))
    else:
        os.symlink(target_path, link_path, target_is_directory=True)


def _unlink_dir_link(link_path: str) -> None:
    """Remove a directory junction/symlink without touching its target contents."""
    if not os.path.lexists(link_path):
        return
    if IS_WINDOWS:
        os.rmdir(link_path)
    else:
        os.unlink(link_path)


class _InstallerBehaviorBase:
    """Shared behavior mixin (not collected on its own); subclasses provide the shell runner."""

    def runner_available(self) -> bool:
        raise NotImplementedError

    def build_cmd(self, args: List[str]) -> List[str]:
        raise NotImplementedError

    def setUp(self) -> None:
        super().setUp()  # type: ignore[misc]
        if not self.runner_available():
            self.skipTest("shell not available")
        self.home = os.path.join(self.tmp, "home")

    def install(self, *args: str, home: Optional[str] = None,
                cwd: Optional[str] = None,
                extra_env: Optional[Dict[str, str]] = None) -> subprocess.CompletedProcess:
        return _run(self.build_cmd(["--home", home or self.home] + list(args)),
                    cwd=cwd or self.tmp, extra_env=extra_env)

    def p(self, *parts: str) -> str:
        return os.path.join(self.home, *parts)

    def listing(self, root: Optional[str] = None) -> List[str]:
        root = root or self.home
        found = []
        for dirpath, _dirs, files in os.walk(root):
            for f in files:
                found.append(_posix_path(os.path.relpath(os.path.join(dirpath, f), root)))
        return sorted(found)

    def assertSkillAt(self, dest: str) -> None:
        self.assertEqual(self.listing(dest), sorted(INSTALLED_SKILL_FILES), dest)
        self.assertEqual(_read_bytes(os.path.join(dest, "LICENSE")), _read_bytes(LICENSE_PATH), dest)

    def assertOk(self, proc: subprocess.CompletedProcess) -> str:
        out = _out(proc)
        self.assertEqual(proc.returncode, 0, out)
        return out

    def assertFail(self, proc: subprocess.CompletedProcess, expected: str,
                   *, case_insensitive: bool = False) -> str:
        out = _out(proc)
        self.assertNotEqual(proc.returncode, 0, out)
        unwrapped = _unwrap(out)
        if case_insensitive:
            self.assertIn(expected.lower(), unwrapped.lower(), out)
        else:
            self.assertIn(expected, unwrapped, out)
        return out

    def test_dry_run_writes_nothing(self) -> None:
        out = self.assertOk(self.install("--target", "all", "--dry-run"))
        self.assertFalse(os.path.exists(self.home))
        for frag in ("skills", "plugin.json", "suggestedPrompts", "Dry run complete"):
            self.assertIn(frag, out)

    def test_dry_run_existing_agy_plugin_logs_replace(self) -> None:
        plugin_root = self.p(".gemini", "config", "plugins", "bottega")
        sentinel = self.plant_sentinel(plugin_root)
        out = self.assertOk(self.install("--target", "agy", "--dry-run"))
        self.assertIn("would replace existing", out)
        self.assertIn("Dry run complete", out)
        self.assertTrue(os.path.isfile(sentinel))

    def test_install_all(self) -> None:
        out = self.assertOk(self.install("--target", "all"))
        self.assertSkillAt(self.p(".claude", "skills", "bottega"))
        self.assertEqual(sorted(os.listdir(self.p(".claude", "commands"))), sorted(COMMAND_FILES))
        for name in COMMAND_FILES:
            self.assertEqual(_read_bytes(self.p(".claude", "commands", name)),
                             _read_bytes(os.path.join(COMMANDS_DIR, name)))
        self.assertSkillAt(self.p(".codex", "skills", "bottega"))
        plugin_root = self.p(".gemini", "config", "plugins", "bottega")
        self.assertSkillAt(os.path.join(plugin_root, "skills", "bottega"))
        self.assertEqual(sorted(os.listdir(plugin_root)), ["plugin.json", "skills"])
        self.assertFalse(os.path.exists(self.p(".gemini", "config", "skills")))
        manifest = _load_manifest(self, self.home)
        self.assertEqual(manifest["description"], EXPECTED_DESCRIPTION)
        self.assertEqual(manifest["suggestedPrompts"], EXPECTED_PROMPTS)
        self.assertEqual(_read_bytes(self.p(".claude", "skills", "bottega", "SKILL.md")), _read_bytes(SKILL_MD))
        self.assertEqual(_read_bytes(self.p(".codex", "skills", "bottega", "references", "roles", "blind_critic.md")),
                         _read_bytes(os.path.join(ROLES_DIR, "blind_critic.md")))
        self.assertIn("/bottega", out)
        self.assertIn("/btg", out)

    def test_codex_only_completion_message(self) -> None:
        out = self.assertOk(self.install("--target", "codex"))
        self.assertSkillAt(self.p(".codex", "skills", "bottega"))
        last_line = out.strip().splitlines()[-1]
        self.assertNotIn("run /bottega", out)
        self.assertNotIn("/bottega", last_line)
        self.assertNotIn("/btg", last_line)
        self.assertIn("Codex CLI", last_line)
        self.assertIn("bottega", last_line)

    def test_only_product_command_files_copied(self) -> None:
        src = self.make_checkout(os.path.join(self.tmp, "extra-cmd-src"))
        with open(os.path.join(src, "commands", "extra.md"), "w", encoding="utf-8") as fh:
            fh.write("---\ndescription: extra\n---\nnot a product command\n")
        self.assertOk(self.install("--target", "claude", "--source", src))
        self.assertEqual(sorted(os.listdir(self.p(".claude", "commands"))), sorted(COMMAND_FILES))
        self.assertFalse(os.path.exists(self.p(".claude", "commands", "extra.md")))

    def test_agy_skill_mode(self) -> None:
        self.assertOk(self.install("--target", "agy", "--agy-mode", "skill"))
        self.assertSkillAt(self.p(".gemini", "config", "skills", "bottega"))
        self.assertFalse(os.path.exists(self.p(".gemini", "config", "plugins")))

    def test_plugin_over_skill_warns_without_deleting(self) -> None:
        existing = self.p(".gemini", "config", "skills", "bottega")
        os.makedirs(existing)
        with open(os.path.join(existing, "keep.txt"), "w", encoding="utf-8") as fh:
            fh.write("keep")
        out = self.assertOk(self.install("--target", "agy", "--agy-mode", "plugin"))
        self.assertIn("warning: skill-mode install also exists", out)
        self.assertTrue(os.path.isfile(os.path.join(existing, "keep.txt")))
        self.assertSkillAt(self.p(".gemini", "config", "plugins", "bottega", "skills", "bottega"))

    def test_skill_over_plugin_warns_without_deleting(self) -> None:
        self.assertOk(self.install("--target", "agy", "--agy-mode", "plugin"))
        out = self.assertOk(self.install("--target", "agy", "--agy-mode", "skill"))
        self.assertIn("warning: plugin-mode install also exists", out)
        self.assertTrue(os.path.isfile(self.p(".gemini", "config", "plugins", "bottega", "plugin.json")))
        self.assertSkillAt(self.p(".gemini", "config", "skills", "bottega"))

    def test_no_warning_without_opposite_mode(self) -> None:
        out = self.assertOk(self.install("--target", "agy"))
        self.assertNotIn("warning", out)

    def test_reinstall_removes_stale_files(self) -> None:
        self.assertOk(self.install("--target", "all"))
        stale = [self.p(".claude", "skills", "bottega", "stale.txt"),
                 self.p(".codex", "skills", "bottega", "references", "stale.md"),
                 self.p(".gemini", "config", "plugins", "bottega", "stale.json")]
        for path in stale:
            with open(path, "w", encoding="utf-8") as fh:
                fh.write("old")
        self.assertOk(self.install("--target", "all"))
        for path in stale:
            self.assertFalse(os.path.exists(path), path)
        self.assertSkillAt(self.p(".codex", "skills", "bottega"))

    def test_auto_detects_existing_dirs(self) -> None:
        os.makedirs(self.p(".codex"))
        os.makedirs(self.p(".gemini"))
        self.assertOk(self.install("--target", "auto"))
        self.assertSkillAt(self.p(".codex", "skills", "bottega"))
        self.assertTrue(os.path.isfile(self.p(".gemini", "config", "plugins", "bottega", "plugin.json")))
        self.assertFalse(os.path.exists(self.p(".claude")))

    def test_auto_falls_back_to_claude(self) -> None:
        os.makedirs(self.home)
        out = self.assertOk(self.install())
        self.assertIn("defaulting to claude", out)
        self.assertSkillAt(self.p(".claude", "skills", "bottega"))
        self.assertFalse(os.path.exists(self.p(".codex")))
        self.assertFalse(os.path.exists(self.p(".gemini")))

    def test_bad_source_fails_cleanly(self) -> None:
        empty = os.path.join(self.tmp, "empty-src")
        os.makedirs(empty)
        self.assertFail(self.install("--target", "all", "--source", empty), "SKILL.md not found")
        self.assertFalse(os.path.exists(self.home))

    def make_checkout(self, root: str, omit_rel: Optional[str] = None,
                      omit_command: Optional[str] = None,
                      with_license: bool = True) -> str:
        """Copy a (possibly incomplete) Bottega checkout to `root`; returns `root`."""
        shutil.copytree(os.path.join(REPO_ROOT, "skill"), os.path.join(root, "skill"),
                        ignore=shutil.ignore_patterns("__pycache__"))
        shutil.copytree(COMMANDS_DIR, os.path.join(root, "commands"))
        if with_license:
            shutil.copy2(LICENSE_PATH, os.path.join(root, "LICENSE"))
        if omit_rel:
            os.remove(os.path.join(root, "skill", "bottega", *omit_rel.split("/")))
        if omit_command:
            os.remove(os.path.join(root, "commands", omit_command))
        return root

    def plant_sentinel(self, dest: str) -> str:
        os.makedirs(dest, exist_ok=True)
        sentinel = os.path.join(dest, "keep.txt")
        with open(sentinel, "w", encoding="utf-8") as fh:
            fh.write("keep")
        return sentinel

    def test_incomplete_source_fails_without_deleting_destination(self) -> None:
        src = self.make_checkout(os.path.join(self.tmp, "partial src"), omit_rel="SKILL.md")
        sentinels = [self.plant_sentinel(self.p(".claude", "skills", "bottega")),
                     self.plant_sentinel(self.p(".codex", "skills", "bottega")),
                     self.plant_sentinel(self.p(".gemini", "config", "plugins", "bottega"))]
        self.assertFail(self.install("--target", "all", "--source", src), "SKILL.md not found")
        for sentinel in sentinels:
            self.assertTrue(os.path.isfile(sentinel), "incomplete source deleted {}".format(sentinel))
        self.assertFalse(os.path.exists(self.p(".claude", "commands")))

    def test_missing_role_card_fails_without_deleting_destination(self) -> None:
        src = self.make_checkout(os.path.join(self.tmp, "missing role src"),
                                 omit_rel="references/roles/verifier.md")
        sentinels = [self.plant_sentinel(self.p(".claude", "skills", "bottega")),
                     self.plant_sentinel(self.p(".codex", "skills", "bottega")),
                     self.plant_sentinel(self.p(".gemini", "config", "plugins", "bottega"))]
        self.assertFail(self.install("--target", "all", "--source", src), "verifier.md")
        for sentinel in sentinels:
            self.assertTrue(os.path.isfile(sentinel), "missing role card deleted {}".format(sentinel))
        self.assertFalse(os.path.exists(self.p(".claude", "commands")))

    def test_source_overlapping_destination_refuses_to_delete(self) -> None:
        dest = self.p(".codex", "skills", "bottega")
        for label, src in (("source is destination", dest),
                           ("source inside destination", os.path.join(dest, "checkout"))):
            with self.subTest(case=label):
                _rmtree(self.home)
                self.make_checkout(src)
                sentinel = self.plant_sentinel(dest)
                self.assertFail(self.install("--target", "codex", "--source", src), "overlapping source checkout")
                self.assertTrue(os.path.isfile(sentinel), label)
                self.assertTrue(os.path.isfile(os.path.join(src, "skill", "bottega", "SKILL.md")), label)
                self.assertTrue(os.path.isfile(os.path.join(src, "skill", "bottega", "references",
                                                            "roles", "blind_critic.md")), label)
                self.assertTrue(os.path.isfile(os.path.join(src, "commands", "btg.md")), label)

    def test_destination_parent_link_overlapping_source_refuses_to_delete(self) -> None:
        src = self.make_checkout(os.path.join(self.tmp, "linked src"))
        os.makedirs(self.p(".codex"), exist_ok=True)
        link_parent = self.p(".codex", "skills")
        _link_dir(link_parent, os.path.join(src, "skill"))
        self.addCleanup(_unlink_dir_link, link_parent)

        # Target `all` must also fail upfront BEFORE touching `.claude` or `.gemini`.
        for target in ("codex", "all"):
            with self.subTest(target=target):
                self.assertFail(self.install("--target", target, "--source", src), "overlapping source checkout")
                self.assertTrue(os.path.isfile(os.path.join(src, "skill", "bottega", "SKILL.md")))
                self.assertEqual(_read_bytes(os.path.join(src, "skill", "bottega", "SKILL.md")),
                                 _read_bytes(SKILL_MD))
                self.assertFalse(os.path.exists(self.p(".claude")))
                self.assertFalse(os.path.exists(self.p(".gemini")))

    def test_upfront_validation_prevents_partial_install_on_command_dir_conflict(self) -> None:
        os.makedirs(self.p(".claude", "commands", "bottega.md"), exist_ok=True)
        self.assertFail(self.install("--target", "all"), "overwrite directory", case_insensitive=True)
        self.assertFalse(os.path.exists(self.p(".claude", "skills", "bottega")))
        self.assertFalse(os.path.exists(self.p(".codex")))
        self.assertFalse(os.path.exists(self.p(".gemini")))

    def test_regular_file_at_skill_or_plugin_dest_refused_upfront(self) -> None:
        cases = (
            ("claude skill", (".claude", "skills", "bottega"), ["--target", "all"], (".codex", ".gemini")),
            ("codex skill", (".codex", "skills", "bottega"), ["--target", "all"], (".claude", ".gemini")),
            ("agy plugin", (".gemini", "config", "plugins", "bottega"), ["--target", "all"], (".claude", ".codex")),
            ("agy skill", (".gemini", "config", "skills", "bottega"),
             ["--target", "all", "--agy-mode", "skill"], (".claude", ".codex")),
        )
        for label, rel_parts, args, untouched_roots in cases:
            with self.subTest(case=label):
                _rmtree(self.home)
                conflict = self.p(*rel_parts)
                os.makedirs(os.path.dirname(conflict), exist_ok=True)
                body = "precious user file ({})\n".format(label)
                with open(conflict, "w", encoding="utf-8") as fh:
                    fh.write(body)
                self.assertFail(self.install(*args), "refusing to overwrite non-directory path:",
                                case_insensitive=True)
                self.assertTrue(os.path.isfile(conflict), label)
                self.assertEqual(_read(conflict), body, label)
                for other_root in untouched_roots:
                    self.assertFalse(os.path.exists(self.p(other_root)),
                                     "{} mutated {}".format(label, other_root))
                self.assertFalse(os.path.exists(self.p(".claude", "commands")), label)

    def test_empty_required_source_file_fails_without_mutating_destinations(self) -> None:
        cases = (
            ("empty role card", ("skill", "bottega", "references", "roles", "verifier.md"), "verifier.md"),
            ("empty command", ("commands", "btg.md"), "btg.md"),
            ("empty license", ("LICENSE",), "LICENSE"),
        )
        for label, rel_parts, expected_token in cases:
            with self.subTest(case=label):
                _rmtree(self.home)
                src = self.make_checkout(os.path.join(self.tmp, "empty-" + label.replace(" ", "-")))
                open(os.path.join(src, *rel_parts), "wb").close()
                sentinels = [self.plant_sentinel(self.p(".claude", "skills", "bottega")),
                             self.plant_sentinel(self.p(".codex", "skills", "bottega")),
                             self.plant_sentinel(self.p(".gemini", "config", "plugins", "bottega"))]
                self.assertFail(self.install("--target", "all", "--source", src), expected_token)
                for sentinel in sentinels:
                    self.assertTrue(os.path.isfile(sentinel), "{} mutated {}".format(label, sentinel))
                self.assertFalse(os.path.exists(self.p(".claude", "commands")), label)

    def test_relative_home_resolves_against_cwd(self) -> None:
        self.assertOk(self.install("--target", "all", home="rel home"))
        self.home = os.path.join(self.tmp, "rel home")
        self.assertSkillAt(self.p(".claude", "skills", "bottega"))
        self.assertSkillAt(self.p(".codex", "skills", "bottega"))
        self.assertTrue(os.path.isfile(self.p(".gemini", "config", "plugins", "bottega", "plugin.json")))

    def test_missing_btg_command_fails_upfront_without_touching_destinations(self) -> None:
        src = self.make_checkout(os.path.join(self.tmp, "missing-btg-src"), omit_command="btg.md")
        sentinels = [self.plant_sentinel(self.p(".claude", "skills", "bottega")),
                     self.plant_sentinel(self.p(".codex", "skills", "bottega")),
                     self.plant_sentinel(self.p(".gemini", "config", "plugins", "bottega"))]
        self.assertFail(self.install("--target", "all", "--source", src), "btg.md")
        for sentinel in sentinels:
            self.assertTrue(os.path.isfile(sentinel), "missing btg.md mutated {}".format(sentinel))
        self.assertFalse(os.path.exists(self.p(".claude", "commands")))

    def test_missing_license_fails_upfront_without_touching_destinations(self) -> None:
        src = self.make_checkout(os.path.join(self.tmp, "missing-license-src"), with_license=False)
        sentinels = [self.plant_sentinel(self.p(".claude", "skills", "bottega")),
                     self.plant_sentinel(self.p(".codex", "skills", "bottega")),
                     self.plant_sentinel(self.p(".gemini", "config", "plugins", "bottega"))]
        self.assertFail(self.install("--target", "all", "--source", src), "LICENSE")
        for sentinel in sentinels:
            self.assertTrue(os.path.isfile(sentinel), "missing LICENSE mutated {}".format(sentinel))
        self.assertFalse(os.path.exists(self.p(".claude", "commands")))

    def test_legacy_v02_source_layout_refused_upfront(self) -> None:
        src = self.make_checkout(os.path.join(self.tmp, "legacy-v02-src"))
        with open(os.path.join(src, "skill", "bottega", "references", "master_templates.md"),
                  "w", encoding="utf-8") as fh:
            fh.write("# legacy v0.2 templates\n")
        sentinels = [self.plant_sentinel(self.p(".claude", "skills", "bottega")),
                     self.plant_sentinel(self.p(".codex", "skills", "bottega")),
                     self.plant_sentinel(self.p(".gemini", "config", "plugins", "bottega"))]
        self.assertFail(self.install("--target", "all", "--source", src), "incompatible legacy layout")
        for sentinel in sentinels:
            self.assertTrue(os.path.isfile(sentinel), "legacy source mutated {}".format(sentinel))
        self.assertFalse(os.path.exists(self.p(".claude", "commands")))

    def test_stray_file_in_skill_dir_is_not_copied(self) -> None:
        src = self.make_checkout(os.path.join(self.tmp, "stray-skill-src"))
        stray_role = os.path.join(src, "skill", "bottega", "references", "roles", "stray_temp.md")
        stray_top = os.path.join(src, "skill", "bottega", "stray_scratch.txt")
        with open(stray_role, "w", encoding="utf-8") as fh:
            fh.write("# stray temporary role\n")
        with open(stray_top, "w", encoding="utf-8") as fh:
            fh.write("stray scratch\n")
        self.assertOk(self.install("--target", "all", "--source", src))
        for dest in (self.p(".claude", "skills", "bottega"),
                     self.p(".codex", "skills", "bottega"),
                     self.p(".gemini", "config", "plugins", "bottega", "skills", "bottega")):
            self.assertSkillAt(dest)
            self.assertFalse(os.path.exists(os.path.join(dest, "references", "roles", "stray_temp.md")), dest)
            self.assertFalse(os.path.exists(os.path.join(dest, "stray_scratch.txt")), dest)

    def test_unrelated_command_file_refused_upfront(self) -> None:
        cmd_dir = self.p(".claude", "commands")
        os.makedirs(cmd_dir, exist_ok=True)
        foreign = os.path.join(cmd_dir, "btg.md")
        foreign_body = "---\ndescription: My unrelated custom shortcut\n---\nRun something else.\n"
        with open(foreign, "w", encoding="utf-8") as fh:
            fh.write(foreign_body)
        self.assertFail(self.install("--target", "all"), "Refusing to overwrite unrelated command file:")
        self.assertEqual(_read(foreign), foreign_body)
        self.assertFalse(os.path.exists(self.p(".claude", "commands", "bottega.md")))
        self.assertFalse(os.path.exists(self.p(".claude", "skills", "bottega")))
        self.assertFalse(os.path.exists(self.p(".codex")))
        self.assertFalse(os.path.exists(self.p(".gemini")))

        # Replacing an existing Bottega command file (case-insensitive mention) remains allowed.
        with open(foreign, "w", encoding="utf-8") as fh:
            fh.write("---\ndescription: Old BOTTEGA alias\n---\nOld alias.\n")
        self.assertOk(self.install("--target", "claude"))
        self.assertEqual(_read_bytes(foreign), _read_bytes(os.path.join(COMMANDS_DIR, "btg.md")))

    def test_home_with_spaces_and_non_ascii(self) -> None:
        home = os.path.join(self.tmp, "my home dir " + chr(0xE9) + "t" + chr(0xE9))
        os.makedirs(home)
        self.assertOk(self.install("--target", "all", home=home))
        self.assertEqual(self.listing(os.path.join(home, ".claude", "skills", "bottega")),
                         sorted(INSTALLED_SKILL_FILES))
        self.assertTrue(os.path.isfile(os.path.join(home, ".claude", "commands", "btg.md")))
        self.assertTrue(os.path.isfile(os.path.join(home, ".gemini", "config", "plugins", "bottega", "plugin.json")))
        self.assertTrue(os.path.isfile(os.path.join(home, ".codex", "skills", "bottega", "SKILL.md")))
        self.assertTrue(os.path.isfile(os.path.join(home, ".codex", "skills", "bottega", "LICENSE")))

    def test_read_only_source_reinstall(self) -> None:
        src = self.make_checkout(os.path.join(self.tmp, "ro src"))
        self.make_read_only(src)
        for attempt in (1, 2, 3):
            proc = self.install("--target", "all", "--source", src)
            self.assertEqual(proc.returncode, 0, "install #{} failed:\n{}".format(attempt, _out(proc)))
        for path in (self.p(".claude", "skills", "bottega", "SKILL.md"),
                     self.p(".claude", "skills", "bottega", "LICENSE"),
                     self.p(".claude", "skills", "bottega", "references", "roles", "blind_critic.md"),
                     self.p(".claude", "commands", "btg.md"),
                     self.p(".codex", "skills", "bottega", "SKILL.md"),
                     self.p(".codex", "skills", "bottega", "LICENSE")):
            self.assertTrue(os.access(path, os.W_OK), path)

    def make_read_only(self, root: str) -> None:
        for dirpath, _dirs, files in os.walk(root):
            for f in files:
                os.chmod(os.path.join(dirpath, f), stat.S_IREAD)


class PowerShellInstallerBehaviorTest(_InstallerBehaviorBase, TempDirCase):
    def runner_available(self) -> bool:
        return _powershell() is not None

    def build_cmd(self, args: List[str]) -> List[str]:
        return [_powershell(), "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", INSTALL_PS1] + \
            [PS_FLAGS.get(a, a) for a in args]

    def test_invalid_target_fails(self) -> None:
        proc = self.install("--target", "nope", "--dry-run")
        self.assertNotEqual(proc.returncode, 0, _out(proc))
        self.assertFalse(os.path.exists(self.home))

    def test_explicit_empty_homedir_or_source_fails_without_fallback(self) -> None:
        fake_profile = os.path.join(self.tmp, "fake-profile")
        os.makedirs(fake_profile)
        env = {"USERPROFILE": fake_profile, "HOME": fake_profile}
        for val in ("", "   "):
            with self.subTest(flag="-HomeDir", val=repr(val)):
                proc = _run(
                    self.build_cmd(["-HomeDir", val, "-Target", "codex"]),
                    cwd=self.tmp,
                    extra_env=env,
                )
                self.assertFail(proc, "HomeDir")
                for dot in (".claude", ".codex", ".gemini"):
                    self.assertFalse(os.path.exists(os.path.join(fake_profile, dot)), dot)
            with self.subTest(flag="-Source", val=repr(val)):
                proc = _run(
                    self.build_cmd(["-HomeDir", self.home, "-Source", val, "-Target", "codex"]),
                    cwd=self.tmp,
                    extra_env=env,
                )
                self.assertFail(proc, "Source")
                self.assertFalse(os.path.exists(self.home))
                for dot in (".claude", ".codex", ".gemini"):
                    self.assertFalse(os.path.exists(os.path.join(fake_profile, dot)), dot)

    def test_relative_source_resolves_against_ps_location(self) -> None:
        other_cwd = os.path.join(self.tmp, "other-os-cwd")
        os.makedirs(other_cwd)
        src = self.make_checkout(os.path.join(self.tmp, "ps rel src"))
        rel_home = os.path.join(self.tmp, "ps rel home")
        script = (
            "$ErrorActionPreference = 'Stop'; "
            "Set-Location -LiteralPath '{src}'; "
            "if ([Environment]::CurrentDirectory -eq (Get-Location).ProviderPath) {{ "
            "throw 'OS cwd unexpectedly matched PowerShell location' }}; "
            "& '{installer}' -Source '.' -HomeDir '..\\ps rel home' -Target 'all'"
        ).format(
            src=src.replace("'", "''"),
            installer=INSTALL_PS1.replace("'", "''"),
        )
        proc = _run(
            [_powershell(), "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", script],
            cwd=other_cwd,
        )
        out = self.assertOk(proc)
        self.assertIn("Source: " + src, out)
        self.assertSkillAt(os.path.join(rel_home, ".claude", "skills", "bottega"))
        self.assertEqual(sorted(os.listdir(os.path.join(rel_home, ".claude", "commands"))), sorted(COMMAND_FILES))
        self.assertSkillAt(os.path.join(rel_home, ".codex", "skills", "bottega"))
        self.assertSkillAt(os.path.join(rel_home, ".gemini", "config", "plugins", "bottega", "skills", "bottega"))
        self.assertTrue(os.path.isfile(os.path.join(rel_home, ".gemini", "config", "plugins", "bottega", "plugin.json")))
        self.assertEqual(os.listdir(other_cwd), [])


class BashInstallerBehaviorTest(_InstallerBehaviorBase, TempDirCase):
    def runner_available(self) -> bool:
        self.bash = _posix_bash()
        return self.bash is not None

    def setUp(self) -> None:
        super().setUp()
        self.addCleanup(self._restore_writable)

    def _restore_writable(self) -> None:
        if getattr(self, "bash", None) and os.path.isdir(self.tmp):
            self.sh("chmod -R u+w .", check=False)

    def build_cmd(self, args: List[str]) -> List[str]:
        return [self.bash, _posix_path(INSTALL_SH)] + [_posix_path(a) for a in args]

    def sh(self, script: str, check: bool = True) -> subprocess.CompletedProcess:
        proc = _run([self.bash, "-c", script], cwd=self.tmp)
        if check:
            self.assertEqual(proc.returncode, 0, _out(proc))
        return proc

    def make_read_only(self, root: str) -> None:
        self.sh("chmod -R a-w '{}'".format(_posix_path(os.path.relpath(root, self.tmp))))

    def test_reinstall_over_read_only_installed_copy(self) -> None:
        self.make_checkout(os.path.join(self.tmp, "src"))
        self.sh("chmod -R a-w src")
        for attempt in (1, 2, 3):
            proc = _run([self.bash, _posix_path(INSTALL_SH), "--home", "home", "--source", "src", "--target", "all"],
                        cwd=self.tmp)
            self.assertEqual(proc.returncode, 0, "install #{} failed:\n{}".format(attempt, _out(proc)))
            if attempt == 1:
                # Simulate an older installer that left read-only copies behind.
                self.sh("chmod -R a-w home/.claude/skills/bottega home/.claude/commands/*.md "
                        "home/.codex/skills/bottega home/.gemini/config/plugins/bottega")
        self.assertSkillAt(self.p(".claude", "skills", "bottega"))
        self.assertTrue(os.access(self.p(".claude", "skills", "bottega", "SKILL.md"), os.W_OK))
        self.assertTrue(os.access(self.p(".claude", "commands", "bottega.md"), os.W_OK))

    def test_cdpath_safe_auto_detect_and_explicit_source(self) -> None:
        for label, extra_args in (("auto-detect", []), ("explicit-source", ["--source", "tools/.."])):
            with self.subTest(case=label):
                home = os.path.join(self.tmp, "cdpath-" + label)
                proc = _run([self.bash, "tools/install.sh", "--home", _posix_path(home), "--target", "codex"]
                            + extra_args,
                            cwd=REPO_ROOT, extra_env={"CDPATH": "."})
                out = self.assertOk(proc)
                src_lines = [line for line in out.splitlines() if line.startswith("Source: ")]
                self.assertEqual(len(src_lines), 1, out)
                self.assertSkillAt(os.path.join(home, ".codex", "skills", "bottega"))

    def test_missing_flag_values_exit_2(self) -> None:
        for flag in ("--target", "--agy-mode", "--home", "--source"):
            with self.subTest(flag=flag):
                proc = _run([self.bash, _posix_path(INSTALL_SH), "--dry-run", flag], cwd=self.tmp)
                err = proc.stderr.decode("utf-8", "replace")
                self.assertEqual(proc.returncode, 2, err)
                self.assertIn("error: {} requires a value".format(flag), err)
        self.assertEqual(os.listdir(self.tmp), [])

    def test_flag_like_values_exit_2(self) -> None:
        for args in (["--home", "--dry-run"], ["--source", "--dry-run"],
                     ["--target", "--dry-run"], ["--agy-mode", "--dry-run"],
                     ["--home=--dry-run"]):
            with self.subTest(args=args):
                proc = _run([self.bash, _posix_path(INSTALL_SH)] + args, cwd=self.tmp)
                err = proc.stderr.decode("utf-8", "replace")
                self.assertEqual(proc.returncode, 2, err)
                self.assertIn("requires a value", err)
        self.assertEqual(os.listdir(self.tmp), [])

    def test_invalid_values_exit_2(self) -> None:
        for args in (["--target", "nope"], ["--agy-mode", "nope"], ["--bogus"]):
            with self.subTest(args=args):
                proc = _run([self.bash, _posix_path(INSTALL_SH), "--dry-run"] + args, cwd=self.tmp)
                self.assertEqual(proc.returncode, 2, _out(proc))
                self.assertIn("error:", proc.stderr.decode("utf-8", "replace"))

    def test_whitespace_values_and_home_exit_2(self) -> None:
        fake_home = os.path.join(self.tmp, "fake-home")
        os.makedirs(fake_home)
        target_home = os.path.join(self.tmp, "unused-home")
        env = {"HOME": _posix_path(fake_home)}
        flag_cases = (
            ["--home", "   ", "--target", "codex"],
            ["--home=   ", "--target", "codex"],
            ["--home", "\t  ", "--target", "codex"],
            ["--home", _posix_path(target_home), "--source", "   ", "--target", "codex"],
            ["--home", _posix_path(target_home), "--source=   ", "--target", "codex"],
            ["--home", _posix_path(target_home), "--target", "   "],
            ["--home", _posix_path(target_home), "--target=   "],
            ["--home", _posix_path(target_home), "--agy-mode", "   ", "--target", "agy"],
            ["--home", _posix_path(target_home), "--agy-mode=   ", "--target", "agy"],
        )
        for args in flag_cases:
            with self.subTest(args=args):
                proc = _run([self.bash, _posix_path(INSTALL_SH)] + args, cwd=self.tmp, extra_env=env)
                err = proc.stderr.decode("utf-8", "replace")
                self.assertEqual(proc.returncode, 2, err)
                self.assertIn("requires a value", err)
                self.assertFalse(os.path.exists(target_home))
                self.assertEqual(os.listdir(fake_home), [])
                self.assertEqual(os.listdir(self.tmp), ["fake-home"])

        for blank_home in ("", "   ", "\t  "):
            with self.subTest(env_home=repr(blank_home)):
                # Set HOME inside POSIX bash so MSYS2 does not rewrite Win32 env HOME into a cwd path.
                proc = _run(
                    [self.bash, "-c", 'HOME="$1" exec bash "$2" --target codex',
                     "_", blank_home, _posix_path(INSTALL_SH)],
                    cwd=self.tmp,
                )
                err = proc.stderr.decode("utf-8", "replace")
                self.assertEqual(proc.returncode, 2, err)
                self.assertIn("HOME is not set", err)
                self.assertEqual(os.listdir(self.tmp), ["fake-home"])

        with self.subTest(env_home="unset"):
            proc = _run(
                [self.bash, "-c", 'unset HOME; exec bash "$1" --target codex',
                 "_", _posix_path(INSTALL_SH)],
                cwd=self.tmp,
            )
            err = proc.stderr.decode("utf-8", "replace")
            self.assertEqual(proc.returncode, 2, err)
            self.assertIn("HOME is not set", err)
            self.assertEqual(os.listdir(self.tmp), ["fake-home"])

    def test_stage_copy_skill_cp_failure_preserves_healthy_install(self) -> None:
        self.assertOk(self.install("--target", "all"))
        codex_dest = self.p(".codex", "skills", "bottega")
        agy_skill_dest = self.p(".gemini", "config", "plugins", "bottega", "skills", "bottega")
        sentinel_codex = self.plant_sentinel(codex_dest)
        sentinel_agy = self.plant_sentinel(agy_skill_dest)

        fake_bin = os.path.join(self.tmp, "fakebin")
        os.makedirs(fake_bin)
        shim = os.path.join(fake_bin, "cp")
        with open(shim, "w", encoding="utf-8", newline="\n") as fh:
            fh.write("#!/bin/sh\necho 'simulated cp failure' >&2\nexit 1\n")
        os.chmod(shim, 0o755)
        self.sh("chmod +x fakebin/cp")

        for target in ("codex", "agy"):
            with self.subTest(target=target):
                proc = _run(
                    [self.bash, "-c",
                     'fake="$(cd -P -- "$1" && pwd -P)"; shift; PATH="$fake:$PATH" exec bash "$@"',
                     "_", _posix_path(fake_bin), _posix_path(INSTALL_SH),
                     "--home", _posix_path(self.home), "--target", target],
                    cwd=self.tmp,
                )
                out = _out(proc)
                self.assertNotEqual(proc.returncode, 0, out)
                self.assertIn("simulated cp failure", out)

        # Previous healthy installs must remain completely intact and no stage dirs left behind.
        self.assertTrue(os.path.isfile(sentinel_codex))
        self.assertTrue(os.path.isfile(sentinel_agy))
        self.assertEqual(_read_bytes(os.path.join(codex_dest, "SKILL.md")), _read_bytes(SKILL_MD))
        self.assertEqual(_read_bytes(os.path.join(codex_dest, "LICENSE")), _read_bytes(LICENSE_PATH))
        self.assertEqual(_read_bytes(os.path.join(agy_skill_dest, "SKILL.md")), _read_bytes(SKILL_MD))
        self.assertEqual(_read_bytes(os.path.join(agy_skill_dest, "LICENSE")), _read_bytes(LICENSE_PATH))
        self.assertEqual(os.listdir(self.p(".codex", "skills")), ["bottega"])
        self.assertEqual(os.listdir(self.p(".gemini", "config", "plugins")), ["bottega"])

    def test_help(self) -> None:
        proc = _run([self.bash, _posix_path(INSTALL_SH), "--help"], cwd=self.tmp)
        out = self.assertOk(proc)
        self.assertIn("--agy-mode", out)
        self.assertIn("--target", out)
        self.assertIn("-h, --help", out)
        self.assertNotIn("set -euo pipefail", out)
        self.assertNotIn("#!", out)
        for line in out.splitlines():
            self.assertFalse(line.startswith("#"), "comment marker leaked into --help: {!r}".format(line))
        self.assertEqual(os.listdir(self.tmp), [])


if __name__ == "__main__":
    unittest.main()
