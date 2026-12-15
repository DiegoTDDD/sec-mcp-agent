# Plan
- `[tool.mypy]` in pyproject.toml (or mypy.ini): files, `ignore_missing_imports` for libraries without
  stubs, `check_untyped_defs`, `warn_unused_ignores`, `warn_redundant_casts`.
- `mypy==2.3.1` pinned in the dev requirements; a "Type check" step after lint.
- Fix what it finds in the code rather than silencing it: The fraud tool builds its Transaction with model_validate, so the ISO time strings are parsed by the declared datetime fields instead of being passed where datetimes are typed; the demo renderer sizes frames in whole pixels.
