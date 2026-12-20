PY=python
PIP=$(PY) -m pip

.PHONY: install test run

install:
	$(PIP) install --upgrade pip
	$(PIP) install -e ".[web,test]"

test:
	$(PY) -m pytest -v

run:
	$(PY) manage.py runserver
