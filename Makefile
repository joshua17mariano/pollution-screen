PYTHON ?= $(if $(wildcard .venv/bin/python),.venv/bin/python,python3)
ARGS ?=
export PYTHONPATH := src

.PHONY: rebuild test clean
rebuild:
	$(PYTHON) -m pollution_screener $(ARGS)

test:
	$(PYTHON) -m unittest discover -s tests -v

clean:
	$(PYTHON) -m pollution_screener --clean $(ARGS)

.PHONY: test-build
test-build:
	POLLUTION_VERIFY_BUILD=1 $(PYTHON) -m unittest discover -s tests -v

.PHONY: site-data
site-data:
	$(PYTHON) -m pollution_screener.site_cli $(ARGS)
