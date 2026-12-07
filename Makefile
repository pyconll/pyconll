.PHONY: format lint test coveragetest inttest quickinttest datatest build clean hooks

# Locally: plain `uv run`. In CI: `--locked` errors if uv.lock is out of date
# with pyproject.toml instead of silently relocking.
UV_RUN ?= uv run $(if $(filter true,$(CI)),--locked)

# Format python files in place, outputs error code if there are changes
format:
	$(UV_RUN) black pyconll/ tests/ examples/ scripts/

# Lint check on the files using pylint, yapf, mypy, etc and outputs error code
# if any of them have issues.
lint:
	@failed=""; \
	run() { "$$@" || failed="$$failed\n  $$*"; }; \
	run $(UV_RUN) pylint --rcfile .pylintrc pyconll/; \
	run $(UV_RUN) black --check --quiet pyconll/ tests/ examples/ scripts/; \
	run $(UV_RUN) mypy pyconll/ scripts/ examples/; \
	run $(UV_RUN) codespell pyconll/ docs/ scripts/ examples/ CHANGELOG.md README.md --skip="docs/_build"; \
	if [ -n "$$failed" ]; then \
		printf "\nFailed commands:%b\n" "$$failed"; \
		exit 1; \
	fi

# Unit test scenario for fast CI builds and local testing
unittest:
	$(UV_RUN) pytest -vv --ignore tests/int

# Create coverage analysis for CI builds
coveragetest:
	$(UV_RUN) coverage run --source pyconll -m pytest --ignore tests/int

# Integration test scenario for releases validation and support.
inttest:
	@if [ -z "$(VERSIONS)" ]; then echo "Usage: make inttest VERSIONS=<versions>"; exit 1; fi
	$(UV_RUN) pytest tests/int/ --corpora-skip-write --corpora-versions $(VERSIONS) --log-cli-level info

# Similar integration test setup which assumes that fixture properly exists and validating is not necessary.
quickinttest:
	@if [ -z "$(VERSIONS)" ]; then echo "Usage: make quickinttest VERSIONS=<versions>"; exit 1; fi
	$(UV_RUN) pytest tests/int/ --corpora-skip-write --corpora-skip-fixture --corpora-versions $(VERSIONS) --log-cli-level info

# Data test scenario across all supported data sets to be run periodically.
datatest:
	$(UV_RUN) pytest tests/int --corpora-skip-write --log-cli-level info
