.PHONY: install test run

install:
	pip install -r requirements-dev.txt

test:
	pytest -q

run:
	python -m demo_bot.main
