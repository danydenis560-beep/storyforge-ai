# Pull Request

## What & why

<!-- One paragraph: what changes, and the user/contributor problem it solves.
     Link the issue: Fixes #123 -->

## Type

- [ ] 🐛 Bug fix
- [ ] ✨ Feature
- [ ] 🎬 New platform compiler
- [ ] 🧠 Engine / prompt-template improvement
- [ ] 📖 Docs
- [ ] 🧹 Refactor / chore

## How it was tested

<!-- Commands run, screenshots for UI, sample compiled prompts for compiler changes -->

## Checklist

- [ ] `make check` passes locally (lint + typecheck + tests)
- [ ] Added/updated tests for behavior changes
- [ ] Added/updated docs if user-facing behavior changed
- [ ] For compiler changes: golden snapshot tests updated (`apps/api/tests/test_promptir.py`)
- [ ] For schema changes: Alembic migration included and reversible
- [ ] Commits follow [Conventional Commits](https://www.conventionalcommits.org/) and are signed off (DCO: `git commit -s`)

## Breaking changes

<!-- "None" or describe migration path -->
