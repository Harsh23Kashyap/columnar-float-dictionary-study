# validate

`validate_extension.py [run] [--out path]`: an independent check of a run, written without importing scripts/ or src/. It re-hashes the inputs and sealed files, re-parses float columns from the schema files, recomputes every endpoint from sizes.json and tests 8 planted corruptions. Standard library only. It reads inputs from `../../cache/study-036/cfb` and refuses to overwrite its output file.
