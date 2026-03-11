## Roadmap – Generating training data for machine learning

- **Phase 1 – Log ingestion & validation**
  - CLI / MCP tool to load exported C4D UI logs (JSON), validate schema and plugin version, and report basic stats (events per type, scene metadata).

- **Phase 2 – Canonical event stream & sessionization**
  - Normalize logs into a canonical event timeline (commands, selections, params, time, keyframes) with stable IDs; group events into sessions / tasks based on time gaps and user actions.

- **Phase 3 – Feature extraction pipeline**
  - Transform event streams into feature-ready tensors/sequences (object-level, frame-level, timeline-level features), with pluggable feature extractors and configuration (e.g. window size, stride).

- **Phase 4 – Labeling & metadata enrichment**
  - Attach labels from external sources (e.g. user-defined tags, scene categories, success/failure flags) and enrich with scene/asset metadata for supervised training.

- **Phase 5 – Dataset export & reproducibility**
  - Export datasets in standard formats (Parquet/Arrow/NumPy/JSONL), include manifest files with schema, feature config, and log provenance to make experiments reproducible.

