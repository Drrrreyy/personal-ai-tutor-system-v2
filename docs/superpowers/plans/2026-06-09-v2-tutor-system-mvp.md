# V2 Tutor System MVP Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build the first local MVP foundation for the v2 cyber 1-on-1 tutor system: design docs, schema contract, Python tooling skeleton, lesson-card validation, and a path from MinerU parsed content to a small classroom context pack.

**Architecture:** Keep the classroom in agent dialogue while scripts handle deterministic, verifiable mechanics. Store full parsed materials as files, classroom state/events in SQLite, lesson cards as Markdown with YAML frontmatter, and Obsidian exports as one-way Markdown outputs.

**Tech Stack:** Python standard library, SQLite, Markdown/YAML-compatible frontmatter text, JSON, pytest.

---

## Evidence Anchors

- `docs/superpowers/specs/2026-06-09-v2-tutor-system-design.md`: formal design blueprint and accepted direction.
- `docs/SPEC.md`: MVP scope, teaching loop, mastery levels, and boundaries.
- `docs/MATERIALS.md`: material trust levels and lesson card required fields.
- `README.md`: product positioning and first-stage classroom loop.
- `AGENTS.md`: context economy, classroom authority, mastery evidence, and write-back rules.

## Scope Boundary

In scope:

- Add planning and architecture documents needed for M0.
- Add minimal Python project structure and tests.
- Add SQLite schema contract and initializer.
- Add lesson-card validation for required fields and trust levels.
- Add material registration and current-unit extraction for local MinerU Markdown/JSON-like content.
- Add context-pack generation from a verified lesson card plus state summary.
- Add event recording and Obsidian export skeleton.

Out of scope:

- Building a web app or mobile app.
- Running MinerU itself.
- Parsing image inputs directly.
- Bulk parsing all textbooks into all future lesson cards.
- Obsidian two-way sync.
- Replacing agent classroom judgment with an automated scoring model.

## Planned File Structure

Create or modify these files:

- `docs/ARCHITECTURE.md`: concise system architecture for non-agent readers.
- `docs/ROADMAP.md`: M0-M3 phased roadmap and stop gates.
- `docs/SCHEMA.md`: SQLite schema contract and table responsibilities.
- `pyproject.toml`: minimal Python project metadata and pytest config.
- `scripts/tutor/__init__.py`: package marker.
- `scripts/tutor/constants.py`: trust levels, mastery levels, event types, required lesson card fields.
- `scripts/tutor/db.py`: SQLite connection and schema initialization.
- `scripts/tutor/frontmatter.py`: small frontmatter parser/writer without external dependencies.
- `scripts/tutor/lesson_card.py`: lesson-card validation helpers.
- `scripts/tutor/materials.py`: material manifest registration and current-unit extraction helpers.
- `scripts/tutor/context_pack.py`: minimal context-pack JSON builder.
- `scripts/tutor/events.py`: classroom event and mastery record persistence helpers.
- `scripts/tutor/obsidian.py`: one-way Obsidian Markdown export helpers.
- `scripts/material/register_material.py`: CLI wrapper for material registration.
- `scripts/material/extract_unit.py`: CLI wrapper for unit extraction.
- `scripts/lesson/validate_lesson_card.py`: CLI wrapper for lesson-card validation.
- `scripts/state/get_context_pack.py`: CLI wrapper for context-pack generation.
- `scripts/state/record_event.py`: CLI wrapper for event recording.
- `scripts/state/export_obsidian.py`: CLI wrapper for Obsidian export.
- `tests/fixtures/lesson_card_valid.md`: valid lesson card fixture.
- `tests/fixtures/lesson_card_missing_field.md`: invalid lesson card fixture.
- `tests/fixtures/mineru_content.md`: small parsed material fixture.
- `tests/test_frontmatter.py`: frontmatter tests.
- `tests/test_lesson_card.py`: lesson-card validation tests.
- `tests/test_db.py`: schema initialization tests.
- `tests/test_materials.py`: registration and unit extraction tests.
- `tests/test_context_pack.py`: context-pack tests.
- `tests/test_events_obsidian.py`: event recording and export tests.

## Phase M0: Foundation Documents and Python Skeleton

### Task 1: Add Architecture, Roadmap, and Schema Docs

**Type:** AFK

**Description:** Add concise project-facing docs derived from the accepted design blueprint so future implementation has stable references outside the long spec.

**Acceptance criteria:**

- `docs/ARCHITECTURE.md` describes the five-layer architecture and authority boundaries.
- `docs/ROADMAP.md` describes M0-M3 with explicit gates.
- `docs/SCHEMA.md` describes each SQLite table and what must not be stored there.

**Verification:**

- Inspect the three docs and confirm no `TBD` or unmarked assumptions.
- Run: `python3 - <<'PY'\nfrom pathlib import Path\nfor p in ['docs/ARCHITECTURE.md','docs/ROADMAP.md','docs/SCHEMA.md']:\n    text = Path(p).read_text(encoding='utf-8')\n    assert 'TBD' not in text and 'TODO' not in text\nprint('docs ok')\nPY`

