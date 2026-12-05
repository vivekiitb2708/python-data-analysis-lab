# Add disk-backed streaming data-quality profiler

The profiler iterates through records once, stores accepted IDs in temporary SQLite rather than an in-memory set, and retains aggregate lengths and error counts instead of response content. The input reader still materializes each line; it is not a hard memory bound against hostile single-line input. Run python stream_profile.py input.jsonl --output profile.json. Personal exercise: generate a local large file, measure memory and disk usage against the existing pipeline, and document trade-offs.

AI-assisted draft; validation and ownership exercise pending. Run existing unittest discovery. No new empirical results claimed.
