# Bottega — Master Templates (L2 Orchestrator Only)

Use these formats directly inside the Master (L2 orchestrator) session. Replace every `{PLACEHOLDER}` before use, keep briefs free of How-to micromanagement or parenthetical examples, and render all human-facing headings and prose naturally in `{USER_LANGUAGE}`.

*(L3 role instructions live separately under `./roles/*.md`. To check a role's inputs, read ONLY its 4-line YAML frontmatter header — never read or paste its `## Procedure` body into L2.)*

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
- `{STAGE_STATUS}`: One of `Status: Verified` (only when Phase 4 audit + verification completed cleanly with no unresolved material blockers), `Status: Relay — Gen N` (mid-convergence generational handoff to a fresh 0% Gen N+1 Master after ~3–4 rounds), `Status: Unaudited Draft`, or `Status: Degraded — <reason>`.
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
- `{ARTIFACT_PATHS}`: Exact absolute paths to individual produced artifacts, drafts, study notes, or inspection proxies under review, plus version/commit or timestamp when recording `Intent.md` (never a mixed folder containing `charter.md`, `Intent.md`, or `audit/` when dispatching `blind_critic.md`).
- `{REVISION_SURFACES}`: The specific scenes, modules, or artifact sections slated for rewrite (in a Phase 3 overhaul) or chosen for repair (in Step 4C) where regressions must be prevented.
- `{NONVERBAL_TASTE_AND_COUNTEREXAMPLES}`: Concrete craft taste, lived judgments, and hard-won counterexamples ("why fake versions fail") distilled from live memory.
- `{PROTECTED_INVARIANTS}`: Load-bearing strengths and canon boundaries that downstream stages must preserve.
- `{OPEN_SEAMS_AND_NEXT_STAGE}`: Unresolved seams, known limits, remaining verified defects (when handing off as `Status: Relay — Gen N`), and exact entry cues for the next fresh 0% session.
- `{HANDOFF_SUMMARY}`: Concise 4–8 line executive summary of the self-distilled `{OUTPUT_DIRECTORY}/Intent.md` for the user delivery report.
- `{KEY_DISCOVERIES_OR_DELIVERABLES}`: Concise summary of verified findings or deliverables in `{USER_LANGUAGE}`.
- `{REPAIR_SUMMARY}`: Summary of verified defects fixed, Protect-List survival checks, critic/verifier independence mode, and re-verification status in `{USER_LANGUAGE}`.
- `{HONEST_REMAINING_GAPS}`: Explicit disclosure of source bias, coverage gaps, tool/media limits, or unresolved trade-offs in `{USER_LANGUAGE}`.
- `{HANDOFF_STATUS}`: Confirmation of write boundaries respected, `Intent.md` / `charter.md` status header, and readiness for a fresh 0% downstream session in `{USER_LANGUAGE}`.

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

*(Saved to `{OUTPUT_DIRECTORY}/charter.md` in Phase 2 or written at Entry for `--from-intent`. Preserve the Patron Commission block above this charter, mark `Status: In Progress` while running, and replace with a single authoritative `{STAGE_STATUS}` line at close.)*

```markdown
{STAGE_STATUS}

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

## Template 3 — Self-Distilled `Intent.md` (Disk Handoff, ~70–100 Lines)

*(Written by the Master directly from live memory in its final turn to `{OUTPUT_DIRECTORY}/Intent.md` — cross-checked against the Verified Defect Ledger when Phase 4 ran — so a fresh 0% next session takes over without forking a context-heavy thread. Render all headings and prose naturally in `{USER_LANGUAGE}`.)*

```markdown
{STAGE_STATUS}

# Intent Handoff — {SUBJECT}
- **Mode & Target Context:** {OPERATING_MODE} · {TARGET_CONTEXT_AND_SCALE}
- **Pre-Committed Intent:** {PRECOMMITTED_INTENT}
- **Truth Tiers & Hard Constraints:** Immutable Canon: {IMMUTABLE_CANON_REFS} | Quasi-Canon: {QUASI_CANON_REFS} | Mutable Drafts: {MUTABLE_DRAFT_REFS} | Constraints: {HARD_CONSTRAINTS}
- **Locked Pass Order & Audit Criteria:** {STRIPPED_VIEW_GATES} | {ADOPTED_AUDIT_CRITERIA}
- **Artifacts / References:** {ARTIFACT_PATHS}

## 1. Non-Verbal Craft Taste & Concrete Counterexamples
{NONVERBAL_TASTE_AND_COUNTEREXAMPLES}

## 2. Adopted Cuts & Protected Invariants
- **Adopted:** {ADOPTED_ITEMS}
- **Cut (Do Not Reintroduce):** {CUT_ITEMS_AND_REASONS}
- **Protected Invariants:** {PROTECTED_INVARIANTS}

## 3. Canon Contradictions & Living Canon Deltas
- **Canon Contradictions:** {CANON_CONTRADICTIONS}
- **Living Canon Deltas:** {LIVING_CANON_DELTAS}

## 4. Open Seams & Fresh-Session Entry Cues
{OPEN_SEAMS_AND_NEXT_STAGE}
```

---

## Template 4 — User Delivery Report (Phase 5 Modes Only)

*(Delivered to the user in Phase 5 modes after saving `{OUTPUT_DIRECTORY}/Intent.md` and updating `{OUTPUT_DIRECTORY}/charter.md` when present, rendering all headings and prose naturally in `{USER_LANGUAGE}`. `--discover` and `--review` return their own direct outputs instead.)*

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
