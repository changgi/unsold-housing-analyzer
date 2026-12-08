PY ?= python3

.PHONY: sample test e2e parity audit check serve pipeline docker clean

sample:
	$(PY) -c "import analyze,pathlib; analyze.make_sample_csv(pathlib.Path('data/sample_unsold_housing.csv'), months=36)"

test:
	$(PY) -m pytest

e2e:
	$(PY) scripts/e2e_check.py

parity:
	$(PY) scripts/parity_check.py

audit:
	bash scripts/audit_local.sh

pipeline:
	$(PY) analyze.py data/sample_unsold_housing.csv --out out

check: test
	$(PY) harness/check.py

serve:
	$(PY) -m http.server 8080

docker:
	docker compose up --build

clean:
	rm -rf __pycache__ .pytest_cache tests/__pycache__ out reports
