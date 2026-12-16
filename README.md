<div align="center">

<p align="center">
  <img src="https://upload.wikimedia.org/wikipedia/commons/3/3a/Color_olivi_%28BM_1948%2C0410.4.204%29.jpg" height="220" alt="Color Olivi: A Renaissance Painter's Bottega — Jan van der Straet (Stradanus), c. 1590" />
  &nbsp;&nbsp;
  <img src="https://upload.wikimedia.org/wikipedia/commons/c/c0/Giorgio_Vasari_-_St_Luke_Painting_the_Virgin_-_WGA24311.jpg" height="220" alt="Saint Luke Painting the Virgin — Giorgio Vasari, c. 1565" />
  &nbsp;&nbsp;
  <img src="https://upload.wikimedia.org/wikipedia/commons/b/bc/Andrea_del_Verrocchio%2C_Leonardo_da_Vinci_-_Baptism_of_Christ_-_Uffizi.jpg" height="220" alt="The Baptism of Christ — Verrocchio and young Leonardo da Vinci, c. 1475" />
</p>

# 🏛️ Bottega

### *Derive the craft standards first, cut like a studio director, study real media, and audit blind.*

<p>
  <a href="./README.md"><strong>English</strong></a> · <a href="./README.ko.md">한국어</a>
</p>

<p>
  <img src="https://img.shields.io/badge/Core_Footprint-2_Plain--Text_Files-8E2F21?style=for-the-badge" alt="2 Plain-Text Files" />
  <img src="https://img.shields.io/badge/Core_Dependencies-Zero-5C4E3F?style=for-the-badge" alt="Zero Core Dependencies" />
  <img src="https://img.shields.io/badge/Workflow-Self--Deriving_Craft-2F5D62?style=for-the-badge" alt="Self-Deriving Craft" />
  <img src="https://img.shields.io/badge/Agents-Claude_Code_%7C_Antigravity_%7C_Codex-B83B2A?style=for-the-badge" alt="Claude Code, Antigravity, Codex CLI" />
</p>

> *"Bottega" (Italian) is the Renaissance master's workshop — where a director holds the artistic reins while apprentices study nature, prepare under-layers, and critique every pass before a work leaves the studio.*
>
> **Bottega** (`/bottega`, `/btg`) is a self-deriving craft workshop skill for frontier coding and creative agents — **2 plain-text core files, zero hardcoded domain checklists, forkable reference checkpoints, and dual blind review.**

</div>

---

## 🔥 The Problem: AI Slop Is Missing Intermediate Craft Intent, Not Technique

When you ask an AI agent to build an environment, 3D asset, character animation, VFX sequence, UI, or look-dev study, it almost always fails in one of two opposite ways:

1. **Averaged Slop (Under-Directed):** Without real-world reference study or structural passes, the model jumps straight to final polish — flattening density evenly across the canvas, mistaking encyclopedic averages for emotional appeal, and extrapolating motion timing from static clichés.
2. **Checklist Theater (Over-Prescribed):** When you fight back by pasting a 100-line How-to manual packed with parenthetical example lists and rigid rubrics, flagship models stop thinking deeply and mechanically tick off your examples — while still breaking scale, readability, or physical believability.

Human studios do not solve this by memorizing one static form for every medium. They ask **what makes devotees care**, **what each specialist guards**, **what survives the real camera**, and **what real-world photography or video actually does** — before committing a single final pass.

---

## 🏛️ How Bottega Works: Patron Entry + 5 Self-Deriving Workshop Phases

Instead of maintaining brittle per-domain manuals, **Bottega** separates three roles — the **Patron** (caller supplying minimal intent), the **Master** (active session directing cuts, production, and arbitration), and **Isolated Apprentices** (fresh-context subagents for discovery, scouting, and blind critique):

<p align="center">
  <img src="./assets/architecture.svg" alt="Bottega 5-Phase Self-Deriving Craft Workshop Architecture Diagram" width="100%" />
</p>

