# Release Checklist

- [ ] Install from a clean Python environment using README instructions.
- [ ] Run `python scripts/verify_installation.py`.
- [ ] Run `pytest` and record output.
- [ ] Run `ruff check app tests scripts`.
- [ ] Verify all HTML routes and JSON endpoints.
- [ ] Confirm filters reject malformed dates and unknown lines.
- [ ] Review synthetic-data disclaimer and BASF non-affiliation statement.
- [ ] Confirm no `.env`, database file, or secrets are committed.
- [ ] Build and start Docker Compose; confirm named-volume persistence.
- [ ] Review dependency versions and update as required.
- [ ] Publish local issue drafts/milestones manually if desired; do not imply they are already published.
