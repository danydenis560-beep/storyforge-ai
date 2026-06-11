"""Test environment: key-free, DB-free defaults (docs/16 §3 — no network in unit tests)."""

import os

os.environ.setdefault("AI_PROVIDER", "mock")
os.environ.setdefault("ENVIRONMENT", "test")
os.environ.setdefault("SECRET_KEY", "test-only-secret-key-not-for-production!!")
