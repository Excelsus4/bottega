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
TEMPLATES_MD = os.path.join(SKILL_DIR, "references", "prompt_templates.md")
COMMANDS_DIR = os.path.join(REPO_ROOT, "commands")
PLUGIN_JSON = os.path.join(REPO_ROOT, ".claude-plugin", "plugin.json")
MARKETPLACE_JSON = os.path.join(REPO_ROOT, ".claude-plugin", "marketplace.json")
INSTALL_PS1 = os.path.join(REPO_ROOT, "tools", "install.ps1")
INSTALL_SH = os.path.join(REPO_ROOT, "tools", "install.sh")
IS_WINDOWS = os.name == "nt"
BOM = b"\xef\xbb\xbf"
PLUGIN_FIELDS = ("name", "displayName", "version", "description", "suggestedPrompts")
EXPECTED_VERSION = "0.1.0"
EXPECTED_DESCRIPTION = ("Self-deriving craft workshop: enthusiast and guild discovery, director cut, "
                        "native reference study, staged craft, and dual blind review.")
EXPECTED_PROMPTS = [
    "Run a Bottega reference study before I start building this asset",
    "Use Bottega to derive domain standards, gather references, and build with dual blind review",
    "Start a Bottega workshop session with clean discovery and a forkable study checkpoint",
]
SKILL_FILES = ("SKILL.md", "references/prompt_templates.md")
COMMAND_FILES = ("bottega.md", "btg.md")
TEMPLATE_IDS = ("1", "2A", "2B", "3", "4", "5A", "5B", "6")
# Templates sent to isolated fresh-context L3 subagents (interviews, scouts, critics).
DELEGATED_TEMPLATE_IDS = ("2A", "2B", "4", "5A", "5B")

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
    m = re.match(r"^---\n(.*?)\n---\n(.*)$", text, re.S)
    assert m, "command file must start with a YAML frontmatter block"
    meta = {}
    for line in m.group(1).splitlines():
        k, _, v = line.partition(":")
        meta[k.strip()] = v.strip()
    return meta, m.group(2)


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
        self.assertIn("(./references/prompt_templates.md)", text)
        targets = re.findall(r"\]\((\./[^)#\s]+)\)", text)
        self.assertTrue(targets)
        for target in targets:
            self.assertTrue(os.path.isfile(os.path.join(SKILL_DIR, target)), target)

    def test_no_absolute_or_parent_links(self) -> None:
        for path in (SKILL_MD, TEMPLATES_MD):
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
            self.assertTrue(meta.get("description"), name)
            self.assertIn("--study-only", meta.get("argument-hint", ""), name)
            self.assertIn("`bottega` skill", body, name)
            self.assertIn("skill/bottega/SKILL.md", body, name)
            self.assertIn("$ARGUMENTS", body, name)
            bodies.append(body)
        # The short alias must execute exactly the same instructions as the full command.
        self.assertEqual(bodies[0], bodies[1])
        self.assertIn("/bottega", _split_command(_read(os.path.join(COMMANDS_DIR, "btg.md")))[0]["description"])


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
        self.assertEqual(sorted(self.templates), sorted(TEMPLATE_IDS))

    def test_used_placeholders_match_legend(self) -> None:
        legend_tokens = set(PLACEHOLDER_RE.findall(self.legend))
        used = set()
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

    def test_skill_placeholders_documented(self) -> None:
        legend_tokens = set(PLACEHOLDER_RE.findall(self.legend))
        used = set(PLACEHOLDER_RE.findall(_read(SKILL_MD)))
        self.assertTrue(used)
        self.assertEqual(sorted(used - legend_tokens), [], "SKILL.md placeholders missing from legend")

    def test_skill_references_every_template(self) -> None:
        text = _read(SKILL_MD)
        for tid in TEMPLATE_IDS:
            self.assertRegex(text, r"Template {}\b".format(tid))

    def test_delegated_prompts_localize(self) -> None:
        for tid in DELEGATED_TEMPLATE_IDS:
            self.assertTrue(self.templates[tid]["block"].startswith("Respond in {USER_LANGUAGE}.\n"), tid)

    def test_template1_commission_fields(self) -> None:
        t1 = self.templates["1"]["block"]
        fields = re.findall(r"^- \*\*([^*]+):\*\* \{[A-Z_]+\}$", t1, flags=re.M)
        self.assertEqual(fields, ["Subject", "Mode", "Target Context & Scale", "Authoritative Canon",
                                  "Hard Constraints & Output Boundary"])

    def test_interviews_have_four_questions(self) -> None:
        for tid in ("2A", "2B"):
            block = self.templates[tid]["block"]
            self.assertEqual(re.findall(r"^(\d)\. ", block, flags=re.M), ["1", "2", "3", "4"], tid)
            self.assertIn('"{SUBJECT}"', block, tid)
            self.assertIn("Do not edit files.", block, tid)

    def test_template3_charter_fields(self) -> None:
        t3 = self.templates["3"]["block"]
        for field in ("Core Tension", "Adopted for Target Reality", "Cut (Blunt Rationale)",
                      "Canon Contradictions & Living Canon Deltas", "Locked Pass Order & Stripped-View Gates",
                      "Exploration Axes for Native-Medium Reference Study"):
            self.assertIn("**{}".format(field), t3)

    def test_template6_report_sections(self) -> None:
        t6 = self.templates["6"]["block"]
        for i, heading in enumerate(("Core Findings / Deliverables", "Master's Cut & Living Canon Deltas",
                                     "Dual Blind Review & Repairs", "Honest Remaining Gaps & Limits"), start=1):
            self.assertIn("### {}. {}".format(i, heading), t6)


