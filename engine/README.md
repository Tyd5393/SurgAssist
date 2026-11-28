# Live engine

Run `python -m engine.demo --video PATH` from the repository root. Installation, modes, pause API, measured results and limitations are in the top-level README.md. `run_live` remains the lower-level module-selecting diagnostic entry point.

Local external assets resolve through assets.py into data/weights; trained small models resolve under models. Vendor source/provenance is documented in docs/THIRD_PARTY_NOTICES.md.
