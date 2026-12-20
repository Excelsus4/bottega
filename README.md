<div align="center">

<p align="center">
  <img src="https://upload.wikimedia.org/wikipedia/commons/3/3a/Color_olivi_%28BM_1948%2C0410.4.204%29.jpg" height="220" alt="Color Olivi: A Renaissance Painter's Bottega — published by Philip Galle, after Jan van der Straet (Stradanus), c. 1590" />
  &nbsp;&nbsp;
  <img src="https://upload.wikimedia.org/wikipedia/commons/c/c0/Giorgio_Vasari_-_St_Luke_Painting_the_Virgin_-_WGA24311.jpg" height="220" alt="Saint Luke Painting the Virgin — Giorgio Vasari, c. 1565" />
  &nbsp;&nbsp;
  <img src="https://upload.wikimedia.org/wikipedia/commons/b/bc/Andrea_del_Verrocchio%2C_Leonardo_da_Vinci_-_Baptism_of_Christ_-_Uffizi.jpg" height="220" alt="The Baptism of Christ — Verrocchio and young Leonardo da Vinci, c. 1475" />
</p>

# 🏛️ Bottega

### *An intent-preserving delegation philosophy: pass intent instead of procedures, shield L2 context with L3 role cards, audit with full active verification tools, and hand off via self-distilled `Intent.md`.*

<p>
  <a href="./README.md"><strong>English</strong></a> · <a href="./README.ko.md">한국어</a>
</p>

<p>
  <img src="https://img.shields.io/badge/Core_Footprint-100%25_Plain--Text-8E2F21?style=for-the-badge" alt="100% Plain-Text Toolkit" />
  <img src="https://img.shields.io/badge/Core_Dependencies-Zero-5C4E3F?style=for-the-badge" alt="Zero Core Dependencies" />
  <img src="https://img.shields.io/badge/Architecture-L2%2FL3_Role_Toolkit-2F5D62?style=for-the-badge" alt="L2/L3 Role Toolkit" />
  <img src="https://img.shields.io/badge/Agents-Claude_Code_%7C_Antigravity_%7C_Codex-B83B2A?style=for-the-badge" alt="Claude Code, Antigravity, Codex CLI" />
</p>

> *"Bottega" (Italian) is the Renaissance master's workshop — where a director holds the artistic reins while apprentices study primary reality, test every pass without excuses, and pass living craft down to the next bench.*
>
> **Bottega** (`/bottega`, `/btg`) is a plain-text, zero-dependency delegation toolkit that keeps craft intent intact across multi-agent sessions — separating L2 direction from standalone L3 role cards (`references/roles/*.md`) with zero rigid form templates, zero arbitrary round caps, and full active verification tools for critics.

</div>

---

## 🔥 The Problem: Neutral Prompts Average Out; Over-Prescribed Procedures Kill Deep Thinking

Whenever you delegate work where **craft intent, taste, or real-world trade-offs** matter — game systems, narrative, visual/motion design, UX, architecture, or deep audits — four failure modes show up repeatedly:

1. **Textbook Averaging:** Neutral prompts (*"design X"*, *"write Y"*) pull strong models toward dry boilerplate with weak conviction.
2. **Checklist Theater:** Pasting step-by-step How-to manuals, rigid templates, or arbitrary numbers turns deep thinking into box-ticking — models fill empty sections (even inventing pointless cuts) instead of thinking from craft reality.
3. **Handcuffed Critics:** Confusing *author-bias isolation* with *tool denial* locks critics into author-picked static screenshots, letting macro scale or runtime failures pass undetected across dozens of rounds.
4. **Context Decay:** Forking a bloated thread triggers compaction that washes away hard-won craft taste and counterexamples.

---

## 💡 Core Principles

