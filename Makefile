PYTHON ?= python3
TEST_DIR := tests

.PHONY: all test

# `make test` and `make test all` run the full suite.
# `make test test_simulator.py` runs one test file.
test:
	@set -e; \
	files="$(filter-out test all,$(MAKECMDGOALS))"; \
	if [ -n "$$files" ]; then \
		for file in $$files; do \
			$(PYTHON) -m unittest discover -s $(TEST_DIR) -p "$$file" -v; \
		done; \
	else \
		$(PYTHON) -m unittest discover -s $(TEST_DIR) -v; \
	fi

all: test

# Accept a test filename as an additional make goal after `test`.
%.py:
	@:
