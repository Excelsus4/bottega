<div align="center">

<p align="center">
  <img src="https://upload.wikimedia.org/wikipedia/commons/3/3a/Color_olivi_%28BM_1948%2C0410.4.204%29.jpg" height="220" alt="Color Olivi: A Renaissance Painter's Bottega — Philip Galle, after Jan van der Straet (Stradanus), c. 1590" />
  &nbsp;&nbsp;
  <img src="https://upload.wikimedia.org/wikipedia/commons/c/c0/Giorgio_Vasari_-_St_Luke_Painting_the_Virgin_-_WGA24311.jpg" height="220" alt="Saint Luke Painting the Virgin — Giorgio Vasari, c. 1565" />
  &nbsp;&nbsp;
  <img src="https://upload.wikimedia.org/wikipedia/commons/b/bc/Andrea_del_Verrocchio%2C_Leonardo_da_Vinci_-_Baptism_of_Christ_-_Uffizi.jpg" height="220" alt="The Baptism of Christ — Verrocchio and young Leonardo da Vinci, c. 1475" />
</p>

# 🏛️ Bottega

### *An intent-preserving delegation philosophy: derive standards from two minds, cut like a director, audit blind, and hand off via self-distilled `Intent.md`.*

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
> **Bottega** (`/bottega`, `/btg`) is a composable, zero-dependency delegation toolkit for frontier agents — **pure plain-text L2 orchestration physically separated from 8 standalone L3 role presets (`roles/*.md`), atomic modes (`--discover`, `--review`, `--distill`), custom role forging (`role_forger.md`), and final-turn self-distilled `Intent.md` handoffs to fresh 0% sessions.**

</div>

---

## 🔥 The Problem: Neutral Prompts Unlock Textbook Averages; Heavy Checklists Trigger Box-Ticking

Whenever you delegate work where **craft intent, human taste, or domain trade-offs** matter — game systems, narrative writing, visual or motion design, UX, architecture, or deep audits — frontier models fail in three predictable ways:

1. **Textbook Averaging (Under-Directed):** Asking neutrally (*"design X"*, *"write Y"*) activates dry tutorial and corporate-spec distributions, producing plausible-looking filler with no conviction.
2. **Checklist Theater (Over-Prescribed):** Pasting a 100-line How-to manual packed with parenthetical examples causes strong models to stop thinking deeply and mechanically tick off your examples.
3. **Context Decay & Excuse Generation (Long-Thread Drift):** Forking a context-full research session triggers auto-compaction that silently dilutes original intent — while asking an author *"why did you include this?"* only produces eloquent post-hoc rationalizations for AI slop.

---

## 💡 Why It Works: Dual-Distribution Activation (Critics × Audience)

Film criticism has separated **Critics** (craft, structure, discipline) from **Audiences** (passion, emotional thrill, fan dealbreakers) for decades — because either axis alone fails (*pure specialists build lifeless tech demos; pure fans build incoherent indulgence*).

In an LLM, asking those two questions in **separate fresh contexts before work begins** acts as two orthogonal latent-space retrieval keys:
- **The Enthusiast Lens** unlocks millions of passionate reviews, essays, and fandom dissections where real humans articulated *what made their heart race* and *what shattered immersion*.
- **The Master Guild Lens** unlocks practitioner talks, making-of interviews, and post-mortems where senior teams explained *what each discipline guards* and *in what order passes lock*.

The **Master** then cuts both wishlists against real constraints — unlocking human-studio conviction across **any** domain without maintaining brittle per-domain rulebooks.

---

## 🏛️ How Bottega Works: L2 Context Shielding + Composable L3 Role Presets

**Bottega** physically separates **L2 orchestration** from **L3 role prompt cards (`references/roles/*.md`)**:
- **L2 Context Shielding:** The **Master (L2 orchestrator)** NEVER opens or pastes L3 role prompt text into its own context — it dispatches isolated L3 subagents with a 3-line pointer naming the role card path and exact allowed inputs. That keeps obsessive defect-hunting or high-volume scouting rhetoric from distorting the Master's own directorial judgment.
- **Presets, Not Rigid Rails:** Pick only the L3 presets your task needs (run a Full Workshop, `--study-only`, `--from-intent <dir>...`, or one-line atomic modes `--discover`, `--review`, `--distill`), or dispatch **`roles/role_forger.md`** to forge a custom local L3 role card for a novel domain angle. *(Custom roles proven across 3–4 real runs can be proposed upstream via a Pull Request to `Excelsus4/bottega` with owner approval.)*

