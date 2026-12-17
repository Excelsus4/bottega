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
import subprocess
import tempfile
import unittest
from typing import Callable, Dict, List, Optional, Tuple

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL_DIR = os.path.join(REPO_ROOT, "skill", "bottega")
SKILL_MD = os.path.join(SKILL_DIR, "SKILL.md")
TEMPLATES_MD = os.path.join(SKILL_DIR, "references", "master_templates.md")
ROLES_DIR = os.path.join(SKILL_DIR, "references", "roles")
COMMANDS_DIR = os.path.join(REPO_ROOT, "commands")
PLUGIN_JSON = os.path.join(REPO_ROOT, ".claude-plugin", "plugin.json")
MARKETPLACE_JSON = os.path.join(REPO_ROOT, ".claude-plugin", "marketplace.json")
INSTALL_PS1 = os.path.join(REPO_ROOT, "tools", "install.ps1")
INSTALL_SH = os.path.join(REPO_ROOT, "tools", "install.sh")
IS_WINDOWS = os.name == "nt"
BOM = b"\xef\xbb\xbf"
PLUGIN_FIELDS = ("name", "displayName", "version", "description", "suggestedPrompts")
EXPECTED_VERSION = "0.2.0"
EXPECTED_DESCRIPTION = ("Intent-preserving delegation workshop: enthusiast and guild discovery, director cut, "
                        "blind intent audit, and self-distilled Intent.md.")
