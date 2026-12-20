PYTHON ?= python

.PHONY: demo test

demo:
	$(PYTHON) -m grounding_checker --reference examples/policy.txt --answer examples/partial.txt

test:
	$(PYTHON) -m pytest -q
