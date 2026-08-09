PY := .venv/bin/python

.PHONY: venv test test-sim test-verify test-cad feed-report port-sensitivity

venv:
	python3 -m venv .venv && .venv/bin/pip install -e ./sim[dev]

test: test-sim test-verify test-cad

test-sim:
	$(PY) -m pytest sim/tests -q

test-verify:
	$(PY) -m pytest verify/tests -q

test-cad:
	$(PY) -m pytest cad/tests -q

feed-report:
	$(PY) -m zorza_sim feed-report params/zorza-mk1.yaml --out release/out

port-sensitivity:
	$(PY) -m zorza_sim port-sensitivity params/zorza-mk1.yaml