<p align="center">
  <img src="./assets/architecture.svg" alt="Bottega v0.2 Intent-Preserving Delegation Workshop Architecture Diagram" width="100%" />
</p>

> **Entry — Minimal Patron Commission *(Intent Only & 3-Tier Truth)*:** Pass ONLY *what matters*, *real target context & scale*, *truth-tiered inputs* (**Immutable Canon** vs. **Quasi-Canon Revision Target** vs. **Mutable Working Drafts** so rough numbers never masquerade as invariants), and *hard constraints* — **zero How-to steps, zero parenthetical examples, zero rejected legacy WIP**. Run `--study-only` for research/audits, or `--from-intent <dir>...` to start a fresh 0% build directly at Phase 3 from one or more verified handoff folders (`Intent.md` + `charter.md`).

1. **Phase 1 — Dual-Lens Discovery *(2 Isolated Fresh Interviews in Parallel)*:**
   - **Enthusiast / Audience Lens:** Surfaces what makes devotees care, what thrills when done right, what breaks trust when done wrong, and where bold stylization works.
   - **Master Guild / Specialist Lens:** Surfaces which disciplines belong in the room, what each specialist refuses to compromise on, pass lock order, and stripped-down intermediate checks.
2. **Phase 2 — Master's Cut (`charter.md`):**
   - The Master pushes back unsentimentally against both wishlists using real constraints — explicitly recording **Adopted**, **Cut (with blunt rationale)**, **Canon Contradictions**, proposed **Living Canon Deltas**, **Pre-Committed Intent**, and `{ADOPTED_AUDIT_CRITERIA}` in `charter.md`.
3. **Phase 3 — Grounded Study or Staged Execution (+ Ruthless Backtrack):**
   - Delegates broad evidence/reference gathering to isolated scouts (keeping search clutter out of the Master) or executes staged passes in locked order, gating each pass with stripped-down checks at real target scale.
   - **Ruthless Backtrack Rule:** When a downstream pass exposes an upstream structural or causal flaw, discard the flawed pass and backtrack upstream rather than patching over it.
4. **Phase 4 — Epistemic Multi-Lens Audit: Recall-First Extract → Isolated L3 Filter → Protect List *(No Post-Hoc Excuses)*:**
   - Splits review by **what each reviewer knows**, returning **observations and defects only (zero verdicts, zero scores, zero recommendations)** while protecting the Master's context window from raw unverified noise:
     - **Step 4A — Recall-First Raw Extractors (Parallel Isolated L3s):** **Critic A — Blind Audience & Defect Hunter (0% context; NEVER receives `charter.md`)** runs **Blind Intent Echo** + full-coverage start-to-end defect sweep; **Critic B — Implementation-Blind Connoisseur (Canon + pre-committed intent; 0% author code/excuses)** sweeps for unclosed Chekhov's guns, subtle canon contradictions, and domain trade-off failures. False positives are cheap to filter downstream; missed real defects are gone forever.
     - **Step 4B — Ground-Truth Verifier Filter & Targeted Protect List (Isolated Read-Only L3s):** A separate **Ground-Truth Verifier (`roles/verifier.md`, cross-model preferred)** checks raw claims against primary source ground truth, discards misreads, merges duplicate/split root causes, and delivers only a **compact, severity-ranked Verified Defect Ledger** — keeping raw noise out of the Master's context. Before editing, a **Targeted Protect List (`roles/protect_guard.md`)** locks concise load-bearing strengths (*what breaks if altered*) on the surfaces slated for revision.
   - **Step 4C — Master Arbitration:** The Master reviews only the verified ledger + Protect List, cross-checks Blind Intent Echo against pre-committed intent (*in intent + unread → sharpen expression; not in intent + flagged as filler → cut ruthlessly*), and bounds repairs to a **hard cap of 2 review/repair rounds** per gate.
