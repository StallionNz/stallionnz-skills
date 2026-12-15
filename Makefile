.PHONY: check index validate plain evals links search

index:
	python3 tools/build_index.py

validate:
	python3 tools/validate.py

plain:
	python3 tools/check_plain_english.py

evals:
	python3 tools/run_evals.py

links:
	python3 tools/check_links.py

search:
	python3 tools/search.py "$(Q)"

check: index
	python3 tools/build_index.py --check --strict
	python3 tools/validate.py
	python3 tools/check_plain_english.py
	python3 tools/check_links.py
	python3 tools/run_evals.py
