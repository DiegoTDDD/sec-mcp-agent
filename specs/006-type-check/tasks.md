# Tasks
- [x] T1 mypy configuration and pinned version
- [x] T2 Fix the findings (The fraud tool builds its Transaction with model_validate, so the ISO time strings are parsed by the declared datetime fields instead of being passed where datetimes are typed; the demo renderer sizes frames in whole pixels.)
- [x] T3 Type check step in CI; lint and tests pass locally