# ---------------------------------------------------------------------------
# 3. core Bottega contract anchors
# ---------------------------------------------------------------------------
class BottegaContractTest(unittest.TestCase):
    def setUp(self) -> None:
        self.text = _read(SKILL_MD)
        self.templates = _templates()

    def assertAnchors(self, haystack: str, label: str, *needles: str) -> None:
        for needle in needles:
            self.assertIn(needle, haystack, "{} lost contract anchor {!r}".format(label, needle))

    def test_fresh_non_fork_isolation(self) -> None:
        self.assertRegex(self.text, r'\*\*NEVER\*\* `subagent_type: "fork"`')
        self.assertAnchors(self.text, "SKILL.md", "strictly non-fork",
                           "two independent, fresh-context subagents in parallel",
                           "Neither subagent sees the other's response")
        self.assertAnchors(self.templates["2A"]["section"], "Template 2A",
                           "isolated fresh-context subagent with zero conversation history")
        self.assertAnchors(self.templates["2B"]["section"], "Template 2B", "zero shared context with Subagent A")
        self.assertAnchors(self.templates["5B"]["section"], "Template 5B", "zero shared context with Critic A")

    def test_no_silent_fallback(self) -> None:
        self.assertAnchors(self.text, "SKILL.md", "No Silent Fallback",
                           "Never simulate Phase 1 interviews or Phase 5 blind critics inside the Master's own "
                           "conversation context",
                           "Never silently substitute static photo guesswork",
                           "stop and disclose the limitation explicitly")

    def test_living_canon_deltas(self) -> None:
        self.assertGreaterEqual(self.text.count("Living Canon Deltas"), 3)
        self.assertAnchors(self.text, "SKILL.md", "never rationalize obsolete legacy hacks as lore",
                           "charter.md", "`--from-checkpoint <dir>`")
        for tid in ("3", "6"):
            self.assertAnchors(self.templates[tid]["block"], "Template " + tid,
                               "Living Canon Deltas", "{LIVING_CANON_DELTAS}")
        self.assertAnchors(self.templates["3"]["block"], "Template 3", "{ADOPTED_AUDIT_CRITERIA}")

    def test_native_medium_rule(self) -> None:
        self.assertAnchors(self.text, "SKILL.md", "Match the Medium to the Craft (Hard Rule)",
                           "actual video clips preserved intact",
                           "Never extrapolate motion timing, spacing, or overlap from static photos.",
                           "Local Study, Provenance & Trust Boundary",
                           "downscaled lightweight inspection proxies")
        self.assertAnchors(self.templates["4"]["block"], "Template 4", "{NATIVE_MEDIUM}",
                           "two-stage funnel", "never infer motion timing from still photos",
                           "Local study, provenance & trust boundary", "sources.csv")

    def test_ruthless_backtrack(self) -> None:
        self.assertAnchors(self.text, "SKILL.md", "Ruthless Backtrack Rule",
                           "do NOT patch over or rationalize the flawed artifact",
                           "backtrack to the upstream stage")

    def test_critics_defect_only_no_verdict_no_score(self) -> None:
        self.assertAnchors(self.text, "SKILL.md", "reporting defects only (never critic verdicts or scores)",
                           "NEVER pass `charter.md`",
                           "zero PASS/FAIL verdict, zero score, zero recommendations",
                           "Critics only find defects", "Hard Round Cap (Max 2 Rounds)")
        for tid in ("5A", "5B"):
            block = self.templates[tid]["block"]
            self.assertAnchors(block, "Template " + tid,
                               "Do not write a PASS/FAIL verdict, a numeric score, praise, or next-step recommendations.",
                               "Do not edit files.", "{ARTIFACT_PATHS}")
        self.assertAnchors(self.templates["5A"]["section"], "Template 5A",
                           "ZERO checklists, ZERO parenthetical examples, ZERO prior rationale")
        self.assertNotIn("{ADOPTED_AUDIT_CRITERIA}", self.templates["5A"]["block"],
                         "the blind Defect Hunter must not receive the adopted checklist")

    def test_intent_only_commission(self) -> None:
        self.assertAnchors(self.text, "SKILL.md", "Clean-Slate Rule", "zero How-to steps, zero parenthetical examples")
        self.assertAnchors(self.templates["1"]["section"], "Template 1",
                           "Never include step-by-step How-to instructions, parenthetical examples, "
                           "or rejected legacy WIP")

    def test_study_only_write_boundary(self) -> None:
        self.assertAnchors(self.text, "SKILL.md", "`--study-only`",
                           "keep production repository files strictly read-only", "Study-Only Exit")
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
        for need in ("skill/bottega/SKILL.md", "skill/bottega/references/prompt_templates.md",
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
        self.assertEqual(_read_bytes(self.p(".codex", "skills", "bottega", "references", "prompt_templates.md")),
                         _read_bytes(TEMPLATES_MD))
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

    def test_home_with_spaces_and_non_ascii(self) -> None:
        home = os.path.join(self.tmp, "my home dir " + chr(0xE9) + "t" + chr(0xE9))
        os.makedirs(home)
        self.assertOk(self.install("--target", "all", home=home))
        self.assertEqual(self.listing(os.path.join(home, ".claude", "skills", "bottega")), sorted(SKILL_FILES))
        self.assertTrue(os.path.isfile(os.path.join(home, ".claude", "commands", "btg.md")))
        self.assertTrue(os.path.isfile(os.path.join(home, ".gemini", "config", "plugins", "bottega", "plugin.json")))
        self.assertTrue(os.path.isfile(os.path.join(home, ".codex", "skills", "bottega", "SKILL.md")))

    def test_read_only_source_reinstall(self) -> None:
        src = os.path.join(self.tmp, "ro src")
        shutil.copytree(os.path.join(REPO_ROOT, "skill"), os.path.join(src, "skill"),
                        ignore=shutil.ignore_patterns("__pycache__"))
        shutil.copytree(COMMANDS_DIR, os.path.join(src, "commands"))
        self.make_read_only(src)
        for attempt in (1, 2, 3):
            proc = self.install("--target", "all", "--source", src)
            self.assertEqual(proc.returncode, 0, "install #{} failed:\n{}".format(attempt, _out(proc)))
        for path in (self.p(".claude", "skills", "bottega", "SKILL.md"),
                     self.p(".claude", "skills", "bottega", "references", "prompt_templates.md"),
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
        src = os.path.join(self.tmp, "src")
        shutil.copytree(os.path.join(REPO_ROOT, "skill"), os.path.join(src, "skill"),
                        ignore=shutil.ignore_patterns("__pycache__"))
        shutil.copytree(COMMANDS_DIR, os.path.join(src, "commands"))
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
        self.assertNotIn("set -euo pipefail", out)


if __name__ == "__main__":
    unittest.main()
