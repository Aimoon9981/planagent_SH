# PlanAgent Quality Improvements Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Prevent the CrewAI runtime parameter regression, preserve cross-agent context in the final PRD, constrain Qwen output to Korean personas, retain logs safely, and align the Streamlit MVP documentation and visual design.

**Architecture:** Keep the existing sequential CrewAI pipeline and add explicit traceability requirements to the Product task. Centralize JSON log writing and retention in a small application utility used by both CLI and Streamlit; keep UI styling localized to the existing Streamlit entry point.

**Tech Stack:** Python 3, CrewAI, Streamlit, pytest, pathlib, JSON, CSS.

**Spec:** Approved design in the conversation: runtime compatibility, context traceability, Korean generation constraints, monochrome glass UI, log retention, and PRD MVP scope update.

## Global Constraints

- Preserve existing uncommitted user changes, especially removal of `context_window_size`.
- Keep `max_tokens` as the supported LLM output limit.
- Do not delete existing logs during implementation; cleanup runs only on a new save and retains recent files.
- All generated persona examples must target residents of South Korea and use Korean names/places.

---

### Task 1: Regression and traceability tests

**Files:**
- Modify: `tests/test_structure.py`

- [ ] Add tests asserting the LLM configuration source has no `context_window_size` reference, task contexts include all upstream tasks, and Product task requires explicit one-to-one mapping language.
- [ ] Run the focused tests and confirm the new assertions fail before implementation changes.

### Task 2: Agent prompts and task traceability

**Files:**
- Modify: `app/agents.py`
- Modify: `app/tasks.py`

- [ ] Add a top-level Korean generation policy forbidding reuse of learned persona/location templates and requiring newly generated South Korean personas.
- [ ] Extend Product task instructions and expected output with a traceability matrix linking PESTEL factors and UX persona needs to MVP functions, user stories, and acceptance criteria.
- [ ] Run focused tests and confirm they pass.

### Task 3: Shared log retention

**Files:**
- Create: `app/logging_utils.py`
- Modify: `main.py`
- Modify: `streamlit_app.py`
- Modify: `app/config.py`
- Modify: `.env.example`
- Modify: `tests/test_structure.py`

- [ ] Add a tested `save_execution_log` helper with a default 30-day and 100-file retention policy.
- [ ] Move CLI and Streamlit log writes to that helper and expose retention settings through `Settings`.
- [ ] Run log-specific tests and confirm old files are pruned while recent files remain.

### Task 4: Streamlit visual direction

**Files:**
- Modify: `streamlit_app.py`

- [ ] Replace the current mint/coral styling with high-contrast monochrome surfaces, translucent cards, backdrop blur, and accessible borders.
- [ ] Keep the existing form, tabs, download action, and error handling unchanged.
- [ ] Run import/structure tests after the CSS-only change.

### Task 5: PRD and verification

**Files:**
- Modify: `docs/00_MASTER_PRD.md`

- [ ] Mark Streamlit GUI as in-scope and document its input, tabs, download, and log behavior.
- [ ] Update the architecture/context-flow wording to include the Critic task and shared log retention.
- [ ] Run the complete pytest suite and inspect the final diff for unrelated changes.

