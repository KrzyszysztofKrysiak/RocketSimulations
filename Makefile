PY := .venv/bin/python

.PHONY: venv test feed-report

venv:
	python3 -m venv .venv && .venv/bin/pip install -e ./sim[dev]

test:
	$(PY) -m pytest sim/tests verify/tests -q

feed-report:
	$(PY) -m zorza_sim feed-report params/zorza-mk1.yaml --out release/out
