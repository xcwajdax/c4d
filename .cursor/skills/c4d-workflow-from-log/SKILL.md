---
name: c4d-workflow-from-log
description: Analyzes Cinema 4D action logs (from file or MCP), infers the workflow (commands, selections, parameter edits, order), and always generates a custom script (e.g. Python for C4D) that implements the workflow, plus an optional Cursor skill (SKILL.md). Use when the user provides a C4D action log path, asks to create a skill from C4D actions, or wants to document a C4D workflow for Cursor.
---

# Create Cursor Skill from Cinema 4D Action Log

## Purpose

When the user has recorded (or will record) actions in Cinema 4D, this skill guides the agent to:

1. Obtain the action log (from a file like `.cursor/c4d-action-log.json` or via MCP if available).
2. Analyze the sequence: what was executed, selected, edited, and in what order.
3. **Always create a custom script** (e.g. Python for Cinema 4D SDK/API) that reproduces the workflow step by step.
4. Optionally generate a Cursor skill (SKILL.md) that documents when to use the workflow and points to the script, with room for corrections and best practices.

## Inputs

- **Log file path** – e.g. `.cursor/c4d-action-log.json`, or user-specified path in the workspace.
- **Optional:** MCP tool `get_action_log` / `get_recent_actions` if the server exposes it (return last N events from C4D).

If no path is given, ask the user for the log file path or confirm they will export the log from Cinema 4D first.

## Workflow

### 1. Load the log

- Read the JSON file from the workspace. Expected shape (see `docs/C4D-SKILL-CONCEPT.md`):
  - `version`, `source` (`cinema4d` or `cinema4d-ui`), `recorded_at`, optional `scene_name`, `fps`, `events[]`.
  - **UI log** events: `type` can be `ui_command` (with `action`: create_object, delete_object, reparent_object, reorder_siblings, rename_object, visibility_change; `guid`, `object_name`, `details`), `selection` (`active_guid`, `active_name`, `guids`, `names`, or legacy `active`, `objects`), `param` (`object_guid`, `object_name`, `param`: position/rotation/scale, `old`, `new`), `time_change` (`old_frame`, `new_frame`, `play_state`), `keyframe` (`action`: keyframe_add | keyframe_delete; `object_guid`, `object_name`, `param`, `frame`).
  - **MCP log** events: `type` `command` | `selection` | `param` with `name`, `id`, `object`, `param`, `value`, `objects`, `active`, etc.

### 2. Analyze the sequence

- Group events into logical steps (e.g. "Create base object", "Add MoGraph cloner", "Apply effector", "Set material").
- For each step, note:
  - **Command events:** command name/id and context (e.g. created object name).
  - **Selection events:** which objects became active/selected (names or identifiers).
  - **Param events:** object, parameter name, value (to document intended settings).

### 3. Create custom script

- **Always** implement the workflow as a custom script (prefer Python for Cinema 4D, e.g. in `scripts/`).
- For each logical step from the analysis, write equivalent script code:
  - Creating objects → `c4d.BaseObject`, `doc.InsertObject()`, hierarchy/reparenting.
  - MoGraph (Cloner, Effectors, Fields) → relevant C4D API calls (e.g. `c4d.Ocloner`, tags, modifiers).
  - Materials → `c4d.BaseMaterial`, shaders, assignment to objects/tags.
  - Cameras/lights → create and set parameters via API.
  - Keyframes/animation → `c4d.CTrack`, `c4d.CKey`, or high-level animation helpers.
- Do not map to MCP tools; the deliverable is a runnable script that reproduces the logged workflow.
- Add a short docstring/comment at the top describing what the script does and how to run it (e.g. Script Manager in C4D).

### 4. Optionally generate the skill

- If documenting as a skill: create a skill directory (e.g. `.cursor/skills/<workflow-name>/` or user-chosen name).
- Write `SKILL.md` following the structure from the **create-skill** skill:
  - YAML frontmatter: `name` (lowercase, hyphens), `description` (third person, WHAT + WHEN, trigger terms).
  - Sections: brief purpose, workflow steps in order, **reference to the custom script** (path, how to run), optional examples and corrections.
- Do not document MCP tool mapping; the workflow is implemented by the custom script.
- Keep SKILL.md under ~500 lines; put long reference in `reference.md` if needed.

### 5. Suggest corrections

- Add a short "Suggestions / corrections" section (or inline notes) with:
  - Simplifications in the script (e.g. fewer steps, reusable helpers).
  - Best practices (naming, hierarchy, use of API constants).
  - Common pitfalls (e.g. object order in MoGraph, units, undo/redraw).

## Output

- **Custom script** (e.g. `scripts/<workflow-name>.py`) that reproduces the workflow; runnable in Cinema 4D (Script Manager or as script tag).
- Optionally: skill in `.cursor/skills/<name>/SKILL.md` that documents the workflow and points to the script.
- Optional: `reference.md` with detailed step-by-step or parameter reference.
- Brief summary for the user: what workflow was inferred, where the script lives, and what was suggested as corrections.

## Log format reference

UI log (`source: cinema4d-ui`) includes: `ui_command` (create/delete/reparent/reorder/rename/visibility_change), `selection` (guids, names), `param` (position, rotation, scale), `time_change` (old_frame, new_frame, play_state), `keyframe` (keyframe_add, keyframe_delete; object_guid, param, frame). If the log structure differs from the concept doc, infer from actual keys and document the assumed format in the generated skill's reference.

## Relation to project docs

- Full concept and log format: `docs/C4D-SKILL-CONCEPT.md`.
- Cursor skill authoring rules: use the **create-skill** skill when drafting SKILL.md (description, structure, progressive disclosure).