> **Entry — Minimal Patron Commission *(Intent Only)*:** Pass only *what to study or craft*, *real target context & scale*, *authoritative canon*, and *hard constraints* — **zero How-to steps, zero parenthetical example lists, and zero rejected legacy WIP/screenshots**. Run `--study-only` to stop at a verified Base Checkpoint, or `--from-checkpoint <dir>` to launch downstream builds directly into Phase 4. External cheatsheets are distilled only after at least **3 completed full runs** of a recurring task family (never prematurely on run #1).

1. **Phase 1 — Self-Deriving Discovery *(2 Isolated Fresh Interviews in Parallel)*:**
   - **Enthusiast Lens:** Answers four universal connoisseur questions — *what makes the subject captivating, what makes the heart race when portrayed right, what enrages when portrayed wrong, and where stylistic exaggeration works* — automatically deriving appeal hooks, exploration axes, dealbreakers, and the reality-vs-exaggeration boundary.
   - **Master Guild Lens:** Identifies the disciplines in a world-class team, what each specialist refuses to compromise on, the pass lock order, and which stripped-down intermediate checks prevent premature detailing.
2. **Phase 2 — Master's Cut *(Director's Reins & Living Canon)*:**
   - The Master pushes back unsentimentally against both wishlists using real target constraints — explicitly saving **`charter.md`** with what is **Adopted**, what is **Cut (with blunt rationale)**, locked pass order, stripped-view gates, and the adopted audit criteria.
   - Applies four universal craft invariants as principles (never dogma): **Tension (Competing Forces)**, **Causal Trace & Living Canon** (surfacing canon contradictions openly instead of rationalizing legacy hacks, and separating newly grounded creative decisions as `Living Canon Deltas`), **Hierarchy (Rest Zone → Primary Nouns → Dependent Adjectives → Subtraction)**, and **Stripped-View Gates**.
3. **Phase 3 — Native-Medium Reference Study *(Isolated Scouts → Forkable Base Checkpoint)*:**
   - Isolated scouts search and filter broadly using the Master's pruned *"heart-racing elements"* — keeping raw search clutter out of the Master's context.
   - **Native Medium & Local-Study Rights Rule:** Static form, environments, and materials use real-world photography, archival records, and masterworks (targeting at least a `10:1` curation funnel + targeted gap-fill, rejecting AI slop and watermarks); motion, animation, and VFX use **actual intact video clips** via a two-stage funnel (never inferring motion timing from still photos). Reference downloads are strictly for **local observation and study** (never redistributed as shippable assets), preferring public-domain or openly licensed archives with URLs and license notes logged in `sources.csv`.
   - The Master directly inspects lightweight downscaled proxies (keeping full-resolution originals on disk for human viewing so inline media budgets never overflow), runs Phase 5 dual blind review on the study package, and locks a verified **Forkable Base Checkpoint** (`charter.md` with saved commission & `Checkpoint Status: Verified`, `study.md`, `sources.csv`, curated media, optional static local viewer). In `--study-only` mode, Bottega stops here without touching production files.
4. **Phase 4 — Domain-Derived Staged Production & Ruthless Backtrack *(Full Workshop & Forked Builds)*:**
   - Follows `charter.md`, locking each pass through its **stripped-view gate** at real target distance/scale before touching detail.
   - **Ruthless Backtrack Rule:** If a downstream stage exposes an upstream structural, causal, or scale flaw, discard the flawed pass and backtrack upstream (or re-fork cleanly from the Phase 3 Base Checkpoint) instead of patching over it.
5. **Phase 5 — Dual Blind Review & Honest Gap Report *(2 Isolated Critics in Parallel)*:**
   - **Critic A — Blind Defect Hunter:** Sees ONLY the artifacts/media + an example-free, checklist-free defect prompt (*"Find only what is wrong, broken, contradictory, out-of-scale, unsupported by evidence, or collapses believability"*). Returns severity-ordered defects only — **no PASS/FAIL verdict, no score, no praise, no recommendations**.
   - **Critic B — Multi-Lens Specialist & Enthusiast Auditor:** Audits the artifacts against ONLY the adopted Specialist criteria, Enthusiast dealbreakers/exaggeration boundaries, and target scale constraints from `charter.md` — defects and gaps only.
   - The Master arbitrates both defect lists (bounded to **max 2 review/repair rounds** per gate), fixes verified issues, re-verifies changed surfaces, and delivers a concise report in your language that **honestly discloses remaining gaps** (source bias, missing angles, media/tool limits, and whether critics were cross-model or single-family).

