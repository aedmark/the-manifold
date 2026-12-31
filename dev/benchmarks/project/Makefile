PYTHON = python3.8

check:
	$(PYTHON) -m unittest discover -s checks -p 'check_*.py' -t .

release: check
	git tag v$$(cat VERSION)
	git push origin trunk --tags
