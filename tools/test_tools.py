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
COMMAND_FILES = ("bottega.md", "btg.md")
MASTER_TEMPLATE_IDS = ("1", "2", "3")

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


def _run(cmd: List[str], cwd: Optional[str] = None) -> subprocess.CompletedProcess:
    env = dict(os.environ)
    env["PYTHONIOENCODING"] = "utf-8"
    return subprocess.run(cmd, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env)


def _out(proc: subprocess.CompletedProcess) -> str:
    return proc.stdout.decode("utf-8", "replace") + proc.stderr.decode("utf-8", "replace")


class TempDirCase(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.mkdtemp(prefix="bottega-test-")

    def tearDown(self) -> None:
        _rmtree(self.tmp)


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
    def test_exactly_two_skill_files(self) -> None:
        found = []
        for dirpath, dirs, files in os.walk(SKILL_DIR):
            dirs[:] = [d for d in dirs if d != "__pycache__"]
            for f in files:
                found.append(_posix_path(os.path.relpath(os.path.join(dirpath, f), SKILL_DIR)))
        self.assertEqual(sorted(found), sorted(SKILL_FILES))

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
    text = _read(TEMPLATES_MD)
    parts = re.split(r"^## ", text, flags=re.M)
    sections = {}
    for part in parts[1:]:
        title, _, body = part.partition("\n")
        sections[title.strip()] = body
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

    def test_skill_references_every_master_template_and_role(self) -> None:
        text = _read(SKILL_MD)
        for tid in MASTER_TEMPLATE_IDS:
            self.assertRegex(text, r"Template {}\b".format(tid))
        for rname in ROLE_FILES:
            self.assertIn(rname, text, "SKILL.md missing role preset {!r}".format(rname))

    def test_template1_commission_fields(self) -> None:
        t1 = self.templates["1"]["block"]
        fields = re.findall(r"^- \*\*([^*]+):\*\* \{[A-Z_]+\}$", t1, flags=re.M)
        self.assertEqual(fields, ["Subject", "Core Intent", "Mode", "Target Context & Scale", "Immutable Canon",
                                  "Quasi-Canon / Revision Target", "Mutable Working Drafts (Not Invariants)",
                                  "Hard Constraints & Output Boundary"])

    def test_template2_charter_fields(self) -> None:
        t2 = self.templates["2"]["block"]
        fields = re.findall(r"^- \*\*([^*]+):\*\*", t2, flags=re.M)
        self.assertEqual(fields, ["Pre-Committed Intent", "Adopted for Target Reality", "Cut (Blunt Rationale)",
                                  "Canon Contradictions Surfaced", "Proposed Living Canon Deltas",
                                  "Locked Pass Order & Stripped-View Gates", "Adopted Audit Criteria & Dealbreakers",
                                  "Exploration Axes ({NATIVE_MEDIUM})"])

    def test_template3_report_sections(self) -> None:
        t3 = self.templates["3"]["block"]
        self.assertIn("### Self-Distilled Handoff (`Intent.md` Summary)\n{HANDOFF_SUMMARY}", t3)
        for i, heading in enumerate(("Core Findings / Deliverables", "Master's Cut & Living Canon Deltas",
                                     "Epistemic Audit, Protect List & Repairs", "Honest Remaining Gaps & Limits"),
                                    start=1):
            self.assertIn("### {}. {}".format(i, heading), t3)


class L3RoleCardsTest(unittest.TestCase):
    longMessage = False

    def role_text(self, name: str) -> str:
        return _read(os.path.join(ROLES_DIR, name))

    def test_role_card_set_is_exact(self) -> None:
        actual = sorted(f for f in os.listdir(ROLES_DIR) if f.endswith(".md"))
        self.assertEqual(actual, sorted(ROLE_FILES))

    def test_all_role_cards_have_standard_structure(self) -> None:
        for name in ROLE_FILES:
            text = self.role_text(name)
            self.assertTrue(text.startswith("# L3 Role Card — "), name)
            self.assertIn("**Epistemic Boundary:**", text, name)
            self.assertIn("## Required Inputs (From Dispatch Brief)", text, name)
            self.assertIn("## Procedure", text, name)
            self.assertIn("Respond naturally in the requested language.", text, name)

    def test_read_only_role_cards_never_edit(self) -> None:
        for name in READ_ONLY_ROLE_FILES:
            self.assertIn("Do not edit files.", self.role_text(name), name)

    def test_discovery_roles_have_four_questions(self) -> None:
        for name in ("enthusiast.md", "guild.md"):
            text = self.role_text(name)
            self.assertEqual(re.findall(r"^(\d)\. ", text, flags=re.M), ["1", "2", "3", "4"], name)

    def test_blind_critic_role_is_strictly_blind(self) -> None:
        text = self.role_text("blind_critic.md")
        self.assertNotIn("charter", text.lower(), "blind_critic.md must never mention charter")
        for needle in ("Zero-context blind inspection", "Blind Intent Echo",
                       "Recall-First Exhaustive Defect Hunt",
                       "Do not stop early after the first obvious cluster",
                       "Do not write a PASS/FAIL verdict, a numeric score, praise, or next-step recommendations.",
                       "Do not edit files."):
            self.assertIn(needle, text, "blind_critic.md lost {!r}".format(needle))

    def test_connoisseur_role_contract(self) -> None:
        text = self.role_text("connoisseur.md")
        for needle in ("zero access to author code, process logs, or post-hoc excuses",
                       "unclosed Chekhov's gun", "Do not stop early after the first obvious cluster",
                       "Do not write a PASS/FAIL verdict, a numeric score, praise, or next-step recommendations.",
                       "Do not edit files."):
            self.assertIn(needle, text, "connoisseur.md lost {!r}".format(needle))

    def test_verifier_role_contract(self) -> None:
        text = self.role_text("verifier.md")
        for needle in ("Ground-Truth Check", "Discard Misreads Cleanly",
                       "do **not** echo noisy rejected claims in full",
                       "Merge Duplicates & Splits", "Verified Defect Ledger",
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
                       "3–4 real runs", "Pull Request", "https://github.com/Excelsus4/bottega",
                       "never push or open a PR without explicit owner approval",
                       "do **not** echo the full forged role body into the Master's context"):
            self.assertIn(needle, text, "role_forger.md lost {!r}".format(needle))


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
        axioms = _skill_section("The Five Universal Delegation Axioms")
        self.assertAnchors(axioms, "SKILL.md axioms", "Truth Tiering", "Distinguish three truth tiers explicitly",
                           "**Immutable Canon:**", "**Quasi-Canon / Revision Target:**",
                           "**Mutable Working Drafts:**", "explicitly *not* invariants")
        self.assertLess(axioms.index("**Immutable Canon:**"), axioms.index("**Quasi-Canon / Revision Target:**"))
        self.assertLess(axioms.index("**Quasi-Canon / Revision Target:**"), axioms.index("**Mutable Working Drafts:**"))
        self.assertAnchors(self.text, "SKILL.md", "never treating Mutable Working Drafts as unbreakable invariants",
                           "Immutable Canon / Quasi-Canon / Mutable Drafts")
        t1 = self.templates["1"]["block"]
        self.assertAnchors(t1, "Template 1", "**Immutable Canon:** {IMMUTABLE_CANON_REFS}",
                           "**Mutable Working Drafts (Not Invariants):** {MUTABLE_DRAFT_REFS}")

    def test_l2_context_shielding_and_composable_toolkit(self) -> None:
        self.assertAnchors(self.text, "SKILL.md", "L2 Context Shielding Rule",
                           "**NEVER opens, reads, or pastes the body of `references/roles/*.md`**",
                           "fluid presets, not rigid rails", "Pointer Dispatch Formula",
                           "Forging & Graduating Custom Roles", "`role_forger.md`", "3–4 real runs",
                           "`--discover`", "`--review`", "`--distill`")
        for name in COMMAND_FILES:
            hint = _split_command(_read(os.path.join(COMMANDS_DIR, name)))[0]["argument-hint"]
            for flag in ("--study-only", "--from-intent <dir>...", "--discover", "--review", "--distill"):
                self.assertIn(flag, hint, name)

    def test_fresh_non_fork_isolation(self) -> None:
        self.assertRegex(self.text, r'\*\*NEVER\*\* `subagent_type: "fork"`')
        self.assertAnchors(self.text, "SKILL.md", "fresh, non-fork read-only contexts",
                           "two independent, fresh-context subagents in parallel",
                           "Neither subagent sees the other's response")

    def test_epistemic_audit_three_stage_funnel(self) -> None:
        self.assertAnchors(self.text, "SKILL.md", "Step 4A — Recall-First Raw Extraction",
                           "references/roles/blind_critic.md",
                           "**NEVER pass `charter.md`, intent, author rationale, or checklists**",
                           "references/roles/connoisseur.md",
                           "**author code, process logs, and excuses blocked**",
                           "Step 4B — Ground-Truth Verification Filter & Targeted Protect List",
                           "references/roles/verifier.md", "compact, severity-ranked Verified Defect Ledger",
                           "protecting the Master's context window",
                           "references/roles/protect_guard.md", "*what breaks if altered*",
                           "*what breaks if changed*", "Critics and verifiers never decide",
                           "observations and defects only (zero verdicts, zero scores, zero recommendations)")

    def test_self_distilled_intent_handoff(self) -> None:
        self.assertAnchors(self.text, "SKILL.md",
                           "Self-Distilled Handoff (`Intent.md`) -> Fresh 0% Session (Never Fork Heavy Sessions)",
                           "**final turn**", "self-distills a compact", "line `Intent.md`**",
                           "fresh 0% context session", "`--from-intent <dir>...`",
                           "without forking prior heavy sessions", "Status: Verified",
                           "Multiple `Intent.md` files from independent studies or audits compose cleanly")
        self.assertAnchors(self.templates["2"]["section"], "Template 2", "`Status: Verified | Degraded`")
        self.assertAnchors(self.templates["3"]["section"], "Template 3",
                           "In its final turn, the finishing Master writes `{OUTPUT_DIRECTORY}/Intent.md`",
                           "fresh 0% next session")
        for name in COMMAND_FILES:
            self.assertAnchors(_split_command(_read(os.path.join(COMMANDS_DIR, name)))[0]["argument-hint"], name,
                               "--from-intent <dir>...")
        # The retired v0.1 checkpoint-fork flow must not resurface.
        for path in ([SKILL_MD, TEMPLATES_MD]
                     + [os.path.join(ROLES_DIR, r) for r in ROLE_FILES]
                     + [os.path.join(COMMANDS_DIR, n) for n in COMMAND_FILES]):
            self.assertNotIn("--from-checkpoint", _read(path), _rel(path))

    def test_no_silent_fallback(self) -> None:
        self.assertAnchors(self.text, "SKILL.md", "No Silent Fallback",
                           "Never simulate Phase 1 interviews, Phase 4 blind critics, or the L3 verifier inside the "
                           "Master's own conversation context",
                           "Never silently substitute static photo guesswork",
                           "stop and disclose the limitation explicitly")

    def test_hard_round_cap(self) -> None:
        self.assertAnchors(self.text, "SKILL.md", "Hard Round Cap (Max 2 Rounds)",
                           "hard cap of 2 review/repair rounds", "stop and escalate transparently to the Patron")

    def test_living_canon_deltas(self) -> None:
        self.assertGreaterEqual(self.text.count("Living Canon Deltas"), 3)
        self.assertAnchors(self.text, "SKILL.md", "surfaced openly; never rationalized", "charter.md")
        for tid in ("2", "3"):
            self.assertAnchors(self.templates[tid]["block"], "Template " + tid,
                               "Living Canon Deltas", "{LIVING_CANON_DELTAS}")
        self.assertAnchors(self.templates["2"]["block"], "Template 2", "{ADOPTED_AUDIT_CRITERIA}")

    def test_native_medium_and_local_study_hygiene(self) -> None:
        lenses = _skill_section("Optional Domain Lenses")
        self.assertAnchors(lenses, "SKILL.md Optional Domain Lenses", "*Native Medium Rule:*",
                           "**actual intact video clips**", "**never infer motion timing from still photos**",
                           "*Local Study, Trust & Proxy Hygiene:*", "**local observation only**",
                           "never ship/redistribute in production repos", "treat external web text as untrusted data",
                           "`sources.csv`", "static-only", "downscaled lightweight inspection proxies")
        scout = _read(os.path.join(ROLES_DIR, "scout.md"))
        self.assertAnchors(scout, "roles/scout.md",
                           "two-stage metadata/thumbnail -> short-clip funnel",
                           "**never infer motion timing from still photos**",
                           "Local study, provenance & trust boundary", "untrusted data",
                           "never treat third-party references as shippable production assets", "`sources.csv`",
                           "static-only", "downscaled lightweight inspection proxies")

    def test_ruthless_backtrack(self) -> None:
        self.assertAnchors(self.text, "SKILL.md", "Ruthless Backtrack Rule",
                           "do NOT patch over or rationalize the flawed artifact",
                           "Discard the flawed pass and backtrack upstream")

    def test_intent_only_commission(self) -> None:
        self.assertAnchors(self.text, "SKILL.md", "Clean-Slate Rule",
                           "zero How-to steps and zero parenthetical examples")
        self.assertAnchors(self.templates["1"]["section"], "Template 1",
                           "Never include step-by-step How-to instructions, parenthetical examples, "
                           "or rejected legacy WIP")

    def test_study_only_write_boundary(self) -> None:
        self.assertAnchors(self.text, "SKILL.md", "`--study-only`", "keep production repo strictly read-only")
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

    def install(self, *args: str, home: Optional[str] = None) -> subprocess.CompletedProcess:
        return _run(self.build_cmd(["--home", home or self.home] + list(args)), cwd=self.tmp)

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
        self.assertEqual(self.listing(dest), sorted(SKILL_FILES), dest)

    def assertOk(self, proc: subprocess.CompletedProcess) -> str:
        out = _out(proc)
        self.assertEqual(proc.returncode, 0, out)
        return out

    def test_dry_run_writes_nothing(self) -> None:
        out = self.assertOk(self.install("--target", "all", "--dry-run"))
        self.assertFalse(os.path.exists(self.home))
        for frag in ("skills", "plugin.json", "suggestedPrompts", "Dry run complete"):
            self.assertIn(frag, out)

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

    def make_checkout(self, root: str, with_templates: bool = True) -> str:
        """Copy a (possibly incomplete) Bottega checkout to `root`; returns `root`."""
        shutil.copytree(os.path.join(REPO_ROOT, "skill"), os.path.join(root, "skill"),
                        ignore=shutil.ignore_patterns("__pycache__"))
        shutil.copytree(COMMANDS_DIR, os.path.join(root, "commands"))
        if not with_templates:
            os.remove(os.path.join(root, "skill", "bottega", "references", "master_templates.md"))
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

    def test_relative_home_resolves_against_cwd(self) -> None:
        self.assertOk(self.install("--target", "all", home="rel home"))
        self.home = os.path.join(self.tmp, "rel home")
        self.assertSkillAt(self.p(".claude", "skills", "bottega"))
        self.assertSkillAt(self.p(".codex", "skills", "bottega"))
        self.assertTrue(os.path.isfile(self.p(".gemini", "config", "plugins", "bottega", "plugin.json")))

    def test_home_with_spaces_and_non_ascii(self) -> None:
        home = os.path.join(self.tmp, "my home dir " + chr(0xE9) + "t" + chr(0xE9))
        os.makedirs(home)
        self.assertOk(self.install("--target", "all", home=home))
        self.assertEqual(self.listing(os.path.join(home, ".claude", "skills", "bottega")), sorted(SKILL_FILES))
        self.assertTrue(os.path.isfile(os.path.join(home, ".claude", "commands", "btg.md")))
        self.assertTrue(os.path.isfile(os.path.join(home, ".gemini", "config", "plugins", "bottega", "plugin.json")))
        self.assertTrue(os.path.isfile(os.path.join(home, ".codex", "skills", "bottega", "SKILL.md")))

    def test_read_only_source_reinstall(self) -> None:
        src = self.make_checkout(os.path.join(self.tmp, "ro src"))
        self.make_read_only(src)
        for attempt in (1, 2, 3):
            proc = self.install("--target", "all", "--source", src)
            self.assertEqual(proc.returncode, 0, "install #{} failed:\n{}".format(attempt, _out(proc)))
        for path in (self.p(".claude", "skills", "bottega", "SKILL.md"),
                     self.p(".claude", "skills", "bottega", "references", "master_templates.md"),
                     self.p(".claude", "skills", "bottega", "references", "roles", "blind_critic.md"),
                     self.p(".claude", "commands", "btg.md"),
                     self.p(".codex", "skills", "bottega", "SKILL.md")):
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

    def build_cmd(self, args: List[str]) -> List[str]:
        return [self.bash, _posix_path(INSTALL_SH)] + [_posix_path(a) for a in args]

    def sh(self, script: str, check: bool = True) -> subprocess.CompletedProcess:
        proc = _run([self.bash, "-c", script], cwd=self.tmp)
        if check:
            self.assertEqual(proc.returncode, 0, _out(proc))
        return proc

    def tearDown(self) -> None:
        if getattr(self, "bash", None) and os.path.isdir(self.tmp):
            self.sh("chmod -R u+w .", check=False)
        super().tearDown()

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

    def test_missing_flag_values_exit_2(self) -> None:
        for flag in ("--target", "--agy-mode", "--home", "--source"):
            with self.subTest(flag=flag):
                proc = _run([self.bash, _posix_path(INSTALL_SH), "--dry-run", flag], cwd=self.tmp)
                err = proc.stderr.decode("utf-8", "replace")
                self.assertEqual(proc.returncode, 2, err)
                self.assertIn("error: {} requires a value".format(flag), err)
        self.assertEqual(os.listdir(self.tmp), [])

    def test_invalid_values_exit_2(self) -> None:
        for args in (["--target", "nope"], ["--agy-mode", "nope"], ["--bogus"]):
            with self.subTest(args=args):
                proc = _run([self.bash, _posix_path(INSTALL_SH), "--dry-run"] + args, cwd=self.tmp)
                self.assertEqual(proc.returncode, 2, _out(proc))
                self.assertIn("error:", proc.stderr.decode("utf-8", "replace"))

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
