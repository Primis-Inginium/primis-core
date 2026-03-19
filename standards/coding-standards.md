# 📐 Primis-Inginium Coding Standards

All agents and human contributors **must** follow these standards. These rules are enforced during code review.

---

## 1. General Principles

- **Clean Code**: Write code that reads like well-written prose
- **SOLID Principles**: Apply Single Responsibility, Open/Closed, Liskov Substitution, Interface Segregation, Dependency Inversion
- **DRY**: Don't Repeat Yourself — extract shared logic into utilities
- **KISS**: Keep It Simple — prefer clarity over cleverness
- **YAGNI**: Don't build it until you need it

## 2. Naming Conventions

| Element | Style | Example |
|---------|-------|---------|
| Files (JS/TS) | kebab-case | `user-profile.ts` |
| Files (Python) | snake_case | `user_profile.py` |
| Classes | PascalCase | `UserProfile` |
| Functions | camelCase (JS) / snake_case (Python) | `getUser()` / `get_user()` |
| Constants | UPPER_SNAKE | `MAX_RETRIES` |
| Variables | camelCase (JS) / snake_case (Python) | `userName` / `user_name` |
| Database tables | snake_case, plural | `user_profiles` |
| API endpoints | kebab-case | `/api/user-profiles` |

## 3. File Structure

- One module/class per file (max 300 lines)
- Group related files in directories
- Keep imports at the top, organized: stdlib → third-party → local
- Every module has a docstring explaining its purpose

## 4. Testing

- **Minimum 80% coverage** for new code
- Write tests **before** implementation (TDD encouraged)
- Test file naming: `test_<module>.py` or `<module>.test.ts`
- Each test has a descriptive name: `test_user_creation_with_invalid_email_returns_400`
- Test categories: unit → integration → e2e

## 5. Git & Version Control

### Commit Messages (Conventional Commits)
```
<type>(<scope>): <short description>

[optional body]

[optional footer]
```

Types: `feat`, `fix`, `test`, `docs`, `refactor`, `chore`, `ci`

Examples:
- `feat(auth): add JWT token refresh endpoint`
- `fix(api): handle null user in profile query`
- `test(users): add integration tests for registration`

### Branching
- `main` — production-ready, protected
- `develop` — integration branch
- `feature/<issue-number>-<slug>` — feature work
- `fix/<issue-number>-<slug>` — bug fixes

## 6. Documentation

- Every public function/method has a docstring
- README.md in every repo root
- API endpoints documented with request/response examples
- Architecture decisions recorded in `docs/adr/` (ADR format)

## 7. Security

- Never commit secrets, keys, or tokens
- Use environment variables for configuration
- Validate all user input
- Use parameterized queries (no string interpolation in SQL)
- Keep dependencies updated

## 8. Error Handling

- Use specific exception types, not bare `except`
- Log errors with context (what was being attempted)
- Return meaningful error messages to API consumers
- Fail fast on invalid state

## 9. Code Review Criteria

A PR must satisfy ALL of these before merge:
- [ ] All CI checks pass
- [ ] Tests cover new code (≥ 80%)
- [ ] No security vulnerabilities
- [ ] Follows naming conventions
- [ ] Has meaningful commit messages
- [ ] Linked to a GitHub issue
- [ ] Documentation updated if public API changed
