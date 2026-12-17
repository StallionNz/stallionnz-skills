PYTHON ?= python3

.PHONY: check index validate plain evals links files triggers rules docs search test

index:
	$(PYTHON) tools/build_index.py

validate:
	$(PYTHON) tools/validate.py

plain:
	$(PYTHON) tools/check_plain_english.py

evals:
	$(PYTHON) tools/run_evals.py

links:
	$(PYTHON) tools/check_links.py

files:
	$(PYTHON) tools/check_skill_files.py

triggers:
	$(PYTHON) tools/check_triggers.py

rules:
	$(PYTHON) tools/check_rules.py

docs:
	$(PYTHON) tools/check_docs.py

search:
	$(PYTHON) tools/search.py "$(Q)"

test:
	$(PYTHON) -m unittest discover -s tests -v

check: index
	$(PYTHON) tools/build_index.py --check --strict
	$(PYTHON) tools/validate.py
	$(PYTHON) tools/check_plain_english.py
	$(PYTHON) tools/check_links.py
	$(PYTHON) tools/check_skill_files.py
	$(PYTHON) tools/check_triggers.py
	$(PYTHON) tools/check_rules.py
	$(PYTHON) tools/check_docs.py
	$(PYTHON) tools/run_evals.py
	$(PYTHON) -m unittest discover -s tests
