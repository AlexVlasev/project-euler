# Common commands for the project; `make` or `make help` lists them.
# Runner settings can be overridden per call, e.g. `make snapshot JOBS=5`.

PY := pipenv run python
export PIPENV_VERBOSITY := -1

JOBS ?= 1
TIMEOUT ?= 120
CODE := eulerlib runner tools tests cli.py

.DEFAULT_GOAL := help
.PHONY: help test cov typecheck format format-check check run snapshot diff clean

help: ## List the commands
	@grep -E '^[a-z-]+:.*## ' $(MAKEFILE_LIST) | awk -F ':.*## ' '{printf "  %-13s %s\n", $$1, $$2}'

test: ## Run the tests
	pipenv run pytest tests

cov: ## Run the tests with coverage of eulerlib
	pipenv run pytest --cov=eulerlib --cov-report=term-missing tests

typecheck: ## Type-check eulerlib, runner, tools and tests
	pipenv run pyright $(CODE)

format: ## Format eulerlib, runner, tools and tests with black
	pipenv run black $(CODE)

format-check: ## Check formatting without changing files
	pipenv run black --check $(CODE)

check: format-check typecheck test ## Formatting, types and tests

run: ## Run problems: P="1 76", R=1-100, F=PE_0100s or ALL=1
	$(PY) cli.py run $(P) $(if $(R),--range $(R)) $(if $(F),--folder $(F)) $(if $(ALL),--all) \
		--jobs $(JOBS) --timeout $(TIMEOUT)

snapshot: ## Run everything and save it under the version in pyproject.toml
	$(PY) cli.py snapshot --jobs $(JOBS) --timeout $(TIMEOUT)

diff: ## Compare two snapshots: OLD=0.1.0 NEW=0.2.0
	$(PY) cli.py diff $(OLD) $(NEW)

clean: ## Remove Python and pytest caches
	find . -name __pycache__ -type d -prune -exec rm -rf {} +
	rm -rf .pytest_cache
