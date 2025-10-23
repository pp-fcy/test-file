# Kaiko Monorepo

Monorepo for data processing and ML inference services managed by Pants, with CI/CD on GitLab and developer hooks via pre-commit.

## Prerequisites

- Python 3.9–3.11
- curl (for Pants launcher) or Docker (for CI image)
- Optional: pre-commit

## Setup

Install Pants launcher (recommended):
```bash
curl -fsSL https://static.pantsbuild.org/setup/get-pants.sh | bash -s -- -d "$HOME/.local/bin"
export PATH="$HOME/.local/bin:$PATH"
pants --version
```

Install pre-commit hooks:
```bash
pip install pre-commit
pre-commit install
```

## Common Commands (Pants)

```bash
# Format and sort imports
pants fmt ::

# Lint (flake8) and type-check (mypy)
pants lint ::
pants check ::

# Run tests
pants test ::

# List targets
pants list ::
```

Incremental workflows (changed files only):
```bash
pants --changed-since=HEAD~1 --changed-dependents=transitive fmt lint 
```

## Project Structure

```
BUILD                     # Root requirements (python_requirement targets)
pants.toml                # Pants config (black, isort, flake8, mypy, yamllint)
pyproject.toml            # Python deps + tool configs for black/isort/mypy
.flake8                   # Flake8 rules
.yamllint                 # YAML rules
.gitlab-ci.yml            # CI/CD pipeline (uses ci-runner image)
.pre-commit-config.yaml   # Local hooks aligned with Pants

shared/                   # Shared library
data_processor/           # Service 1
model_service/            # Service 2
```

## CI/CD

- Custom CI image built from `Dockerfile.ci` (job: `build-ci-image`) and used by all jobs.
- Caching configured via Pants named caches and `XDG_CACHE_HOME`.
- Quality gate runs `pants fmt`, `pants lint`, and `pants check`.
- Service tests run with Pants, scoped by changes where applicable.

## Pre-commit

Hooks mirror Pants tooling and read repo configs:

- black (line length 88, excludes `__init__.py` via `pyproject.toml`)
- isort (profile black)
- flake8 (uses `.flake8`)
- mypy (uses `pyproject.toml`)
- yamllint (uses `.yamllint`)

Run manually:
```bash
pre-commit run --all-files
```

## Troubleshooting

- If Pants complains about Git history in CI, ensure `git fetch origin` for the base branch and run with `--changed-since=origin/<base>`.
- If dependencies appear missing in tests, add `python_requirement` targets in `BUILD` and reference them from dependent `python_tests` targets.