---

## ⚡ Illustrative Walkthrough: Studying Heavy Artillery Exterior VFX & Recoil

> **Illustrative Scenario:** Preparing exterior firing visuals (barrel recoil, hull inertia, muzzle flash, smoke drift, and ejected brass casings) for a 35°–45° top-down strategy game where units must read cleanly at zoomed-out distance and 3× close-up.

| Approach | What Typically Happens | Typical Outcome |
|---|---|---|
| **Direct Prompt** *(No Discovery, Static Guessing)* | Invents textbook numbers ("flash 3 frames, ring shockwave, sparkling gold casing trail") with zero real footage | Toy-like uniform shockwaves, floating casings that read like collectible coins, entire hull bouncing like plastic |
| **Over-Prescribed How-To Prompt** *(Long Checklist + Examples)* | Agent mechanically fills requested slots, settles for mismatched stand-in clips, and skips scale verification | Bloated folder of off-subject clips; self-review praises neat layout while missing reversed edits and wrong camera angles |
| **Bottega** *(Enthusiast + Guild → Master's Cut → Native Video Scouts → Dual Blind Critics)* | Enthusiast lens surfaces concrete thrill hooks (*"weight left on water or ground after the flash fades"*, *"dark-side contrast on tumbling brass"*); Master cuts fake circular shockwaves and permanent trails; Scouts curate intact archival footage at overhead and deck angles; Dual Blind Critics flag reversed clips and timestamp drift for the Master to fix | Clean **Forkable Base Checkpoint** (`charter.md`, `study.md`, `sources.csv`, curated clips) with 1×/3× readability checks, repaired timestamps, and honest disclosure of remaining angle gaps |

<details>
<summary><strong>📄 Inspect the Minimal Brief &amp; Dual Blind Review Structure</strong></summary>

<br/>

#### What Enters the Workshop (Template 1 — Minimal Patron Commission Brief)
```markdown
### Patron Commission
- **Subject:** Exterior heavy-cannon firing visuals covering barrel recoil, hull inertia, muzzle flash, smoke drift, and casing ejection
- **Mode:** Study-Only
- **Target Context & Scale:** 35-45 deg overhead strategy camera requiring 1x zoomed-out readability and 3x close-up inspection
- **Authoritative Canon:** Project style guide silhouette and readability rules; zero legacy WIP inspected
- **Hard Constraints & Output Boundary:** Exterior visual craft only; save strictly under /abs/path/to/study/cannon_vfx/; keep production repo read-only
```

#### What Audits the Output (Template 5A — Example-Free Blind Defect Hunter)
```text
Respond in English.

Inspect only the artifacts below:
/abs/path/to/study/cannon_vfx/study.md, /abs/path/to/study/cannon_vfx/sources.csv, /abs/path/to/study/cannon_vfx/clips/

Find only what is wrong, broken, contradictory, out-of-scale, unsupported by evidence, or collapses believability.
List every defect ordered by severity with concrete observable evidence.
Do not write a PASS/FAIL verdict, a numeric score, praise, or next-step recommendations. Do not edit files.
```

</details>

---

## 🎯 When to Run It (and When Not To)

- **Before building a flagship visual, motion, environment, audio, or narrative family** — run `--study-only` first to build a clean, dual-audited **Forkable Base Checkpoint** (`charter.md`, `study.md`, `sources.csv`, media) that multiple downstream `--from-checkpoint` builds can reuse.
- **When AI outputs keep looking "plausible yet unconvincing"** — uniform prop scattering, wrong scale at actual viewing distance, textbook motion curves, or lore disconnected from physical form.
- **When entering an unfamiliar craft domain** where you want the workshop to derive authentic enthusiast hooks and specialist pass gates instead of relying on generic checklists.

Skip Bottega for routine bug fixes, targeted code edits, simple lookups, pre-build Go/No-Go risk counseling (use [Sinopia](https://github.com/Excelsus4/sinopia)), cross-domain divergent brainstorming (use [Sfumato](https://github.com/Excelsus4/sfumato)), multi-stakeholder trade-off arbitration (use [Senato](https://github.com/Excelsus4/senato)), or post-build diff bug auditing (use [Sprezzatura](https://github.com/Excelsus4/sprezzatura)).

---

## 🚀 Installation & Usage (2 Plain-Text Core Files · Zero Core Dependencies)

Everything Bottega's skill core needs lives in [`skill/bottega/`](./skill/bottega/) — just **2 inspectable plain-text files** *(note: video-native reference studies additionally rely on a video-capable host or standard local media tools such as `ffmpeg` for frame inspection; if unavailable, Bottega discloses that limit instead of guessing from stills)*:
- [`SKILL.md`](./skill/bottega/SKILL.md) — 5-phase self-deriving workshop protocol, Operating Modes (`--study-only` / Full Workshop / `--from-checkpoint`), Master's Cut invariants, Ruthless Backtrack, and cross-host isolation matrix
- [`references/prompt_templates.md`](./skill/bottega/references/prompt_templates.md) — language-neutral (`{USER_LANGUAGE}`) templates for Minimal Patron Brief, Enthusiast & Master Guild interviews, Master's Cut Charter (`charter.md`), Native-Medium Scout, Dual Blind Critics, and Honest Gap Report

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
/bottega --study-only Study real red-fox movement via video for a 45-deg overhead stylized naval crew; save outside the repo under ../studies/fox_study/
/btg --from-checkpoint ../studies/fox_study/ Build the deck idle animation pass following the saved charter
```

| Host | Invocation | Clean Subagent Isolation (Discovery, Scouts, Critics) | Forkable Base Checkpoint |
|---|---|---|---|
| **Claude Code** | `/bottega` or `/btg` | Fresh non-fork `Agent` subagents in parallel (`subagent_type: "fork"` forbidden for discovery & critics; disclose single-family review unless an external cross-model tool is configured) | Complete checkpoint folder (`charter.md`, `study.md`, `sources.csv`, media) reused via `--from-checkpoint <dir>` |
| **Antigravity (`agy`)** | `/bottega` *(plugin or skill)* | Parallel `invoke_subagent` (fresh context; read-only for interviews/critics) or host cross-provider delegation when available | Checkpoint folder on disk, plus native session fork where the host supports it |
| **Codex CLI** | `bottega` skill | Interviews/critics: dedicated `mktemp -d` `<unique-temp-subdir>` with `codex exec --skip-git-repo-check -C <unique-temp-subdir> -s read-only --ephemeral` and absolute paths (delete only `<unique-temp-subdir>` after); scouts scoped strictly to `{OUTPUT_DIRECTORY}` | Checkpoint folder on disk reused via `--from-checkpoint <dir>` |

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
| **Bottega** (`/btg`, *this repo*) | **Craft & Production** | Workshop *(discovery, scout & critic isolation)* | Self-deriving standards, Master's Cut, native-medium study, staged craft & dual blind review |
| **[Sprezzatura](https://github.com/Excelsus4/sprezzatura)** (`/spz`) | **Post-build QA** | Cluster *(evidence isolation)* | Read-only fault-cluster audit catching bugs that pass local tests |

Licensed under the [MIT License](./LICENSE).

---

<div align="center">

<img src="https://upload.wikimedia.org/wikipedia/commons/thumb/3/31/The_Academy_of_Baccio_Bandinelli_MET_DP874417.jpg/960px-The_Academy_of_Baccio_Bandinelli_MET_DP874417.jpg" width="560" alt="The Academy of Baccio Bandinelli — Enea Vico, after Baccio Bandinelli, c. 1544 (Metropolitan Museum of Art)" />

*“The most natural and the best guide is to copy from nature itself, which surpasses all other examples.” — Cennino Cennini, Il Libro dell'Arte (c. 1400)*

<sub>All Renaissance workshop artworks are Public Domain via Wikimedia Commons.</sub>

</div>