1. **Intent Over Procedure:** Give strong models only *what matters*, *real target context and scale*, *hard constraints*, and *questions that elicit craft judgment* — never How-to procedures, arbitrary numbers, or parenthetical example lists. If a section or cut has no real intent behind it, leave it out.
2. **L2 Context Shielding:** Standalone L3 role cards live under [`skill/bottega/references/roles/`](./skill/bottega/references/roles/). The Master (L2) reads **only** each card's 3-line YAML frontmatter (`role`, `inputs`, `withheld`) and dispatches isolated L3 subagents by file path — keeping heavy recall-first audit instructions out of L2's own thinking. Pick only the lenses a task needs, or forge a custom local card with `role_forger.md`.
3. **Two Isolated Minds Before Building:** Run **Enthusiast** (`enthusiast.md`: what genuinely thrills devotees and breaks trust) and **Master Guild** (`guild.md`: what disciplines belong in the room, non-negotiables, pass order, rough-first checks) in separate fresh contexts, then synthesize for actual target scale and constraints.
4. **Primary References, Rough-First, Ruthless Backtrack & Attack the Premise:** Keep broad reference hunting inside an isolated `scout.md` in the **native medium** (real photography/masterworks for static visuals; **intact video clips** for motion — never infer motion timing, smoothness, or contact from stills, split frames, or contact sheets). Validate macro scale, structure, and silhouette in a low-detail rough inside the real target environment first; when an upstream structural or scale flaw appears, discard the flawed pass and backtrack instead of patching over it. **Attack the Premise:** when two repair passes sharing one premise fail the same check, stop patching — write that shared premise in one sentence and run a direct falsification check on it before attempting a third fix.
5. **Epistemic Audit — Block Author Bias, Never Block Verification Tools:**
   - **Withhold ONLY contamination:** Keep author code, process logs, and post-hoc excuses away from critics (plus canon, intent, checklists, and sibling metadata from `blind_critic.md`).
   - **Grant FULL active verification tools:** Never trap critics inside author-picked static screenshots. Give them live engine/runtime execution, free camera or state capture, actual project specs/scale/data (for domain critics), intact video for motion, and external commercial-standard benchmarking. Not editing production files never means forbidding active inspection.
   - **Recall-First Extract → Isolated L3 Verify → Master Arbitrate:** Parallel fresh critics (`blind_critic.md`, `connoisseur.md`, `protect_guard.md`, or forged domain lenses) run in isolated contexts so defect hunting and strength protection never dilute each other (observable evidence only — zero verdicts, scores, praise, or unsolicited fixes). An isolated `verifier.md` (cross-model preferred) checks every raw defect, Blind Intent Echo filler claim, and Protect-List strength claim against ground truth, discards misreads and generic flattery cleanly, merges duplicates, and hands L2 one compact **Verified Ledger** (verified defects + verified strengths to preserve).
   - **Quality-First Convergence:** Never impose premature round caps — continue while real defects converge (re-checking Protect-List survival on post-edit rounds), and backtrack or escalate honestly if the same structural flaw recurs or repairs stall.
6. **Self-Distilled `Intent.md` Handoff:** Never fork a context-heavy session into a new stage. Distill a concise `Intent.md` directly from live memory — capturing lived taste, concrete counterexamples, protected strengths, and open seams — so a fresh 0% session can take over cleanly.
7. **No Silent Fallback & User Language:** Never simulate isolated discovery, blind critics, or the verifier inside L2's own context, and never substitute split frames or stills when native video tools are unavailable — stop and disclose limits explicitly. Render all human-facing prose, interviews, handoffs, and reports naturally in the user's language while keeping file paths, symbols, and verbatim citations unchanged.

<p align="center">
  <img src="./assets/architecture.svg" alt="Bottega v0.3 Intent-Preserving Delegation Toolkit Architecture Diagram" width="640" />
</p>

---

## 🎯 When to Use Bottega (and When Not To)

