# ✅ PR Merge Checklist

Every pull request must satisfy **all** of the following before merge.

## Automated Checks (CI Must Pass)
- [ ] Linting passes (ruff / eslint)
- [ ] All unit tests pass
- [ ] All integration tests pass
- [ ] Test coverage ≥ 80% for new code
- [ ] No security vulnerabilities (CodeQL / npm audit)
- [ ] Build succeeds

## Code Quality
- [ ] Code follows [coding standards](coding-standards.md)
- [ ] No hardcoded secrets or credentials
- [ ] No unnecessary console.log / print statements
- [ ] Error handling is comprehensive
- [ ] No dead code or commented-out blocks

## Documentation
- [ ] Public API changes documented
- [ ] Complex logic has inline comments
- [ ] README updated if applicable

## Process
- [ ] PR title follows conventional commits format
- [ ] PR body describes changes and rationale
- [ ] Linked to a GitHub issue (`Closes #N`)
- [ ] At least 1 approval from reviewer agent or human
- [ ] Agent attribution table filled in PR template

## Post-Merge
- [ ] Issue status updated to "Done"
- [ ] Quality metrics logged to Omniscient DB
- [ ] GitHub Project board auto-updated
