---
name: bottega
description: >-
  Intent-preserving delegation philosophy and composable L2/L3 toolkit for craft, design,
  narrative, visual, architecture, or audit work where generic prompts average out into slop.
  Separates L2 direction from standalone L3 role cards (references/roles/*.md) to shield
  orchestrator context. Trigger ONLY when the user explicitly invokes /bottega or /btg, or
  asks for a Bottega workshop or Bottega-style review. Do NOT auto-trigger on routine coding,
  quick bug fixes, numeric checks, or simple Q&A.
---

# Bottega (`/bottega`, `/btg`) — Intent-Preserving Delegation Toolkit

Use Bottega when **craft intent, taste, or real-world trade-offs** matter more than mechanical completion. Skip it for routine bug fixes, mechanical checks, or targeted refactoring.

Use the full workshop when building or overhauling from scratch, or pick only the L3 lenses you need (study, discovery, blind/domain review, or handoff distillation). Respect read-only boundaries whenever the request is study or review only.

## Core Principles

1. **Intent Over Procedure (Never Micromanage Strong Models):**
   - Pass only *what matters*, *real target context and scale*, *hard constraints*, and *questions that elicit craft judgment* — never step-by-step How-to procedures, arbitrary numbers, or parenthetical example lists.
   - Distinguish settled invariants from mutable drafts or weak legacy. Never bend to broken legacy just because it already exists; if a section, rule, or cut has no real intent behind it, leave it out.

2. **Shield L2 Context With Standalone L3 Role Cards:**
   - Discover L3 role cards across built-in `references/roles/`, project `.agents/bottega/roles/`, and session `{OUTPUT_DIRECTORY}/roles/` (built-in cards take precedence unless an explicit path is chosen; confirm provenance with the user before dispatching any unreviewed project or third-party custom card).
   - To check what a role card needs, read **only** its 3-line YAML frontmatter (`role`, `inputs`, `withheld`) — **never read or paste the procedure body into L2**.
   - Dispatch every L3 in a **fresh, isolated context** (never fork a bloated parent thread for discovery, critics, or verifiers) using a short file-path pointer (`Read <abs-role-path> and follow it. Respond in {USER_LANGUAGE}. ...`). Pick only the lenses the task needs; when a specialized lens is missing, dispatch `role_forger.md` to create a clean local card.

3. **Discover Before Building — Two Isolated Minds + Master's Judgment:**
   - On unfamiliar or high-craft work, run two fresh isolated lenses with zero cross-talk: **Enthusiast** (`enthusiast.md`: what genuinely thrills devotees and what breaks trust) and **Master Guild** (`guild.md`: which disciplines belong in the room, what they refuse to compromise on, pass lock order, and rough-first checks).
   - Synthesize both against real target scale and constraints. Adopt what serves the intent; drop only what genuinely conflicts with reality (never invent artificial cuts just to fill a section). When canon has gaps, propose grounded additions upward.

4. **Primary References, Rough-First Staging & Ruthless Backtrack:**
   - Delegate broad reference gathering to an isolated `scout.md` so raw search clutter stays out of L2. Study real primary references in the **native medium** of the work (real photography or masterworks for static visuals; **intact video clips** for motion — thumbnails or stills are only for locating content or time ranges, **never** infer motion timing, smoothness, or contact from stills, split frames, or contact sheets). Reference material is for local study only, never shipped as production assets.
   - Validate macro scale, structure, and silhouette in a **low-detail rough** inside the real target environment and scale before adding detail. If a downstream check exposes an upstream structural or scale flaw, **discard the flawed pass and backtrack** rather than patching details onto a broken base.
   - **Attack the Premise:** When two repair passes sharing one premise fail the same check, stop patching — write that shared premise in one sentence and run a direct falsification check on it before attempting a third fix.

5. **Epistemic Audit — Block Author Bias, Never Block Verification Tools:**
   - **Withhold ONLY contamination:** Keep author code, implementation logs, and post-hoc excuses out of critics (and withhold canon, intent, and checklists from `blind_critic.md`).
   - **Provide FULL active verification tools:** Never handcuff critics to author-picked static screenshots or a narrow file list. Give critics every active tool and primary source they need to verify truth directly — live engine or runtime execution, free camera/state capture, actual project specs/scale/data (for domain critics), intact video for motion, and external commercial-standard benchmarking. Read-only over production source files means *never edit production artifacts*, never *forbid inspecting, running, measuring, or benchmarking*.
   - **Recall-First Extract -> Isolated L3 Verify -> Master Arbitrate:**
     - Run parallel fresh critics (`blind_critic.md`, `connoisseur.md`, `protect_guard.md`, and any needed domain lens) in isolated contexts so defect hunting and strength protection never dilute each other — observable evidence only, zero verdicts, scores, praise, or unsolicited fixes.
     - Route raw critic outputs straight into an isolated `verifier.md` (cross-model preferred) alongside the primary artifacts, active verification tools, and any context the domain critics used. The verifier checks every raw defect, Blind Intent Echo filler claim, and Protect-List strength claim against ground truth, discards misreads and generic flattery cleanly, merges duplicates, and hands L2 only a compact **Verified Ledger** (verified defects + verified strengths to preserve).
     - The Master arbitrates only the verified ledger (cross-checking Blind Intent Echo against intent when present) and decides what to fix, defer, or escalate. On post-edit re-checks, pass the verified Protect List to `verifier.md` so no load-bearing strength silently regresses.
   - **Quality-First Convergence:**
     - Do **not** impose premature round caps. Continue audit/repair rounds while real defects shrink and converge; backtrack upstream or escalate honestly when the same structural flaw recurs or repairs stall.

6. **Self-Distilled Handoff (`Intent.md`) Instead of Heavy Forking:**
   - Context compaction dilutes craft intent. Never fork a bloated session into a new stage.
   - When handing off to the next stage — or rotating to a fresh session once context grows heavy — distill a concise `Intent.md` directly from live memory capturing lived craft taste, concrete counterexamples ("why fake versions fail"), protected strengths, and open seams so a fresh 0% session can take over cleanly.

7. **No Silent Fallback & User Language:**
   - Never simulate isolated discovery, blind critics, or the verifier inside L2's own context, and never substitute split frames or stills when native video tools are unavailable — stop and disclose limits explicitly.
   - Render all human-facing prose, interviews, handoffs, and reports naturally in `{USER_LANGUAGE}`, keeping file paths, symbols, and verbatim citations unchanged.
