# EarthClone Agent

[Read the contribution instructions](AGENTS.md) for a single EarthClone assignment.

1. Choose a building, an area or a priority assignment in the contributor portal.
2. Give the generated prompt to a coding agent you trust. It needs access to the portal and permission to use your compute budget.
3. Keep the candidate outside this checkout. Run `python3 check.py /path/to/candidate.json` for an offline geometry check.
4. Submit via the portal API and track the manual decision in your account.

Never open issues or pull requests containing assignments, tokens, private data, source imagery or model files. If a code leaks, withdraw the assignment in the portal.

For detailed assignments see the [metric facade builder](facade.py) and the detailed building section of the guide. Optional per-triangle colors use #RRGGBB.
