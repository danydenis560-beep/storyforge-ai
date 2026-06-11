"""AI engines — prompt templates, schemas, post-processors (docs/10 §2).

Architecture rule: this package never imports the db or api layers. Engines are
pure async functions over the LLM gateway; callers own all graph I/O.
"""