**Dependencies:** None.

**Likely files:**

- `docs/ARCHITECTURE.md`
- `docs/ROADMAP.md`
- `docs/SCHEMA.md`

**Commit:** `docs: add architecture roadmap and schema contracts`

### Task 2: Add Python Project Skeleton

**Type:** AFK

**Description:** Add minimal Python package structure under `scripts/tutor` and pytest discovery config without external runtime dependencies.

**Acceptance criteria:**

- `pyproject.toml` configures pytest to discover `tests/`.
- `scripts/tutor/__init__.py` exists.
- `scripts/tutor/constants.py` defines canonical trust levels, mastery levels, event types, and required lesson card fields.

**Verification:**

- Run: `python3 -m pytest --version`
- Run: `python3 - <<'PY'\nfrom scripts.tutor.constants import TRUST_LEVELS, REQUIRED_LESSON_CARD_FIELDS\nassert 'parsed' in TRUST_LEVELS\nassert '过关标准' in REQUIRED_LESSON_CARD_FIELDS\nprint('constants ok')\nPY`

**Dependencies:** Task 1.

**Likely files:**

- `pyproject.toml`
- `scripts/tutor/__init__.py`
- `scripts/tutor/constants.py`

**Commit:** `chore: add python project skeleton`

## Phase M1: Materials to Lesson Card

### Task 3: Implement Frontmatter Parser

**Type:** AFK

**Description:** Implement a small YAML-like frontmatter parser for simple `key: value` metadata so lesson cards do not require a new dependency.

**Acceptance criteria:**

- Parses Markdown files with `---` frontmatter.
- Returns metadata and body separately.
- Raises a clear error for malformed frontmatter delimiters.

**Verification:**

- Run: `python3 -m pytest tests/test_frontmatter.py -v`

**Dependencies:** Task 2.

**Likely files:**

- `scripts/tutor/frontmatter.py`
- `tests/test_frontmatter.py`

**Commit:** `feat: add frontmatter parsing helpers`

### Task 4: Implement Lesson Card Validation

**Type:** AFK

**Description:** Validate lesson cards against the required fields from `docs/MATERIALS.md` and trust-level rules.

**Acceptance criteria:**

- Valid lesson card fixture passes.
- Missing required field fixture fails with field names.
- Invalid trust level fails.

**Verification:**

- Run: `python3 -m pytest tests/test_lesson_card.py -v`
- Run: `python3 scripts/lesson/validate_lesson_card.py tests/fixtures/lesson_card_valid.md`

**Dependencies:** Task 3.

**Likely files:**

- `scripts/tutor/lesson_card.py`
- `scripts/lesson/validate_lesson_card.py`
- `tests/fixtures/lesson_card_valid.md`
- `tests/fixtures/lesson_card_missing_field.md`
- `tests/test_lesson_card.py`

**Commit:** `feat: validate lesson card required fields`

### Task 5: Implement Material Registration and Unit Extraction

**Type:** HITL for real textbook identity; AFK for fixture-based implementation.

**Description:** Support registering local parsed material manifests and extracting a current unit by heading from Markdown fixture content. Real textbook selection remains an Open Question.

**Acceptance criteria:**

- Fixture material can be registered into a manifest JSON.
- A named heading can be extracted into a standalone Markdown unit file.
- Extracted unit includes source metadata and `parsed` trust level.

**Verification:**

- Run: `python3 -m pytest tests/test_materials.py -v`
- Run: `python3 scripts/material/register_material.py --subject 数学一 --title fixture --content tests/fixtures/mineru_content.md --out /tmp/tutor-material-manifest.json`
- Run: `python3 scripts/material/extract_unit.py --content tests/fixtures/mineru_content.md --heading 函数极限 --out /tmp/tutor-unit.md`

**Dependencies:** Task 4.

**Likely files:**

- `scripts/tutor/materials.py`
- `scripts/material/register_material.py`
- `scripts/material/extract_unit.py`
- `tests/fixtures/mineru_content.md`
- `tests/test_materials.py`

**Commit:** `feat: register parsed material and extract units`

## Phase M2: State Core and Context Packs

### Task 6: Implement SQLite Schema Initialization

**Type:** AFK

**Description:** Add SQLite schema initialization for the minimal state model from the design document.

**Acceptance criteria:**

- Initializes all required tables in a provided SQLite path.
- Does not create or commit `data/tutor.sqlite` during tests.
- Schema includes `mastery_records.evidence` as a required column.

**Verification:**

- Run: `python3 -m pytest tests/test_db.py -v`

**Dependencies:** Task 2.

**Likely files:**

- `scripts/tutor/db.py`
- `tests/test_db.py`

**Commit:** `feat: initialize tutor sqlite schema`

### Task 7: Implement Context Pack Builder

**Type:** AFK

**Description:** Generate a small JSON context pack from a lesson card and optional SQLite state summary.

