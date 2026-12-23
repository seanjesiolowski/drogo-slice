# AGENTS.md — drogo-slice

## Testing

- After any change to application code, delegate to the `tester` subagent to review the diff, add/update tests in `tests/`, and run `uv run pytest -q`. Report its results in the handoff.
- Skip this for changes that only touch docs or tests.
