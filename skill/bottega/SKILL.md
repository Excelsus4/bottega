---
name: bottega
description: >-
  Intent-preserving delegation philosophy and composable L2/L3 toolkit for craft, design,
  narrative, architecture, or audit tasks where generic prompts collapse into averaged slop.
  Separates L2 orchestration from standalone L3 role cards (references/roles/*.md) to shield
  orchestrator context. Supports full workshops, --study-only, --from-intent, atomic modes
  (--discover, --review, --distill), and on-demand custom L3 role forging. Trigger ONLY when the
  user explicitly invokes /bottega or /btg, or asks for a Bottega workshop or Bottega-style
  review. Do NOT auto-trigger on routine coding, quick bug fixes, numeric checks, or simple Q&A.
---

# Bottega (`/bottega`, `/btg`) — Intent-Preserving Delegation Toolkit

Run Bottega when **craft intent, human taste, or domain trade-offs** matter more than mechanical completion. Skip it for routine bug fixes, mechanical checks, targeted refactoring, or pre-build go/no-go counseling.

## Non-Negotiable Invariants

1. **L2 Context Shielding & Self-Describing Role Presets:**
   - Discover L3 presets dynamically across built-in `references/roles/`, project `.agents/bottega/roles/`, and `{OUTPUT_DIRECTORY}/roles/` (precedence: explicit dispatch path > built-in > project > output dir). Treat built-in presets as trusted; before dispatching an unreviewed third-party or project custom card, confirm provenance with the Patron.
   - **Header-Only Inspection:** To learn a role's required/withheld inputs, the Master (L2) reads **ONLY** the 4-line YAML frontmatter header (`role`, `inputs`, `withheld`, `writes`) — **NEVER read or paste the `## Procedure` body into L2**. Dispatch every L3 by short file-path pointer (`Read <abs-role-path> and follow it strictly. Respond in {USER_LANGUAGE}. Inputs: ...`). Pick only the lenses the task needs; forge a custom local card via `role_forger.md` when no preset fits.
2. **Intent-Only Commission & 3-Tier Truth (Template 1):**
   - Pass ONLY *what matters*, *target context & scale*, *hard constraints*, and inputs separated into **Immutable Canon** (unbreakable), **Quasi-Canon / Revision Target** (open to overhaul), and **Mutable Working Drafts** (provisional; *not* invariants). Zero How-to procedures, zero parenthetical example lists, zero rejected legacy WIP.
3. **Dual Discovery & Master's Cut (`charter.md`):**
   - Run two fresh isolated discovery interviews (enthusiast x guild) with zero cross-talk on novel domains. Never abbreviate Discovery on run #1; distilling a reusable cross-run domain cheatsheet requires `>= 3` completed full workshops of the same subject family (distinct from single-stage `--distill` handoffs).
   - Never rubber-stamp wishlists. Record **Adopted**, **Cut (blunt rationale)**, **Canon Contradictions** (never rationalized), proposed **Living Canon Deltas**, **Pre-Committed Intent**, pass order, and `{ADOPTED_AUDIT_CRITERIA}` in `{OUTPUT_DIRECTORY}/charter.md` (Template 2 in [master_templates.md](./references/master_templates.md)).
4. **Grounded Work, Optional Media Hygiene & Ruthless Backtrack:**
   - Keep external search inside isolated scouts writing strictly to `{OUTPUT_DIRECTORY}` (axis subfolders when parallel). Static media uses real primary archives (~10:1 screening, local study only, `sources.csv` provenance, static-only viewers, downscaled inspection proxies); motion/VFX requires direct inspection of intact video clips via two-stage screening (thumbnails/stills for content or time-range indexing only — **never infer motion timing from stills, split frames, or contact sheets**).
   - When a downstream pass exposes an upstream structural, causal, or scale flaw in a build/overhaul, **discard the flawed pass and backtrack** rather than patching over it. In read-only `--study-only` or `--review`, never modify production files — discard only flawed study/audit outputs inside `{OUTPUT_DIRECTORY}` and report upstream flaws to the Patron.
5. **Four-Step Epistemic Audit (Extract -> Verify -> Arbitrate -> Protect Before Edit):**
   - **4A Extract (Parallel Read-Only L3s):** Dispatch `blind_critic.md` with **explicit artifact file paths ONLY** (**NEVER** a mixed folder containing `charter.md`, `Intent.md`, or `audit/`; **NEVER** pass canon, intent, or checklists), plus `connoisseur.md` (with whatever canon, target context/scale, and intent/criteria exist; author code/logs/excuses blocked) and any forged lens. Critics return observations/defects only (**zero verdicts, scores, praise, or recommendations**).
   - **4B Verify & Filter (Isolated Read-Only L3, Cross-Model Preferred):** Route raw 4A outputs into `verifier.md` alongside `{ARTIFACT_PATHS}` and every context input Step 4A connoisseur/custom critics used (`{TARGET_CONTEXT_AND_SCALE}`, `{IMMUTABLE_CANON_REFS}`, `{PRECOMMITTED_INTENT}`, `{ADOPTED_AUDIT_CRITERIA}`, plus any loaded prior-stage `Intent.md`). Verifier checks BOTH defect claims AND Blind Intent Echo filler claims against ground truth. Read-only critics never write files directly: on hosts that capture subagent stdout to `{OUTPUT_DIRECTORY}/audit/`, pass only file paths; on text-return hosts, forward raw returns verbatim as opaque passthrough into `verifier.md` without arbitrating raw claims in L2.
   - **4C Arbitrate (Master):** Review ONLY the compact **Verified Defect Ledger** and verified **Blind Intent Echo**. When pre-committed intent exists, cross-check (`in intent + unread -> sharpen; not in intent + verified filler -> cut`); in standalone `--review` without pre-committed intent, report Blind Intent Echo to the user as an open diagnostic instead of cutting. Decide `Fix / Defer / Escalate`.
   - **4D Protect Guard & Re-Check (Only When Editing):** Before any rewrite or repair round (Phase 3 overhaul or Step 4C fixes), dispatch `protect_guard.md` with full artifact context scoped to the slated `{REVISION_SURFACES}`. After edits, re-check materially changed surfaces with fresh critics matching the defect class (blind for audience/readability; connoisseur for canon/domain) and pass the Protect List to `verifier.md` so every guard is independently verified against the edited artifacts. **Quality-First Convergence & Generational Relay:** Continue audit/repair rounds while material defects shrink and converge, but do **not** grind indefinitely inside one Master session: after **~3–4 audit/repair rounds** without full convergence (or when context grows heavy), self-distill `Intent.md` (`Status: Relay — Gen N`) with hard-won counterexamples, active Protect List, and remaining verified defects, and hand off to a **fresh 0% Master (Gen N+1)** via `--from-intent <dir>...` (or ask the Patron/L1 to spawn Gen N+1). If the same structural flaw recurs or repairs stall instead of converging, discard the flawed pass and backtrack upstream (or escalate transparently to the Patron if canon/constraints conflict).
6. **Final-Turn Self-Distilled Handoff (`Intent.md`) & Status State Machine:**
   - Applies ONLY to modes that include Phase 5 (`Full Workshop`, `--study-only`, `--from-intent`, `--distill`); `--discover` ends at `charter.md` and `--review` ends at the Verified Defect Ledger (plus requested repairs).
   - Never fork a context-heavy session. In its **final turn**, the Master self-distills `{OUTPUT_DIRECTORY}/Intent.md` (~70–100 lines via Template 3 in [master_templates.md](./references/master_templates.md)), cross-checking its adopted cuts, deltas, and protected invariants against the Verified Defect Ledger, and delivers the user report (Template 4).
   - **Status Header Rule (Replace, Never Append):** Mark `{OUTPUT_DIRECTORY}/charter.md` `Status: In Progress` at stage start. At close, write a single status header (recording verified artifact version/commit or timestamp in `Intent.md`):
     - `Status: Verified` — **ONLY** when Phase 4 completed in this stage with **zero unresolved material blockers** and no unverified edits occurred afterward.
     - `Status: Relay — Gen N` — Work is still converging cleanly; handing baton after ~3–4 rounds (or before context compaction) to a fresh 0% Gen N+1 Master with live counterexamples, active Protect List, and remaining verified defects.
     - `Status: Degraded — <reason>` — Phase 4 ran, **but** material defects were deferred/escalated, repairs stalled without converging, or isolation/media limits applied.
     - `Status: Unaudited Draft` — Phase 4 did not run in this stage (or `--distill` ran without a current-stage Verified Defect Ledger).
   - **Handoff Compatibility (`--from-intent <dir>...`):** Load each input folder's `Intent.md` (and `charter.md` when present) read-only. Accept `Status: Verified` (cross-stage handoff) or `Status: Relay — Gen N` (same-stage generational relay continuing with fresh eyes). If `Intent.md` and `charter.md` disagree on status, show `In Progress`, or carry `Unaudited Draft`/`Degraded`, disclose and ask before proceeding. Confirm any missing constraints/criteria if `charter.md` was absent, escalate any conflicting Immutable Canon or Protected Invariants across multiple inputs to the Patron, and **always write this stage's own `{OUTPUT_DIRECTORY}/charter.md`** before Phase 3.
7. **No Silent Fallback & Language Localization:**
   - Never simulate isolated interviews, blind critics, or the L3 verifier inside L2's own context, and never substitute static guesses when video tools are unavailable — stop and disclose limits explicitly.
   - Render all human-facing prose, interviews, `Intent.md`, and reports naturally in `{USER_LANGUAGE}`, keeping file paths, symbols, and verbatim citations unchanged.

## Modes & Write Boundaries

| Mode | Active Steps | Write Boundary |
|---|---|---|
| **Full Workshop *(default)*** | Entry -> Discovery -> Master's Cut -> Execution -> 4A–4D -> Phase 5 | Target workspace/worktree + `{OUTPUT_DIRECTORY}` (and `.agents/bottega/roles/` if forging project-reusable roles) |
| **`--study-only`** | Entry -> Discovery -> Master's Cut -> Study -> 4A–4D (repairs strictly in `{OUTPUT_DIRECTORY}`) -> Phase 5 | **ONLY** inside `{OUTPUT_DIRECTORY}` (custom forged roles under `{OUTPUT_DIRECTORY}/roles/`); production repo strictly read-only |
| **`--from-intent <dir>...`** | Entry (verify status & write stage `{OUTPUT_DIRECTORY}/charter.md`) -> Execution -> 4A–4D -> Phase 5 | Target workspace/worktree + this stage's `{OUTPUT_DIRECTORY}` (input handoff folders strictly read-only) |
| **`--discover`** | Entry -> Dual Discovery -> Master's Cut (`charter.md` marked `Status: Unaudited Draft`) -> Stop | **ONLY** `{OUTPUT_DIRECTORY}` (`charter.md` + optional `{OUTPUT_DIRECTORY}/roles/`); production repo read-only |
| **`--review`** | Lightweight Entry (confirm artifact paths + optional canon/intent/scale) -> 4A -> 4B -> 4C Ledger (4D only if user explicitly requests repairs) -> Stop | Read-only over production repo by default (optional `{OUTPUT_DIRECTORY}/audit/` and `{OUTPUT_DIRECTORY}/roles/`); expands only to user-approved target files when repairs are requested |
| **`--distill`** | Phase 5 (`Intent.md` + matching `charter.md` if present; `Status: Verified` ONLY with a clean current-stage Phase 4 Verified Defect Ledger and zero blockers, `Degraded` if deferred/stalled/limited, else `Unaudited Draft`) | **ONLY** `{OUTPUT_DIRECTORY}` |

*(All L2 formats live in [master_templates.md](./references/master_templates.md).)*

## Cross-Host L3 Isolation

| Host | Fresh Non-Fork L3 Dispatch (By Role Path Pointer) |
|---|---|
| **Claude Code** | Parallel fresh non-fork `Agent` subagents (**NEVER** `subagent_type: "fork"` for discovery, critics, or verifiers). Disclose single-family isolation unless an external cross-model tool is configured. |
| **Antigravity (`agy`)** | Parallel `invoke_subagent` (fresh context; read-only for discovery/critics/verifiers) or host cross-provider delegation when available. |
| **Codex CLI** | Read-only roles: create a unique temp dir (`mktemp -d`), run `codex exec --skip-git-repo-check -C <unique-temp-subdir> -s read-only --ephemeral` with absolute role & artifact paths, and delete ONLY `<unique-temp-subdir>` afterward. Write roles (`scout.md`, `role_forger.md`): scope strictly to the assigned output folder. |