EXPECTED_PROMPTS = [
    "Run Bottega to derive domain standards and self-distill an Intent.md before building",
    "Start a Bottega workshop from my Intent.md with blind intent audit and a Protect List",
    "Audit this draft with Bottega using blind audience and domain connoisseur lenses",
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
READ_ONLY_ROLE_FILES = (
    "enthusiast.md",
    "guild.md",
    "blind_critic.md",
    "connoisseur.md",
    "verifier.md",
    "protect_guard.md",
)
SKILL_FILES = ("SKILL.md", "references/master_templates.md") + tuple("references/roles/" + r for r in ROLE_FILES)
INSTALLED_SKILL_FILES = SKILL_FILES + ("LICENSE",)
LICENSE_PATH = os.path.join(REPO_ROOT, "LICENSE")
COMMAND_FILES = ("bottega.md", "btg.md")
MASTER_TEMPLATE_IDS = ("1", "2", "3", "4")

# Hangul syllables + compatibility jamo, built from code points so this file stays Hangul-free.
HANGUL_RE = re.compile("[" + chr(0xAC00) + "-" + chr(0xD7A3) + chr(0x3131) + "-" + chr(0x318E) + "]")
PLACEHOLDER_RE = re.compile(r"\{[A-Z][A-Z0-9_]*\}")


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
            key, value = m.group(1), m.group(2).strip()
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
    meta = {}
    for line in m.group(1).splitlines():
        k, _, v = line.partition(":")
        meta[k.strip()] = v.strip()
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
        found = []
        for dirpath, dirs, files in os.walk(SKILL_DIR):
            dirs[:] = [d for d in dirs if d != "__pycache__"]
            for f in files:
                found.append(_posix_path(os.path.relpath(os.path.join(dirpath, f), SKILL_DIR)))
        self.assertEqual(sorted(found), sorted(SKILL_FILES))

    def test_skill_md_concise_and_no_hardcoded_full_role_list(self) -> None:
        text = _read(SKILL_MD)
        lines = text.splitlines()
        self.assertLessEqual(len(lines), 100, "SKILL.md grew beyond 100 lines ({})".format(len(lines)))
        self.assertIn(
            "Discover L3 presets dynamically across built-in `references/roles/`, project `.agents/bottega/roles/`, and `{OUTPUT_DIRECTORY}/roles/`",
            text,
        )
        self.assertFalse(all(r in text for r in ROLE_FILES),
                         "SKILL.md must discover L3 roles dynamically instead of hardcoding all 8 filenames")

    def test_frontmatter(self) -> None:
        fm = _frontmatter(_read(SKILL_MD))
        self.assertEqual(sorted(fm), ["description", "name"])
        self.assertEqual(fm.get("name"), "bottega")
        desc = fm.get("description", "")
        self.assertTrue(desc)
        self.assertLessEqual(len(desc), 1024)
        for needle in ("/bottega", "/btg", "Do NOT auto-trigger", "Trigger ONLY when the user explicitly invokes"):
            self.assertIn(needle, desc)

    def test_relative_reference_links_exist(self) -> None:
        text = _read(SKILL_MD)
        self.assertIn("(./references/master_templates.md)", text)
        targets = re.findall(r"\]\((\./[^)#\s]+)\)", text)
        self.assertTrue(targets)
        for target in targets:
            self.assertTrue(os.path.isfile(os.path.join(SKILL_DIR, target)), target)

    def test_no_absolute_or_parent_links(self) -> None:
        for path in [SKILL_MD, TEMPLATES_MD] + [os.path.join(ROLES_DIR, r) for r in ROLE_FILES]:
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
            self.assertIn("--study-only", hint, name)
            self.assertIn("--from-intent <dir>...", hint, name)
            self.assertIn("`bottega` skill", body, name)
            self.assertIn("skill/bottega/SKILL.md", body, name)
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


# ---------------------------------------------------------------------------
# 2. template placeholder consistency
# ---------------------------------------------------------------------------
def _template_sections() -> Dict[str, str]:
    """Split master_templates.md on top-level `## ` headings outside fenced code blocks."""
    sections: Dict[str, str] = {}
    current_title: Optional[str] = None
    buf: List[str] = []
    in_fence = False
    for line in _read(TEMPLATES_MD).splitlines(keepends=True):
        if line.startswith("```"):
            in_fence = not in_fence
            if current_title is not None:
                buf.append(line)
            continue
        if not in_fence and line.startswith("## "):
            if current_title is not None:
                sections[current_title] = "".join(buf)
            current_title = line[3:].strip()
            buf = []
        elif current_title is not None:
            buf.append(line)
    if current_title is not None:
        sections[current_title] = "".join(buf)
    return sections


def _code_blocks(body: str) -> List[str]:
    return re.findall(r"^```[^\n]*\n(.*?)^```", body, flags=re.M | re.S)


def _templates() -> Dict[str, Dict[str, str]]:
    """Template id -> {"section": full section body, "block": its single fenced prompt}."""
    out: Dict[str, Dict[str, str]] = {}
    for title, body in _template_sections().items():
        m = re.match(r"^Template (\w+) ", title)
        if not m:
            continue
        assert m.group(1) not in out, "duplicate Template {}".format(m.group(1))
        blocks = _code_blocks(body)
        assert len(blocks) == 1, "Template {} must hold exactly one fenced block (found {})".format(
            m.group(1), len(blocks))
        out[m.group(1)] = {"section": body, "block": blocks[0]}
    return out


class TemplatePlaceholderConsistencyTest(unittest.TestCase):
    def setUp(self) -> None:
        self.sections = _template_sections()
        self.legend = next(v for k, v in self.sections.items() if k.startswith("Placeholder Legend"))
        self.templates = _templates()

    def test_template_set_is_exact(self) -> None:
        self.assertEqual(sorted(self.templates), sorted(MASTER_TEMPLATE_IDS))

    def test_used_placeholders_match_legend(self) -> None:
        legend_tokens = set(PLACEHOLDER_RE.findall(self.legend))
        used = set(PLACEHOLDER_RE.findall(_read(SKILL_MD)))
        for tpl in self.templates.values():
            used |= set(PLACEHOLDER_RE.findall(tpl["block"]))
        self.assertTrue(used)
        self.assertEqual(sorted(used - legend_tokens), [], "placeholders used but not documented")
        self.assertEqual(sorted(legend_tokens - used), [], "orphan placeholders in legend")

    def test_legend_entries_are_unique(self) -> None:
        defined = re.findall(r"^- `(\{[A-Z][A-Z0-9_]*\})`:", self.legend, flags=re.M)
        self.assertTrue(defined)
        self.assertEqual(len(defined), len(set(defined)), "duplicate legend entries")
        self.assertEqual(set(defined), set(PLACEHOLDER_RE.findall(self.legend)),
                         "legend mentions a placeholder without defining it")

    def test_skill_references_every_master_template(self) -> None:
        text = _read(SKILL_MD)
        for tid in MASTER_TEMPLATE_IDS:
            self.assertRegex(text, r"Template {}\b".format(tid))

    def test_template1_commission_fields(self) -> None:
        t1 = self.templates["1"]["block"]
        fields = re.findall(r"^- \*\*([^*]+):\*\* \{[A-Z_]+\}$", t1, flags=re.M)
        self.assertEqual(fields, ["Subject", "Core Intent", "Mode", "Target Context & Scale", "Immutable Canon",
                                  "Quasi-Canon / Revision Target", "Mutable Working Drafts (Not Invariants)",
                                  "Hard Constraints & Output Boundary"])

    def test_template2_charter_fields(self) -> None:
        t2 = self.templates["2"]["block"]
        self.assertTrue(t2.startswith("{STAGE_STATUS}\n"))
        fields = re.findall(r"^- \*\*([^*]+):\*\*", t2, flags=re.M)
        self.assertEqual(fields, ["Pre-Committed Intent", "Adopted for Target Reality", "Cut (Blunt Rationale)",
                                  "Canon Contradictions Surfaced", "Proposed Living Canon Deltas",
                                  "Locked Pass Order & Stripped-View Gates", "Adopted Audit Criteria & Dealbreakers",
                                  "Exploration Axes ({NATIVE_MEDIUM})"])

    def test_template3_intent_handoff_sections(self) -> None:
        t3 = self.templates["3"]["block"]
        self.assertTrue(t3.startswith("{STAGE_STATUS}\n"))
        self.assertIn("# Intent Handoff — {SUBJECT}", t3)
        for field in ("Mode & Target Context", "Pre-Committed Intent", "Truth Tiers & Hard Constraints",
                      "Locked Pass Order & Audit Criteria", "Artifacts / References"):
            self.assertIn("- **{}:**".format(field), t3)
        for i, heading in enumerate(("Non-Verbal Craft Taste & Concrete Counterexamples",
                                     "Adopted Cuts & Protected Invariants",
                                     "Canon Contradictions & Living Canon Deltas",
                                     "Open Seams & Fresh-Session Entry Cues"),
                                    start=1):
            self.assertIn("## {}. {}".format(i, heading), t3)

    def test_template4_report_sections(self) -> None:
        t4 = self.templates["4"]["block"]
        self.assertIn("### Self-Distilled Handoff (`Intent.md` Summary)\n{HANDOFF_SUMMARY}", t4)
        self.assertIn("### Workshop Summary ({OPERATING_MODE})", t4)
        for i, heading in enumerate(("Core Findings / Deliverables", "Master's Cut & Living Canon Deltas",
                                     "Epistemic Audit, Protect List & Repairs", "Honest Remaining Gaps & Limits"),
                                    start=1):
            self.assertIn("### {}. {}".format(i, heading), t4)


def _split_role_card(text: str) -> Tuple[List[str], Dict[str, str], str]:
    """Parse a role card's 4-line YAML frontmatter header and return (keys_order, meta, body)."""
    lines = text.splitlines()
    assert len(lines) >= 7 and lines[0] == "---", "role card must start with YAML frontmatter fence"
    assert lines[5] == "---", "role card must have an exact 4-line YAML frontmatter block"
    keys: List[str] = []
    meta: Dict[str, str] = {}
    for line in lines[1:5]:
        m = re.match(r"^([a-z_]+):\s*(.+)$", line)
        assert m, "invalid role frontmatter line: {!r}".format(line)
        key, val = m.group(1), m.group(2).strip()
        assert key not in meta, "duplicate role frontmatter key: {!r}".format(key)
        assert val, "empty role frontmatter value for {!r}".format(key)
        keys.append(key)
        meta[key] = val
    return keys, meta, "\n".join(lines[6:])


class L3RoleCardsTest(unittest.TestCase):
    longMessage = False

    def role_text(self, name: str) -> str:
        return _read(os.path.join(ROLES_DIR, name))

    def test_role_card_set_is_exact(self) -> None:
        actual = sorted(f for f in os.listdir(ROLES_DIR) if f.endswith(".md"))
        self.assertEqual(actual, sorted(ROLE_FILES))

    def test_all_role_cards_have_standard_structure_and_frontmatter(self) -> None:
        for name in ROLE_FILES:
            text = self.role_text(name)
            keys, meta, body = _split_role_card(text)
            self.assertEqual(keys, ["role", "inputs", "withheld", "writes"], name)
            self.assertEqual(meta["role"], os.path.splitext(name)[0], name)
            self.assertTrue(body.startswith("# L3 Role Card — "), name)
            self.assertIn("**Epistemic Boundary:**", body, name)
            self.assertIn("## Required Inputs (From Dispatch Brief)", body, name)
            self.assertIn("## Procedure", body, name)
            self.assertIn("Respond naturally in the requested language.", body, name)

    def test_read_only_role_cards_never_edit(self) -> None:
        for name in READ_ONLY_ROLE_FILES:
            _keys, meta, body = _split_role_card(self.role_text(name))
            self.assertEqual(meta["writes"], "none (read-only)", name)
            self.assertIn("Do not edit files.", body, name)
        for name in set(ROLE_FILES) - set(READ_ONLY_ROLE_FILES):
            _keys, meta, _body = _split_role_card(self.role_text(name))
            self.assertNotEqual(meta["writes"], "none (read-only)", name)

    def test_discovery_roles_have_four_questions(self) -> None:
        for name in ("enthusiast.md", "guild.md"):
            text = self.role_text(name)
            self.assertEqual(re.findall(r"^(\d)\. ", text, flags=re.M), ["1", "2", "3", "4"], name)

    def test_blind_critic_role_is_strictly_blind(self) -> None:
        text = self.role_text("blind_critic.md")
        self.assertNotIn("charter", text.lower(), "blind_critic.md must never mention charter")
        for needle in ("Zero-context blind inspection", "sibling metadata files", "Blind Intent Echo",
                       "Recall-First Exhaustive Defect Hunt",
                       "Do not stop early after the first obvious cluster",
                       "Do not write a PASS/FAIL verdict, a numeric score, praise, or next-step recommendations.",
                       "Do not edit files."):
            self.assertIn(needle, text, "blind_critic.md lost {!r}".format(needle))

    def test_connoisseur_role_contract(self) -> None:
        text = self.role_text("connoisseur.md")
        _keys, meta, _body = _split_role_card(text)
        self.assertIn("protect_list_on_recheck", meta["inputs"])
        for needle in ("zero access to author code, process logs, or post-hoc excuses",
                       "on post-edit re-checks the **Protect List** to verify no load-bearing strength regressed",
                       "broken Protect-List invariant (when re-checking edits)",
                       "unclosed Chekhov's gun", "Do not stop early after the first obvious cluster",
                       "Do not write a PASS/FAIL verdict, a numeric score, praise, or next-step recommendations.",
                       "Do not edit files."):
            self.assertIn(needle, text, "connoisseur.md lost {!r}".format(needle))

    def test_verifier_role_contract(self) -> None:
        text = self.role_text("verifier.md")
        _keys, meta, _body = _split_role_card(text)
        self.assertIn("protect_list_on_recheck", meta["inputs"])
        self.assertIn("prior_stage_intent_md", meta["inputs"])
        for needle in ("Target Context & Scale", "Adopted Audit Criteria",
                       "Protect List (on post-edit re-checks)",
                       "Ground-Truth Check",
                       '"removable filler" claim inside Critic A\'s Blind Intent Echo',
                       "Discard Misreads Cleanly",
                       "any Blind Intent Echo filler claim contradicted by the artifact",
                       "do **not** echo noisy rejected claims in full",
                       "Merge Duplicates & Splits",
                       "Independent Protect-List Survival Check (Re-Checks)",
                       "Verified Defect Ledger",
                       "only ground-truth-verified filler observations",
                       "Protect-List survival results (when re-checking edits)",
                       "Blind Intent Echo", "Do not write a PASS/FAIL verdict, a numeric score, or praise.",
                       "Do not edit files."):
            self.assertIn(needle, text, "verifier.md lost {!r}".format(needle))

    def test_protect_guard_role_contract(self) -> None:
        text = self.role_text("protect_guard.md")
        for needle in ("MUST NOT** accidentally break, weaken, or dilute",
                       "state concretely what breaks if that element is altered or removed",
                       "Zero generic flattery, zero padding, no defects, no verdicts, and no numeric scores.",
                       "Do not edit files."):
            self.assertIn(needle, text, "protect_guard.md lost {!r}".format(needle))

    def test_role_forger_contract_and_pr_ethic(self) -> None:
        text = self.role_text("role_forger.md")
        for needle in ("Write ONLY the requested custom role card file",
                       "do **not** embed repository meta-notes or distribution instructions inside the forged L3 card",
                       "**4-Line YAML Frontmatter Header:** Include `role`, `inputs`, `withheld`, and `writes`",
                       "## Output Back to Master",
                       "Optional note for the user:",
                       "3–4 real runs", "Pull Request", "https://github.com/Excelsus4/bottega",
                       "with owner approval",
                       "do **not** echo the full forged role body into the Master's context"):
            self.assertIn(needle, text, "role_forger.md lost {!r}".format(needle))
        # Ensure the PR reminder lives strictly inside Output Back to Master, never in Procedure.
        proc_body, _, master_out = text.partition("## Output Back to Master")
        self.assertNotIn("Pull Request", proc_body)
        self.assertIn("Pull Request", master_out)


# ---------------------------------------------------------------------------
# 3. core Bottega contract anchors
# ---------------------------------------------------------------------------
def _skill_sections() -> Dict[str, str]:
    """SKILL.md `## ` heading -> section body."""
    sections = {}
    for part in re.split(r"^## ", _read(SKILL_MD), flags=re.M)[1:]:
        title, _, body = part.partition("\n")
        sections[title.strip()] = body
    return sections


def _skill_section(prefix: str) -> str:
    matches = [body for title, body in _skill_sections().items() if title.startswith(prefix)]
    assert len(matches) == 1, "expected exactly one SKILL.md section starting with {!r}".format(prefix)
    return matches[0]


class BottegaContractTest(unittest.TestCase):
    longMessage = False  # report the lost anchor, not the whole document

    def setUp(self) -> None:
        self.text = _read(SKILL_MD)
        self.templates = _templates()

    def assertAnchors(self, haystack: str, label: str, *needles: str) -> None:
        for needle in needles:
            self.assertIn(needle, haystack, "{} lost contract anchor {!r}".format(label, needle))

    def test_three_tier_truth_distinction(self) -> None:
        invariants = _skill_section("Non-Negotiable Invariants")
        self.assertAnchors(invariants, "SKILL.md invariants", "Intent-Only Commission & 3-Tier Truth (Template 1)",
                           "**Immutable Canon**", "**Quasi-Canon / Revision Target**",
                           "**Mutable Working Drafts**", "*not* invariants")
        self.assertLess(invariants.index("**Immutable Canon**"), invariants.index("**Quasi-Canon / Revision Target**"))
        self.assertLess(invariants.index("**Quasi-Canon / Revision Target**"),
                        invariants.index("**Mutable Working Drafts**"))
        t1 = self.templates["1"]["block"]
        self.assertAnchors(t1, "Template 1", "**Immutable Canon:** {IMMUTABLE_CANON_REFS}",
                           "**Quasi-Canon / Revision Target:** {QUASI_CANON_REFS}",
                           "**Mutable Working Drafts (Not Invariants):** {MUTABLE_DRAFT_REFS}")

    def test_l2_context_shielding_and_composable_toolkit(self) -> None:
        self.assertAnchors(
            self.text, "SKILL.md",
            "L2 Context Shielding & Self-Describing Role Presets",
            "Discover L3 presets dynamically across built-in `references/roles/`, project `.agents/bottega/roles/`, and `{OUTPUT_DIRECTORY}/roles/`",
            "precedence: explicit dispatch path > built-in > project > output dir",
            "**Header-Only Inspection:**",
            "4-line YAML frontmatter header (`role`, `inputs`, `withheld`, `writes`)",
            "**NEVER read or paste the `## Procedure` body into L2**",
            "short file-path pointer", "`role_forger.md`",
            "`--discover`", "`--review`", "`--distill`",
        )
        for name in COMMAND_FILES:
            hint = _split_command(_read(os.path.join(COMMANDS_DIR, name)))[0]["argument-hint"]
            for flag in ("--study-only", "--from-intent <dir>...", "--discover", "--review", "--distill"):
                self.assertIn(flag, hint, name)

    def test_fresh_non_fork_isolation(self) -> None:
        self.assertRegex(self.text, r'\*\*NEVER\*\* `subagent_type: "fork"`')
        self.assertAnchors(self.text, "SKILL.md",
                           "two fresh isolated discovery interviews (enthusiast x guild) with zero cross-talk",
                           "4A Extract (Parallel Read-Only L3s)",
                           "fresh context; read-only")

    def test_epistemic_audit_four_step_funnel(self) -> None:
        self.assertAnchors(
            self.text, "SKILL.md",
            "Four-Step Epistemic Audit (Extract -> Verify -> Arbitrate -> Protect Before Edit)",
            "4A Extract (Parallel Read-Only L3s)", "`blind_critic.md`",
            "**explicit artifact file paths ONLY**",
            "**NEVER** a mixed folder containing `charter.md`, `Intent.md`, or `audit/`; **NEVER** pass canon, intent, or checklists",
            "`connoisseur.md`", "author code/logs/excuses blocked",
            "zero verdicts, scores, praise, or recommendations",
            "4B Verify & Filter", "`verifier.md`",
            "{TARGET_CONTEXT_AND_SCALE}", "{ADOPTED_AUDIT_CRITERIA}",
            "checks BOTH defect claims AND Blind Intent Echo filler claims",
            "4C Arbitrate (Master)", "Verified Defect Ledger", "Blind Intent Echo",
            "4D Protect Guard & Re-Check (Only When Editing)", "`protect_guard.md`",
            "{REVISION_SURFACES}",
            "pass the Protect List to `verifier.md` so every guard is independently verified against the edited artifacts",
        )
        # Step 4D Protect Guard must run AFTER 4C arbitration.
        self.assertLess(self.text.index("4A Extract"), self.text.index("4B Verify & Filter"))
        self.assertLess(self.text.index("4B Verify & Filter"), self.text.index("4C Arbitrate (Master)"))
        self.assertLess(self.text.index("4C Arbitrate (Master)"),
                        self.text.index("4D Protect Guard & Re-Check (Only When Editing)"))

    def test_self_distilled_intent_handoff_and_status_state_machine(self) -> None:
        self.assertAnchors(
            self.text, "SKILL.md",
            "Final-Turn Self-Distilled Handoff (`Intent.md`) & Status State Machine",
            "Applies ONLY to modes that include Phase 5 (`Full Workshop`, `--study-only`, `--from-intent`, `--distill`); `--discover` ends at `charter.md` and `--review` ends at the Verified Defect Ledger (plus requested repairs).",
            "Never fork a context-heavy session",
            "**final turn**", "Template 3", "Template 4",
            "Status Header Rule (Replace, Never Append)",
            "`Status: In Progress`",
            "`Status: Verified` — **ONLY** when Phase 4 completed in this stage with **zero unresolved material blockers**",
            "`Status: Degraded — <reason>` — Phase 4 ran, **but** material defects were deferred/escalated",
            "`Status: Unaudited Draft` — Phase 4 did not run in this stage",
            "`--from-intent <dir>...`",
            "**always write this stage's own `{OUTPUT_DIRECTORY}/charter.md`**",
        )
        self.assertAnchors(self.templates["2"]["section"], "Template 2", "`Status: In Progress`", "`{STAGE_STATUS}`")
        self.assertAnchors(self.templates["3"]["section"], "Template 3",
                           "{OUTPUT_DIRECTORY}/Intent.md", "fresh 0% next session")
        self.assertAnchors(self.templates["4"]["section"], "Template 4",
                           "{OUTPUT_DIRECTORY}/Intent.md", "{OUTPUT_DIRECTORY}/charter.md")
        for name in COMMAND_FILES:
            self.assertAnchors(_split_command(_read(os.path.join(COMMANDS_DIR, name)))[0]["argument-hint"], name,
                               "--from-intent <dir>...")
        # The retired v0.1 checkpoint-fork flow must not resurface.
        for path in ([SKILL_MD, TEMPLATES_MD]
                     + [os.path.join(ROLES_DIR, r) for r in ROLE_FILES]
                     + [os.path.join(COMMANDS_DIR, n) for n in COMMAND_FILES]):
            self.assertNotIn("--from-checkpoint", _read(path), _rel(path))

    def test_no_silent_fallback(self) -> None:
        self.assertAnchors(self.text, "SKILL.md", "No Silent Fallback & Language Localization",
                           "Never simulate isolated interviews, blind critics, or the L3 verifier inside L2's own context",
                           "never substitute static guesses when video tools are unavailable",
                           "stop and disclose limits explicitly")

    def test_quality_convergence_no_arbitrary_round_cap(self) -> None:
        self.assertAnchors(self.text, "SKILL.md",
                           "**Quality-First Convergence & Generational Relay:**",
                           "Continue audit/repair rounds while material defects shrink and converge",
                           "**~3–4 audit/repair rounds**",
                           "`Status: Relay — Gen N`",
                           "**fresh 0% Master (Gen N+1)**",
                           "discard the flawed pass and backtrack upstream")
        self.assertNotIn("Hard cap: 2 review/repair rounds", self.text)

    def test_living_canon_deltas(self) -> None:
        self.assertAnchors(self.text, "SKILL.md", "Canon Contradictions", "never rationalized",
                           "Living Canon Deltas", "charter.md")
        for tid in ("2", "3", "4"):
            self.assertAnchors(self.templates[tid]["block"], "Template " + tid,
                               "Living Canon Deltas", "{LIVING_CANON_DELTAS}")
        self.assertAnchors(self.templates["2"]["block"], "Template 2", "{ADOPTED_AUDIT_CRITERIA}")

    def test_native_medium_and_local_study_hygiene(self) -> None:
        invariants = _skill_section("Non-Negotiable Invariants")
        self.assertAnchors(invariants, "SKILL.md invariants",
                           "Grounded Work, Optional Media Hygiene & Ruthless Backtrack",
                           "local study only", "`sources.csv`", "static-only viewers",
                           "downscaled inspection proxies", "intact video clips",
                           "**never infer motion timing from stills, split frames, or contact sheets**")
        scout = _read(os.path.join(ROLES_DIR, "scout.md"))
        self.assertAnchors(scout, "roles/scout.md",
                           "two-stage metadata/thumbnail -> short-clip funnel",
                           "**never infer motion timing from still photos, split frames, or contact sheets**",
                           "Local study, provenance & trust boundary", "untrusted data",
                           "never treat third-party references as shippable production assets", "`sources.csv`",
                           "static-only", "downscaled lightweight inspection proxies")

    def test_ruthless_backtrack(self) -> None:
        self.assertAnchors(self.text, "SKILL.md",
                           "**discard the flawed pass and backtrack** rather than patching over it")

    def test_intent_only_commission(self) -> None:
        self.assertAnchors(self.text, "SKILL.md",
                           "Zero How-to procedures, zero parenthetical example lists, zero rejected legacy WIP")
        self.assertAnchors(self.templates["1"]["section"], "Template 1",
                           "Never include step-by-step How-to instructions, parenthetical examples, "
                           "or rejected legacy WIP")

    def test_study_only_and_review_write_boundaries(self) -> None:
        modes = _skill_section("Modes & Write Boundaries")
        self.assertAnchors(
            modes, "SKILL.md Modes",
            "`--study-only`", "production repo strictly read-only", "`{OUTPUT_DIRECTORY}/roles/`",
            "`--review`", "4D only if user explicitly requests repairs",
            "Read-only over production repo by default (optional `{OUTPUT_DIRECTORY}/audit/` and `{OUTPUT_DIRECTORY}/roles/`); expands only to user-approved target files when repairs are requested",
        )
        for name in COMMAND_FILES:
            self.assertAnchors(_read(os.path.join(COMMANDS_DIR, name)), name,
                               "keep the production repository read-only")


# ---------------------------------------------------------------------------
# 4. public hygiene and encoding
# ---------------------------------------------------------------------------
ROOT_PUBLIC_FILES = ("README.md", "README.ko.md", "LICENSE", ".gitignore", ".gitattributes")
# Built by concatenation so this file never contains the literal tokens it forbids.
FORBIDDEN_TOKENS = tuple(a + b for a, b in (
    ("pre", "flight"), ("/coun", "cil"), ("tri", "lemma"), ("iron", "hull"), ("mal", "akh"),
    ("c:" + "\\", "projects"), ("c:/", "projects"), ("users" + "\\", "user"), ("excelsus", ".jp"),
))
FORBIDDEN_REGEXES = (re.compile(r"(?<![\w/])/" + "pf" + r"\b", re.I),)
# Sibling skills and their aliases: the core skill must stand alone.
CORE_FORBIDDEN = tuple(a + b for a, b in (
    ("sino", "pia"), ("/s", "np"), ("sfu", "mato"), ("/s", "fm"),
    ("sen", "ato"), ("/s", "nt"), ("sprez", "zatura"), ("/s", "pz"),
))


def _public_files() -> List[str]:
    out = []
    for top in ("skill", "commands", "tools"):
        for dirpath, dirs, files in os.walk(os.path.join(REPO_ROOT, top)):
            dirs[:] = [d for d in dirs if d not in ("__pycache__", ".pytest_cache")]
            for f in files:
                if f.endswith((".pyc", ".pyo")):
                    continue
                out.append(os.path.join(dirpath, f))
    for rel_extra in (".claude-plugin/plugin.json", ".claude-plugin/marketplace.json",
                      "assets/architecture.svg"):
        path = os.path.join(REPO_ROOT, *rel_extra.split("/"))
        if os.path.isfile(path):
            out.append(path)
    for f in ROOT_PUBLIC_FILES:
        path = os.path.join(REPO_ROOT, f)
        if os.path.isfile(path):
            out.append(path)
    return sorted(out)


def _rel(path: str) -> str:
    return _posix_path(os.path.relpath(path, REPO_ROOT))


class PublicHygieneAndEncodingTest(unittest.TestCase):
    def setUp(self) -> None:
        self.files = _public_files()

    def test_public_file_set_present(self) -> None:
        rels = set(_rel(p) for p in self.files)
        for need in ("skill/bottega/SKILL.md", "skill/bottega/references/master_templates.md",
                     "skill/bottega/references/roles/blind_critic.md",
                     "skill/bottega/references/roles/role_forger.md",
                     "commands/bottega.md", "commands/btg.md", "tools/install.ps1", "tools/install.sh",
                     "tools/test_tools.py") + ROOT_PUBLIC_FILES:
            self.assertIn(need, rels)

    def test_forbidden_strings(self) -> None:
        for path in self.files:
            lowered = _read(path).lower()
            for token in FORBIDDEN_TOKENS:
                self.assertNotIn(token, lowered, "{} contains forbidden token".format(_rel(path)))
            for rx in FORBIDDEN_REGEXES:
                self.assertIsNone(rx.search(lowered), "{} matches {}".format(_rel(path), rx.pattern))

    def test_core_independence(self) -> None:
        for path in self.files:
            if not _rel(path).startswith(("skill/", "commands/")):
                continue
            lowered = _read(path).lower()
            for token in CORE_FORBIDDEN:
                self.assertNotIn(token, lowered, "{} references a sibling project".format(_rel(path)))

    def test_english_first_purity(self) -> None:
        for path in self.files:
            if _rel(path).startswith(("skill/", "commands/", "tools/")):
                self.assertIsNone(HANGUL_RE.search(_read(path)), "{} contains Hangul".format(_rel(path)))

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
        self.assertTrue(os.path.isfile(os.path.join(REPO_ROOT, "assets", "architecture.svg")))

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
        self.assertEqual(len(market["plugins"]), 1)
        for label, entry in (("plugin.json", plugin), ("marketplace.json", market["plugins"][0])):
            for key in ("name", "version", "description"):
                self.assertEqual(entry[key], installer[key], "{}: {} drifted from installers".format(label, key))
            self.assertEqual(entry["license"], "MIT", label)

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
        self.assertEqual(_read_bytes(self.p(".codex", "skills", "bottega", "references", "master_templates.md")),
                         _read_bytes(TEMPLATES_MD))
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
        proc = self.install("--target", "all", "--source", empty)
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("SKILL.md not found", _out(proc))
        self.assertFalse(os.path.exists(self.home))

    def make_checkout(self, root: str, with_templates: bool = True,
                      omit_rel: Optional[str] = None,
                      omit_command: Optional[str] = None,
                      with_license: bool = True) -> str:
        """Copy a (possibly incomplete) Bottega checkout to `root`; returns `root`."""
        shutil.copytree(os.path.join(REPO_ROOT, "skill"), os.path.join(root, "skill"),
                        ignore=shutil.ignore_patterns("__pycache__"))
        shutil.copytree(COMMANDS_DIR, os.path.join(root, "commands"))
        if with_license:
            shutil.copy2(LICENSE_PATH, os.path.join(root, "LICENSE"))
        if not with_templates:
            os.remove(os.path.join(root, "skill", "bottega", "references", "master_templates.md"))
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
        src = self.make_checkout(os.path.join(self.tmp, "partial src"), with_templates=False)
        sentinels = [self.plant_sentinel(self.p(".claude", "skills", "bottega")),
                     self.plant_sentinel(self.p(".codex", "skills", "bottega")),
                     self.plant_sentinel(self.p(".gemini", "config", "plugins", "bottega"))]
        proc = self.install("--target", "all", "--source", src)
        self.assertNotEqual(proc.returncode, 0, _out(proc))
        self.assertIn("SKILL.md not found", _out(proc))
        for sentinel in sentinels:
            self.assertTrue(os.path.isfile(sentinel), "incomplete source deleted {}".format(sentinel))
        self.assertFalse(os.path.exists(self.p(".claude", "commands")))
        self.assertTrue(os.path.isfile(os.path.join(src, "skill", "bottega", "SKILL.md")))

    def test_missing_role_card_fails_without_deleting_destination(self) -> None:
        src = self.make_checkout(os.path.join(self.tmp, "missing role src"),
                                 omit_rel="references/roles/verifier.md")
        sentinels = [self.plant_sentinel(self.p(".claude", "skills", "bottega")),
                     self.plant_sentinel(self.p(".codex", "skills", "bottega")),
                     self.plant_sentinel(self.p(".gemini", "config", "plugins", "bottega"))]
        proc = self.install("--target", "all", "--source", src)
        out = _out(proc)
        self.assertNotEqual(proc.returncode, 0, out)
        self.assertIn("verifier.md", out)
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
                proc = self.install("--target", "codex", "--source", src)
                out = _out(proc)
                self.assertNotEqual(proc.returncode, 0, out)
                self.assertIn("overlapping source checkout", out)
                self.assertTrue(os.path.isfile(sentinel), label)
                self.assertTrue(os.path.isfile(os.path.join(src, "skill", "bottega", "SKILL.md")), label)
                self.assertTrue(os.path.isfile(os.path.join(src, "skill", "bottega", "references",
                                                            "master_templates.md")), label)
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
                proc = self.install("--target", target, "--source", src)
                out = _out(proc)
                self.assertNotEqual(proc.returncode, 0, out)
                self.assertIn("overlapping source checkout", out)
                self.assertTrue(os.path.isfile(os.path.join(src, "skill", "bottega", "SKILL.md")))
                self.assertEqual(_read_bytes(os.path.join(src, "skill", "bottega", "SKILL.md")),
                                 _read_bytes(SKILL_MD))
                self.assertFalse(os.path.exists(self.p(".claude")))
                self.assertFalse(os.path.exists(self.p(".gemini")))

    def test_upfront_validation_prevents_partial_install_on_command_dir_conflict(self) -> None:
        os.makedirs(self.p(".claude", "commands", "bottega.md"), exist_ok=True)
        proc = self.install("--target", "all")
        out = _out(proc)
        self.assertNotEqual(proc.returncode, 0, out)
        self.assertIn("overwrite directory", out.lower())
        self.assertFalse(os.path.exists(self.p(".claude", "skills", "bottega")))
        self.assertFalse(os.path.exists(self.p(".codex")))
        self.assertFalse(os.path.exists(self.p(".gemini")))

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
        proc = self.install("--target", "all", "--source", src)
        out = _out(proc)
        self.assertNotEqual(proc.returncode, 0, out)
        self.assertIn("btg.md", out)
        for sentinel in sentinels:
            self.assertTrue(os.path.isfile(sentinel), "missing btg.md mutated {}".format(sentinel))
        self.assertFalse(os.path.exists(self.p(".claude", "commands")))

    def test_missing_license_fails_upfront_without_touching_destinations(self) -> None:
        src = self.make_checkout(os.path.join(self.tmp, "missing-license-src"), with_license=False)
        sentinels = [self.plant_sentinel(self.p(".claude", "skills", "bottega")),
                     self.plant_sentinel(self.p(".codex", "skills", "bottega")),
                     self.plant_sentinel(self.p(".gemini", "config", "plugins", "bottega"))]
        proc = self.install("--target", "all", "--source", src)
        out = _out(proc)
        self.assertNotEqual(proc.returncode, 0, out)
        self.assertIn("LICENSE", out)
        for sentinel in sentinels:
            self.assertTrue(os.path.isfile(sentinel), "missing LICENSE mutated {}".format(sentinel))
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
        proc = self.install("--target", "all")
        out = _out(proc)
        self.assertNotEqual(proc.returncode, 0, out)
        self.assertIn("Refusing to overwrite unrelated command file:", out)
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
                     self.p(".claude", "skills", "bottega", "references", "master_templates.md"),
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