5. **Phase 5 — Final-Turn Self-Distilled Handoff (`Intent.md`) → Fresh 0% Next Session:**
   - Never fork a context-heavy session into the next stage (which triggers auto-compaction and dilutes intent), and never rely on an outsider to summarize logs (which strips away non-verbal judgment and counterexamples).
   - In its **final turn** while every nuance is live in memory, the Master **self-distills a compact ~70–100 line `Intent.md`** capturing non-verbal taste, concrete counterexamples (*"why fake versions fail"*), adopted cuts, and open seams. The next stage starts in a **fresh 0% context session** loading `Intent.md` — and multiple `Intent.md` files from independent studies or audits compose cleanly inside one build (`--from-intent`).

---

## ⚡ Illustrative Walkthrough: Overhauling a Strategy Campaign Story & Multi-Lens Audit

> **Illustrative Scenario:** Overhauling Act 1 of a sci-fi strategy campaign (pure text narrative, zero images) where earlier one-shot drafts felt generic and repeated the same sacrifice beat three times.

| Approach | What Typically Happens | Typical Outcome |
|---|---|---|
| **Direct Rewrite Prompt** *(No Discovery, Single Thread)* | Smooths prose while preserving generic clichés, repeating tropes, and accidentally breaking settled world rules | Polished surface prose hiding hollow dilemmas, world-physics contradictions, and unclosed plot threads |
| **Forked Heavy Research Thread** *(Context Overflow)* | Forking a full study thread triggers auto-compaction right as drafting starts; self-review praises its own draft | Original taste nuances and counterexamples vanish; author rationalizes filler when questioned |
| **Bottega v0.2** *(Dual Discovery → Master's Cut → Epistemic Audit + Protect List → Self-Distilled `Intent.md`)* | Enthusiast + Narrative Guild interviews establish a unified spine and differentiate character beats; Blind Audience Intent Echo flags filler; Canon Connoisseur catches world-physics leaks; Targeted Protect List guards load-bearing setups during edits; final turn self-distills an ~80-line `Intent.md` for downstream map/dialogue sessions | Cohesive, canon-grounded revision with zero regression on load-bearing scenes and a crisp `Intent.md` handoff ready for fresh 0% downstream builds |

<details>
<summary><strong>📄 Inspect the Minimal Brief &amp; Blind Intent Echo Templates</strong></summary>

<br/>

#### What Enters the Workshop (Template 1 — Minimal Patron Commission)
```markdown
### Patron Commission
- **Subject:** Act 1 campaign story critique and structural overhaul
- **Core Intent:** Establish one coherent command-dilemma spine and differentiate character tragedies without losing player agency
- **Mode:** Full Workshop
- **Target Context & Scale:** 10-mission strategy campaign read in short mission briefings and in-mission radio lines
- **Immutable Canon:** World physics, faction grammar, and macro setting rules in docs/lore/
- **Quasi-Canon / Revision Target:** Act 1 campaign narrative and character arcs in docs/story/
- **Mutable Working Drafts (Not Invariants):** Rough tactical notes and provisional mission layouts in docs/drafts/
- **Hard Constraints & Output Boundary:** Keep docs/lore/ and Acts 2-3 untouched; save study notes, charter.md, and Intent.md under ../studies/act1_story/
```

#### What Audits Without Excuses (Pointer Dispatch → `references/roles/blind_critic.md`)
```text
Read <bottega-skill-dir>/references/roles/blind_critic.md and follow it strictly.
Respond in English.
Artifacts: /abs/path/to/docs/story/01_characters.md, /abs/path/to/docs/story/02_act1.md
```
*(L2 never opens `blind_critic.md` into its own context window; Critic A reads its full recall-first instructions directly from disk, and `verifier.md` filters raw claims into a compact Verified Defect Ledger before L2 arbitrates.)*

</details>

---

## 🎯 When to Run It (and When Not To)

- **Any intent-heavy design, craft, narrative, visual/motion, architecture, or deep audit task** where AI averaging or checklist theater degrades conviction.
- **Multi-stage workflows where you want zero context decay across stages** — run `--study-only` (or independent specialist audits) to produce compact self-distilled `Intent.md` files, then launch a fresh 0% build via `--from-intent <dir>...`.
- **High-stakes revisions where fixing bugs often breaks what already worked** — pair Epistemic Multi-Lens Audit with a Targeted Protect List.

Skip Bottega for routine bug fixes, mechanical numeric checks, targeted refactoring, simple lookups, pre-build Go/No-Go counseling (use [Sinopia](https://github.com/Excelsus4/sinopia)), cross-domain divergent brainstorming (use [Sfumato](https://github.com/Excelsus4/sfumato)), multi-stakeholder trade-off arbitration (use [Senato](https://github.com/Excelsus4/senato)), or post-build diff bug auditing (use [Sprezzatura](https://github.com/Excelsus4/sprezzatura)).

---

## 🚀 Installation & Usage (100% Plain-Text Toolkit · Zero Core Dependencies)

Everything Bottega's skill core needs lives under [`skill/bottega/`](./skill/bottega/) as inspectable plain-text files *(optional video-native reference studies additionally rely on a video-capable host or standard local tools such as `ffmpeg` for frame inspection; if unavailable, Bottega discloses that limit instead of guessing from stills)*:
- [`SKILL.md`](./skill/bottega/SKILL.md) — **L2 orchestrator manual**: 5 universal delegation axioms, L2 Context Shielding rule, composable preset index, full + atomic modes (`--discover`, `--review`, `--distill`, `--study-only`, `--from-intent`), Optional Domain Lenses, and cross-host isolation matrix
- [`references/master_templates.md`](./skill/bottega/references/master_templates.md) — **L2-only formats** (`Template 1` Patron Commission, `Template 2` Master's Cut `charter.md`, `Template 3` Self-Distilled `Intent.md` & Delivery Report)
- [`references/roles/`](./skill/bottega/references/roles/) — **8 standalone L3 role presets** dispatched by pointer so their instructions never pollute L2: `enthusiast.md`, `guild.md`, `scout.md`, `blind_critic.md`, `connoisseur.md`, `verifier.md`, `protect_guard.md`, and `role_forger.md` (custom role generator with a 3–4 run field-test -> PR graduation path)

Install directly inside **Claude Code** via the plugin manifest, or run the local installer from a checkout:

```bash
# Claude Code (one-step marketplace install, v2.1.275+)
/plugin install bottega --marketplace Excelsus4/bottega
```

```bash
# macOS / Linux / Git Bash (from your local bottega checkout)
bash tools/install.sh --dry-run
bash tools/install.sh --target claude                # claude | agy | codex | all | auto
bash tools/install.sh --target agy --agy-mode plugin # default for agy (or --agy-mode skill)
```

```powershell
# Windows PowerShell 5.1+ / PowerShell 7
powershell -ExecutionPolicy Bypass -File tools\install.ps1 -DryRun
powershell -ExecutionPolicy Bypass -File tools\install.ps1 -Target all
```

<details>
<summary>Manual copy alternative (no installer script)</summary>

Remove any previous `bottega` folder before copying so `cp -r` does not nest `bottega/bottega`:

```bash
# Claude Code (+ /bottega and /btg slash commands)
mkdir -p ~/.claude/skills ~/.claude/commands
rm -rf ~/.claude/skills/bottega
cp -r skill/bottega ~/.claude/skills/bottega
cp commands/*.md ~/.claude/commands/

# Antigravity (agy) — skill mode (use tools/install.* for native plugin mode)
mkdir -p ~/.gemini/config/skills
rm -rf ~/.gemini/config/skills/bottega
cp -r skill/bottega ~/.gemini/config/skills/bottega

# Codex CLI
mkdir -p ~/.codex/skills
rm -rf ~/.codex/skills/bottega
cp -r skill/bottega ~/.codex/skills/bottega
```

</details>

### Usage & Cross-Agent Isolation

Open your coding agent in your target workspace and invoke Bottega explicitly:

```text
/bottega --review docs/story/01_characters.md docs/story/02_act1.md   # Drop-in Bottega audit (4A extract -> 4B L3 verifier + Protect List)
/btg --study-only Audit Act 1 strategy maps against docs/lore/; save Intent.md and charter.md under ../studies/act1_audit/
/btg --from-intent ../studies/world/ ../studies/gameplay/ Rebuild the Stage 1 layout in a fresh 0% session
/btg --distill ../studies/current_stage/ Self-distill Intent.md for a fresh 0% handoff
```

| Host | Invocation | Clean Subagent Isolation (Discovery, Scouts, Critics) | Cross-Stage Handoff (No Heavy Forking) |
|---|---|---|---|
| **Claude Code** | `/bottega` or `/btg` | Fresh non-fork `Agent` subagents in parallel (`subagent_type: "fork"` forbidden for discovery & critics; disclose single-family review unless an external cross-model tool is configured) | Self-distill `Intent.md` + `charter.md` on disk -> fresh 0% session via `--from-intent <dir>...` |
| **Antigravity (`agy`)** | `/bottega` *(plugin or skill)* | Parallel `invoke_subagent` (fresh context; read-only for interviews/critics) or host cross-provider delegation when available | Self-distill `Intent.md` + `charter.md` on disk -> fresh 0% session (avoid forking context-heavy threads) |
| **Codex CLI** | `bottega` skill | Interviews/critics: dedicated `mktemp -d` `<unique-temp-subdir>` with `codex exec --skip-git-repo-check -C <unique-temp-subdir> -s read-only --ephemeral` and absolute paths (delete only `<unique-temp-subdir>` after); scouts scoped strictly to `{OUTPUT_DIRECTORY}` | Self-distill `Intent.md` + `charter.md` on disk -> fresh 0% session via `--from-intent <dir>...` |

### Local Verification (Development)

The repository test suite uses Python 3.9+ standard library (`unittest`) only:

```bash
python3 -m unittest tools/test_tools.py -v
```

---

## 🧩 Companion Tools & Design Lineage

Bottega joins the **Renaissance Craft Suite** of zero-dependency agent skills — each applying strict context boundaries to a distinct stage of building:

| Tool | Stage | Isolation Axis | Focus |
|---|---|---|---|
| **[Sinopia](https://github.com/Excelsus4/sinopia)** (`/snp`) | **Pre-build** | Vertical *(register isolation)* | Plain-language intake + isolated senior review of a refined brief |
| **[Sfumato](https://github.com/Excelsus4/sfumato)** (`/sfm`) | **Divergence** | Horizontal *(domain isolation)* | Dual-track cross-domain ideation breaking LLM homogenization |
| **[Senato](https://github.com/Excelsus4/senato)** (`/snt`) | **Arbitration** | Stakeholder *(evidence isolation)* | Multi-seat trade-off deliberation with asymmetric evidence & preserved dissent |
| **Bottega** (`/btg`, *this repo*) | **Delegation & Craft** | Workshop *(discovery, critic & stage isolation)* | Intent-preserving delegation: dual discovery, director cut, epistemic audit + Protect List, self-distilled `Intent.md` handoff |
| **[Sprezzatura](https://github.com/Excelsus4/sprezzatura)** (`/spz`) | **Post-build QA** | Cluster *(evidence isolation)* | Read-only fault-cluster audit catching bugs that pass local tests |

Licensed under the [MIT License](./LICENSE).

---

<div align="center">

<img src="https://upload.wikimedia.org/wikipedia/commons/thumb/3/31/The_Academy_of_Baccio_Bandinelli_MET_DP874417.jpg/960px-The_Academy_of_Baccio_Bandinelli_MET_DP874417.jpg" width="560" alt="The Academy of Baccio Bandinelli — Enea Vico, after Baccio Bandinelli, c. 1544 (Metropolitan Museum of Art)" />

*“The most natural and the best guide is to copy from nature itself, which surpasses all other examples.” — Cennino Cennini, Il Libro dell'Arte (c. 1400)*

<sub>All Renaissance workshop artworks are Public Domain via Wikimedia Commons.</sub>

</div>
