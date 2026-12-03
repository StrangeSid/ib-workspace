PY ?= python3

.PHONY: help setup setup-myp verify template hub hub-check public-check clean

help:
	@echo "make setup        copy workspace.example.json if missing, then scaffold (DP example)"
	@echo "make setup-myp    copy workspace.example.myp.json if missing, then scaffold (MYP example)"
	@echo "make verify       verify a configured workspace"
	@echo "make template     verify the template only, warnings fail"
	@echo "make hub          regenerate Exam Syllabus/index.html"
	@echo "make hub-check    fail if the hub is stale"
	@echo "make public-check run the opt-in publishing audit"
	@echo "make clean        remove Python caches (not student work)"

setup:
	@test -f workspace.json || cp workspace.example.json workspace.json
	$(PY) scripts/scaffold.py
	@echo "next: edit workspace.json, then run 'make verify'"

setup-myp:
	@test -f workspace.json || cp workspace.example.myp.json workspace.json
	$(PY) scripts/scaffold.py
	@echo "next: edit workspace.json, then run 'make verify'"

verify:
	$(PY) scripts/verify.py

template:
	$(PY) scripts/verify.py --template --strict

hub:
	$(PY) scripts/build_exam_hub.py

hub-check:
	$(PY) scripts/build_exam_hub.py --check

public-check:
	$(PY) scripts/verify.py --public --strict

clean:
	find . -type d -name __pycache__ -prune -exec rm -rf {} +
	find . -type d -name .pytest_cache -prune -exec rm -rf {} +
