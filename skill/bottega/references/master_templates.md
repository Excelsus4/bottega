# Bottega — Master Templates (L2 Orchestrator Only)

Use these three formats directly inside the Master (L2 orchestrator) session. Replace every `{PLACEHOLDER}` before use, keep briefs free of How-to micromanagement or parenthetical examples, and render all human-facing headings and prose naturally in `{USER_LANGUAGE}`.

*(L3 subagent role instructions live separately under `./roles/*.md`. Do **not** read or paste those role card bodies into the Master's context — dispatch each L3 with a short pointer to its role card path.)*

## Placeholder Legend (Replace Every Token Before Use)
- `{USER_LANGUAGE}`: The user's request language (e.g., `English`, `Korean`, `Japanese`).
- `{SUBJECT}`: The concrete craft subject, system, narrative, asset, or audit target.
- `{PATRON_INTENT}`: The Patron's concise core goal or intended audience/user experience (why this work matters).
- `{TARGET_CONTEXT_AND_SCALE}`: Where the deliverable lives and how it is experienced (camera/screen/audience, runtime/reading context, scale, density, constraints).
- `{IMMUTABLE_CANON_REFS}`: Settled world, legal, or core architectural invariants that must not be broken (never rejected legacy WIP).
- `{QUASI_CANON_REFS}`: Active work or quasi-canon open to structural critique and overhaul, or `None`.
- `{MUTABLE_DRAFT_REFS}`: Provisional roughs, tactical numbers, or working drafts explicitly marked mutable (not invariants), or `None`.
- `{HARD_CONSTRAINTS}`: Non-negotiable limits (output directory, read-only repo boundary, technical/runtime/scope constraints).
- `{OPERATING_MODE}`: One of `Full Workshop`, `Study / Audit Only`, `Fresh-Stage Handoff`, `Discover`, `Review`, or `Distill`.
- `{PRECOMMITTED_INTENT}`: The core experiential or functional intent locked before execution starts (used later to arbitrate Blind Intent Echo without post-hoc excuses).
- `{ADOPTED_ITEMS}`: Enthusiast hooks, craft standards, and pass sequence adopted by the Master for real target constraints.
- `{CUT_ITEMS_AND_REASONS}`: Wishlist items explicitly cut by the Master with blunt rationale.
- `{CANON_CONTRADICTIONS}`: Existing contradictions surfaced openly in canon (or `None`).
- `{LIVING_CANON_DELTAS}`: Newly grounded creative resolutions proposed for upward canon promotion (or `None`).
- `{STRIPPED_VIEW_GATES}`: The stripped-down intermediate checks that lock each pass before adding polish or detail.
- `{NATIVE_MEDIUM}`: The real-world evidence or reference medium(s) matching the subject, such as intact video clips, real photography and masterworks, or primary domain benchmarks.
- `{EXPLORATION_AXES}`: The Master-pruned list of captivating hooks and exploration axes for scouts to investigate.
- `{ADOPTED_AUDIT_CRITERIA}`: Only the Master's adopted Specialist criteria, Enthusiast dealbreakers/exaggeration lines, and real target constraints from `charter.md`.
- `{OUTPUT_DIRECTORY}`: Exact absolute directory path where `charter.md`, `Intent.md`, study/audit notes, custom roles, and provenance files are saved.
- `{ARTIFACT_PATHS}`: Exact absolute paths to the produced artifacts, drafts, study notes, or inspection proxies under review.
- `{REVISION_SURFACES}`: The specific scenes, modules, or artifact sections slated for repair where regressions must be prevented.
- `{RAW_DEFECT_REPORTS}`: Absolute file paths (or raw text) of the unverified defect lists and Blind Intent Echo produced by Step 4A critics.
- `{HANDOFF_SUMMARY}`: Concise 4–8 line executive summary of the self-distilled `{OUTPUT_DIRECTORY}/Intent.md` (~70–100 lines written to disk) for the user delivery report.
- `{KEY_DISCOVERIES_OR_DELIVERABLES}`: Concise summary of verified findings or deliverables in `{USER_LANGUAGE}`.
- `{REPAIR_SUMMARY}`: Summary of verified defects fixed, Protect-List guards respected, critic/verifier independence mode, and re-verification status in `{USER_LANGUAGE}`.
- `{HONEST_REMAINING_GAPS}`: Explicit disclosure of source bias, coverage gaps, tool/media limits, or unresolved trade-offs in `{USER_LANGUAGE}`.
- `{HANDOFF_STATUS}`: Confirmation of write boundaries respected, `Intent.md` / `charter.md` verification status, and readiness for a fresh 0% downstream session in `{USER_LANGUAGE}`.

---

## Template 1 — Minimal Patron Commission Brief (Entry)

*(Intent-only commission drafted by the Patron or locked by the Master in Entry. Never include step-by-step How-to instructions, parenthetical examples, or rejected legacy WIP/screenshots.)*

```markdown
### Patron Commission
- **Subject:** {SUBJECT}
- **Core Intent:** {PATRON_INTENT}
- **Mode:** {OPERATING_MODE}
- **Target Context & Scale:** {TARGET_CONTEXT_AND_SCALE}
- **Immutable Canon:** {IMMUTABLE_CANON_REFS}
- **Quasi-Canon / Revision Target:** {QUASI_CANON_REFS}
- **Mutable Working Drafts (Not Invariants):** {MUTABLE_DRAFT_REFS}
- **Hard Constraints & Output Boundary:** {HARD_CONSTRAINTS}
```

---

## Template 2 — Master's Cut & Charter (`charter.md`)

*(Produced by the Master after synthesizing discovery interviews — or reconciling multiple `--from-intent` inputs — against real target constraints and canon, and saved to `{OUTPUT_DIRECTORY}/charter.md`. Preserve the Patron Commission block above this charter, mark `Status: In Progress` while running, and replace with a single `Status: Verified | Degraded` line after verification.)*

```markdown
### Master's Cut & Charter
- **Pre-Committed Intent:** {PRECOMMITTED_INTENT}
- **Adopted for Target Reality:**
  {ADOPTED_ITEMS}
- **Cut (Blunt Rationale):**
  {CUT_ITEMS_AND_REASONS}
- **Canon Contradictions Surfaced:**
  {CANON_CONTRADICTIONS}
- **Proposed Living Canon Deltas:**
  {LIVING_CANON_DELTAS}
- **Locked Pass Order & Stripped-View Gates:**
  {STRIPPED_VIEW_GATES}
- **Adopted Audit Criteria & Dealbreakers:**
  {ADOPTED_AUDIT_CRITERIA}
- **Exploration Axes ({NATIVE_MEDIUM}):**
  {EXPLORATION_AXES}
```

---

## Template 3 — Self-Distilled `Intent.md` Handoff & Delivery Report

*(In its final turn, the finishing Master writes `{OUTPUT_DIRECTORY}/Intent.md` directly from live memory — ~70–100 lines capturing non-verbal taste, concrete counterexamples, and cuts for a fresh 0% next session, with a single top-of-file `Status: Verified | Degraded` header — and delivers the user report below, rendering ALL headings and prose naturally in `{USER_LANGUAGE}`.)*

```markdown
### Self-Distilled Handoff (`Intent.md` Summary)
{HANDOFF_SUMMARY}

### Workshop Summary ({OPERATING_MODE})
- **Subject:** {SUBJECT}
- **Handoff / Scope Status:** {HANDOFF_STATUS}

### 1. Core Findings / Deliverables
{KEY_DISCOVERIES_OR_DELIVERABLES}

### 2. Master's Cut & Living Canon Deltas
- **Adopted:** {ADOPTED_ITEMS}
- **Cut:** {CUT_ITEMS_AND_REASONS}
- **Canon Contradictions:** {CANON_CONTRADICTIONS}
- **Living Canon Deltas:** {LIVING_CANON_DELTAS}

### 3. Epistemic Audit, Protect List & Repairs
{REPAIR_SUMMARY}

### 4. Honest Remaining Gaps & Limits
{HONEST_REMAINING_GAPS}
```