- **Use Bottega** for intent-heavy design, craft, narrative, visual/motion, architecture, or deep multi-lens audit work where AI averaging, checklist theater, or author bias undermines quality.
- **Use only what you need:** Run the full workshop from discovery to self-distilled handoff, or invoke just the audit lenses (`blind_critic` + `connoisseur` + `verifier`) on an existing work, or study references first and hand off via `Intent.md`.
- **Skip Bottega** for routine bug fixes, mechanical checks, targeted refactoring, pre-build problem disambiguation and Go / Conditional Go / Pilot-First / No-Go counsel ([Sinopia](https://github.com/Excelsus4/sinopia)), cross-domain divergent brainstorming ([Sfumato](https://github.com/Excelsus4/sfumato)), multi-stakeholder arbitration ([Senato](https://github.com/Excelsus4/senato)), or post-build plain-language situation QA ([Sprezzatura](https://github.com/Excelsus4/sprezzatura)).

---

## 🚀 Installation & Usage (100% Plain-Text Toolkit · Zero Core Dependencies)

Everything Bottega needs lives under [`skill/bottega/`](./skill/bottega/) as inspectable plain-text Markdown *(optional native video studies and motion audits additionally require a video-capable model/host inspecting intact clips directly; if unavailable, Bottega discloses that limit instead of faking motion review with split frames)*:
- [`SKILL.md`](./skill/bottega/SKILL.md) — **pure L2 philosophy & invariants** (zero rigid templates, zero arbitrary caps)
- [`references/roles/`](./skill/bottega/references/roles/) — **8 standalone L3 role cards** dispatched by path so their instructions never pollute L2: `enthusiast.md`, `guild.md`, `scout.md`, `blind_critic.md`, `connoisseur.md`, `verifier.md`, `protect_guard.md`, and `role_forger.md`

```bash
# Claude Code (one-step marketplace install, v2.1.275+)
/plugin install bottega --marketplace Excelsus4/bottega
```

```bash
git clone https://github.com/Excelsus4/bottega.git && cd bottega

# macOS / Linux / Git Bash
bash tools/install.sh --dry-run
bash tools/install.sh --target claude                # claude | agy | codex | all | auto
bash tools/install.sh --target agy --agy-mode plugin # default for agy (or --agy-mode skill)
```

```powershell
# Windows PowerShell 5.1+ (use pwsh for PowerShell 7)
powershell -ExecutionPolicy Bypass -File tools\install.ps1 -DryRun
powershell -ExecutionPolicy Bypass -File tools\install.ps1 -Target all
```

<details>
<summary>Manual copy alternative (no installer script)</summary>

Run from the repository root (prefer `tools/install.sh` / `tools/install.ps1` for staged swap with rollback and unrelated-command checks):

```bash
for f in LICENSE skill/bottega/SKILL.md \
  skill/bottega/references/roles/enthusiast.md \
  skill/bottega/references/roles/guild.md \
  skill/bottega/references/roles/scout.md \
  skill/bottega/references/roles/blind_critic.md \
  skill/bottega/references/roles/connoisseur.md \
  skill/bottega/references/roles/verifier.md \
  skill/bottega/references/roles/protect_guard.md \
  skill/bottega/references/roles/role_forger.md \
  commands/bottega.md commands/btg.md; do
  test -f "$f" || { echo "Run from a complete bottega repo root (missing $f)"; exit 1; }
done

# Claude Code (+ /bottega and /btg slash commands)
mkdir -p ~/.claude/skills ~/.claude/commands
rm -rf ~/.claude/skills/bottega && cp -r skill/bottega ~/.claude/skills/bottega && cp LICENSE ~/.claude/skills/bottega/LICENSE
cp -i commands/bottega.md commands/btg.md ~/.claude/commands/

# Antigravity (agy) — skill mode (use tools/install.* for native plugin mode)
mkdir -p ~/.gemini/config/skills
rm -rf ~/.gemini/config/skills/bottega && cp -r skill/bottega ~/.gemini/config/skills/bottega && cp LICENSE ~/.gemini/config/skills/bottega/LICENSE

# Codex CLI
mkdir -p ~/.codex/skills
rm -rf ~/.codex/skills/bottega && cp -r skill/bottega ~/.codex/skills/bottega && cp LICENSE ~/.codex/skills/bottega/LICENSE
```

</details>

> **Invocation by host:** Claude Code marketplace installs register `/bottega:bottega` and `/bottega:btg` (while local `~/.claude/commands/` installs register `/bottega` and `/btg`), Antigravity exposes `/bottega`, and Codex CLI invokes the `bottega` skill directly.

### Usage Examples

Open your coding agent in your target workspace and state your intent naturally:

```text
/bottega Run a read-only Bottega review on docs/design-rfc.md and prototypes/onboarding/ against docs/product-principles.md
/btg Study real references and commercial benchmarks for a dense telemetry dashboard, then distill Intent.md under ../studies/dashboard-redesign/ without editing repo files
/btg Continue from ../studies/dashboard-redesign/Intent.md in a fresh session and build the low-detail rough inside the target app layout first
```

### Local Verification (Development)

The repository test suite uses Python 3.9+ standard library (`unittest`) only:

```bash
python3 -m unittest tools/test_tools.py -v
```

---

## 🧩 Companion Tools & Design Lineage

Bottega joins the **Renaissance Craft Suite** of zero-dependency agent skills and standalone seeds — each applying clean context boundaries to a distinct stage of thinking and building:

| Tool | Stage | Isolation Axis | Focus |
|---|---|---|---|
| **[Sinopia](https://github.com/Excelsus4/sinopia)** (`v2.0`, `/sinopia`, `/snp`) | **Pre-build** | Vertical *(register isolation)* | Problem disambiguation, verified vocabulary (`--reframe`), isolated specialist inquiry, Go / Conditional Go / Pilot-First / No-Go & sharpened prompt |
| **[Sfumato](https://github.com/Excelsus4/sfumato)** (`v3.0`, `/sfumato`, `/sfm`) | **Divergence** | Horizontal *(domain isolation)* | Dual-track cross-domain ideation (Direct Anchor + Explicit + Blind) breaking LLM homogenization |
| **[Senato](https://github.com/Excelsus4/senato)** (`/senato`, `/snt`) | **Arbitration** | Stakeholder *(evidence isolation)* | Multi-seat trade-off deliberation with asymmetric evidence & preserved dissent |
| **Bottega** (`/bottega`, `/btg`, *this repo*) | **Delegation & Craft** | Workshop *(L2/L3 role-card & stage isolation)* | Intent-preserving delegation: dual discovery, active-tool epistemic audit + Protect List, Attack-the-Premise gate, self-distilled `Intent.md` handoff |
| **[Sprezzatura](https://github.com/Excelsus4/sprezzatura)** (`v2.0`, `/sprezzatura`, `/spz`) | **Post-build QA** | Situation *(probe vs. verifier)* | Plain-language situation QA audit catching failures that pass local tests |
| **[Studiolo](https://github.com/Excelsus4/studiolo)** *(standalone seeds)* | **Dialogue & Study** | Prompt-only *(zero install)* | Copy-pasteable dialogue seeds, high-density prompts, and field-tested thinking tools |

Licensed under the [MIT License](./LICENSE). All Renaissance workshop artworks above are Public Domain via Wikimedia Commons.
