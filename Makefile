# Makefile for the khulnasoft-sdk workspace.
#
# Thin convenience wrapper over the Poe task system. See CONTRIBUTING.md and
# scripts/poe/README.md for the authoritative task documentation.
#
# Common usage:
#   make setup
#   make qa                          # lint + typecheck + test
#   make test ARGS="tests/unit/test_time.py -k coerce_duration"
#   make test SCOPE=khulnasoft-oidc
#   make lint ARGS="-v"
#
# Variables:
#   SCOPE  - optional package/file scope passed to workspace-aware tasks
#            (e.g. SCOPE=khulnasoft-oidc or SCOPE=tests/unit/test_time.py)
#   ARGS   - extra arguments appended to the underlying command
#   PKGS   - extra flags for `uv sync`/`uv run` (rarely needed)

SCOPE ?=
ARGS ?=
PKGS ?=

.PHONY: help setup sync sync-all sync-packages sync-dev githooks
.PHONY: lint lint-zizmor lint-towncrier typecheck typecheck-mypy test test-root
.PHONY: test-examples test-examples-root coverage qa fix format clean
.PHONY: check-news-fragments check-new-package-versions type-ignores
.PHONY: changelog clog release-status release dist build matrix pre-commit pre-push

help: ## Show this help
	@grep -E '^[a-zA-Z_-]+:.*?## ' $(MAKEFILE_LIST) | \
		awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-22s\033[0m %s\n", $$1, $$2}'

# ---------------------------------------------------------------------------
# Setup
# ---------------------------------------------------------------------------

setup: sync sync-dev githooks ## Install deps, dev group, and git hooks
sync: ## Sync all workspace dependencies (including all packages)
	uv sync --all-packages $(PKGS)

sync-dev: ## Sync all workspace dependencies including the dev group
	uv sync --all-packages --group dev $(PKGS)

githooks: ## Install repo-local git hooks
	uv run poe setup

# ---------------------------------------------------------------------------
# Checks (lint / typecheck / test / qa)
# ---------------------------------------------------------------------------

lint: ## Run lint checks (ruff). SCOPE/ARGS forwarded.
	uv run poe lint $(SCOPE) $(ARGS)

lint-zizmor: ## Audit GitHub Actions workflows with zizmor
	uv run poe lint-zizmor

lint-towncrier: ## Validate towncrier news fragments
	uv run poe lint-towncrier

typecheck: ## Run type checks (mypy + ty). SCOPE/ARGS forwarded.
	uv run poe typecheck $(SCOPE) $(ARGS)

typecheck-mypy: ## Run mypy only (root scope default)
	uv run poe typecheck-mypy $(ARGS)

test: ## Run tests (excludes examples). ARGS forwarded to pytest after --.
	uv run poe test $(SCOPE) $(if $(ARGS),-- $(ARGS))

test-root: ## Run root-level tests only
	uv run poe test-root

test-examples: ## Run opted-in example tests. SCOPE/ARGS forwarded.
	uv run poe test-examples $(SCOPE) $(if $(ARGS),-- $(ARGS))

test-examples-root: ## Run root example tests only
	uv run poe test-examples-root

coverage: ## Run tests and enforce coverage floor; writes coverage.xml
	uv run poe coverage

qa: ## Run lint, typecheck, and tests (fail-fast aggregate)
	uv run poe qa $(SCOPE) $(ARGS)

fix: ## Auto-fix lint issues and reformat (ruff)
	uv run poe fix $(SCOPE) $(ARGS)

format: ## Run ruff format across the workspace. SCOPE/ARGS forwarded.
	uv run poe format $(SCOPE) $(ARGS)

# ---------------------------------------------------------------------------
# Maintenance / release
# ---------------------------------------------------------------------------

clean: ## Remove generated artifacts (pycache, caches, dist, etc.)
	uv run poe clean

check-news-fragments: ## Verify changelog news fragments exist for changes
	uv run poe check-news-fragments

check-new-package-versions: ## Verify unpublished packages use 0.0.0 sentinel
	uv run poe check-new-package-versions

type-ignores: ## Ratchet `# type: ignore` comments against baseline
	uv run poe type-ignores

changelog: ## Build changelog from news fragments (towncrier)
	uv run poe changelog

clog: ## Alias for changelog
	$(MAKE) changelog

release-status: ## Show pending release status
	uv run poe release-status

release: ## Cut a release (optional ARGS="--force-bump <ver>")
	uv run poe release $(ARGS)

dist: build ## Build source/wheel distributions for all packages
build: ## Alias for dist
	uv run poe dist

matrix: ## Run tests across Python versions via tox
	./scripts/test-python-matrix.sh $(ARGS)

pre-commit: ## Run staged-scope pre-commit checks
	WORKSPACE_POE_GIT_SCOPE=staged uv run poe pre-commit

pre-push: ## Run pre-push checks (commit scope)
	WORKSPACE_POE_GIT_SCOPE=commit uv run poe pre-push
