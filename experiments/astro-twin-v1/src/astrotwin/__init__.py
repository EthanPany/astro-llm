"""Astro Twin prompt-testing harness.

Two parallel pipelines (astrology + work-values) feed a chain of prompts whose
outputs are logged side-by-side in a single CSV so a researcher can diff,
compare, and iterate on the prompts in `settings.json`.

See `pipeline.py` for the chain topology, `logger.py` for the CSV schema, and
`settings.json` (project root) for all tunable knobs.
"""

__version__ = "0.1.0"
