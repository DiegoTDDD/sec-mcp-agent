# Spec 003: Weekly dependency audit

## Requirements
- R1 `security-audit.yml` runs pip-audit over every requirements*.txt on dependency changes and
  every Monday, failing only when a fixed version exists.
- R2 The shared script skips first-party git pins (same GitHub owner); those repositories audit
  themselves.

## Acceptance
- The audit passes locally and in CI.
