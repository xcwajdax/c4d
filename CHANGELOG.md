# Changelog

All notable changes to this project (C4D plugin, UI logging, Cursor integration) are documented in this file.

Format based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/). For the ML data-generation plan, see `ROADMAP.md`.

## [0.2.0] – 2026-03-03

### Added

#### User action logging in C4D (UI action log)

- **Scene snapshot with hierarchy (Phase 1)**
  - Full snapshot of the object tree: `guid` → `name`, `type_id`, `parent_guid`, `index`, `visible`, `position`, `rotation`, `scale`.
  - Diff between snapshots yields events: `create_object`, `delete_object`, `reparent_object`, `reorder_siblings`, `rename_object`, `visibility_change`.
  - Performance guard: when snapshot+diff takes > 80 ms, `reorder_siblings` detection is skipped (large scenes).

- **Selection by GUID (Phase 2)**
  - `selection` event includes `active_guid`, `active_name`, `guids[]`, `names[]`, plus backward-compatible `active`, `objects`.

- **Transform logging (Phase 2)**
  - `param` events on position/rotation/scale change: `object_guid`, `object_name`, `param` (position | rotation | scale), `old`, `new` (vectors [x,y,z]), `time`, `frame`.
  - Comparison epsilon: 1e-5 (smaller changes are not logged).

- **Time and timeline (Phase 3)**
  - `time_change` event: `old_frame`, `new_frame`, `play_state` (playing | stopped), `time`.

- **Animation keyframes (Phase 3)**
  - Keyframe snapshot only for transform params (position, rotation, scale).
  - `keyframe` events: `action` (keyframe_add | keyframe_delete), `object_guid`, `object_name`, `param`, `frame` (keyframe frame number), `time`.
  - Anim snapshot every ~2 s (every 5 timer ticks at 400 ms) to avoid overloading C4D.

- **UI log export (Phase 5)**
  - Export payload: `version`, `source: "cinema4d-ui"`, `recorded_at`, `scene_name`, `fps`, `events[]`.
  - “Export UI log” button in Socket Server window writes the buffer to a JSON file.

#### Documentation and meta-skill

- **docs/C4D-SKILL-CONCEPT.md** – extended UI log format description (all event types, JSON examples).
- **.cursor/skills/c4d-workflow-from-log/SKILL.md** – log analysis covers `ui_command`, `selection`, `param`, `time_change`, `keyframe`.

### Changed

- **UiActionObserver** uses the new hierarchy snapshot (GUID, parent, index, visibility, transform) instead of a set of root names; diff produces events per the plan.
- Fixed syntax error in `reorder_siblings` condition (split into `same_parent`, `index_changed` variables) – plugin loads correctly in C4D again.

### Plugin constants

- `SNAPSHOT_MAX_MS = 80` – time threshold for skipping reorder.
- `PARAM_EPSILON = 1e-5` – transform param change threshold.
- `ANIM_SNAPSHOT_EVERY_TICKS = 5` – every Nth tick the anim snapshot is built.
- `_TRANSFORM_PARAM_IDS` – position/rotation/scale param IDs for keyframe snapshot.

---

## [0.1.8] – (earlier)

- Context awareness in the plugin.
- MCP action log recording.
- Basic UI logging (add/remove objects, selection change by names).
- “Export log” (MCP) and “Export UI log” (UI) buttons.

---

[0.2.0]: https://github.com/.../compare/v0.1.8...v0.2.0
[0.1.8]: https://github.com/.../compare/v0.1.0...v0.1.8