**Acceptance criteria:**

- Context pack includes active subject, lesson card path, trust level, current unit, and recent state summary.
- Context pack does not include full parsed textbook content.
- Invalid lesson card blocks context-pack generation.

**Verification:**

- Run: `python3 -m pytest tests/test_context_pack.py -v`
- Run: `python3 scripts/state/get_context_pack.py --lesson-card tests/fixtures/lesson_card_valid.md`

**Dependencies:** Task 4 and Task 6.

**Likely files:**

- `scripts/tutor/context_pack.py`
- `scripts/state/get_context_pack.py`
- `tests/test_context_pack.py`

**Commit:** `feat: generate minimal classroom context packs`

### Task 8: Implement Event Recording and Mastery Updates

**Type:** AFK for CLI and storage; HITL for real classroom judgment content.

**Description:** Persist classroom events and mastery records into SQLite using explicit evidence text.

**Acceptance criteria:**

- Records `question_asked`, `answer_judged`, and `mastery_updated` events.
- Rejects mastery updates with level `passed` or `fluent` when evidence is empty.
- Stores misconception and next action when provided.

**Verification:**

- Run: `python3 -m pytest tests/test_events_obsidian.py -v`

**Dependencies:** Task 6.

**Likely files:**

- `scripts/tutor/events.py`
- `scripts/state/record_event.py`
- `tests/test_events_obsidian.py`

**Commit:** `feat: record classroom events and mastery evidence`

## Phase M3: Obsidian One-Way Export

### Task 9: Implement Obsidian Export Helper

**Type:** AFK

**Description:** Export a classroom session summary and mastery evidence from SQLite into a Markdown note suitable for Obsidian.

**Acceptance criteria:**

- Exported note includes subject, unit, classroom event summary, mastery evidence, misconceptions, and next action.
- Export writes Markdown only and does not update SQLite.
- Export path is caller-provided; no hard-coded vault path.

**Verification:**

- Run: `python3 -m pytest tests/test_events_obsidian.py -v`
- Run: `python3 scripts/state/export_obsidian.py --db /tmp/tutor-test.sqlite --session-id demo --out /tmp/tutor-obsidian-note.md` after test fixture setup or with a demo initializer command added by Task 8.

**Dependencies:** Task 8.

**Likely files:**

- `scripts/tutor/obsidian.py`
- `scripts/state/export_obsidian.py`
- `tests/test_events_obsidian.py`

**Commit:** `feat: export classroom notes to obsidian markdown`

## Phase M4: Integration and Handoff

### Task 10: Add End-to-End Fixture Flow

**Type:** AFK

**Description:** Add an integration test that runs fixture material registration, unit extraction, lesson-card validation, context-pack generation, event recording, and Obsidian export with temporary files.

**Acceptance criteria:**

- End-to-end fixture test passes without real textbook input.
- Test proves full parsed material is not included in context-pack output.
- Test proves passed mastery requires evidence.

**Verification:**

- Run: `python3 -m pytest -v`

**Dependencies:** Tasks 1-9.

**Likely files:**

- `tests/test_integration_fixture_flow.py`
- `README.md` or `docs/ROADMAP.md` for current command notes if needed.

**Commit:** `test: add end-to-end tutor fixture flow`

## Checkpoints

### Checkpoint A: After Tasks 1-2

- Documentation contracts exist.
- Python package imports successfully.
- No implementation depends on real textbook decisions.

### Checkpoint B: After Tasks 3-5

- Fixture material can become a validated lesson card path.
- Real textbook identity remains HITL and is not guessed.

### Checkpoint C: After Tasks 6-8

- SQLite schema initializes.
- Context-pack generation remains token-small.
- Mastery evidence gate is enforced.

### Checkpoint D: After Tasks 9-10

- Obsidian export is one-way.
- Fixture end-to-end flow passes.
- Remaining product decisions are listed as Open Questions, not hidden assumptions.

## Open Questions and HITL Gates

- Open Question: 第一本数学一主教材具体是哪本。
- Open Question: 第一节课范围具体是哪一章、哪一节、哪几页或哪些 block。
- Open Question: MinerU 输出格式最终采用 Markdown、JSON，还是 Markdown + JSON 双轨。Fixture work assumes Markdown first and does not block future JSON support.
- Open Question: Obsidian vault 的实际路径是否由配置文件指定。Current plan uses caller-provided export paths only.
- HITL Gate: Real classroom use cannot start until the主教材 and first lesson range are confirmed.

## Plan Self-Review

- Spec coverage: covers architecture docs, SQLite state, lesson card validation, parsed material handling, context packs, event recording, and Obsidian one-way export.
- Scope control: excludes web/app UI, MinerU execution, image parsing, bulk generation, and two-way Obsidian sync.
- Verification: each task has a targeted pytest or CLI inspection command.
- Remaining risk: real textbook content and MinerU output shape are not available yet; fixture-based implementation proceeds without guessing those facts.
