# make test      every check of the server
# make page      the web page on a copy of the trials' records (PORT=8800 make page for another port)
# make reports   the report on every trial record, in ../reports
# make package   the package in dist/, not uploaded anywhere (needs: pip install build)

PY   ?= python3
PORT ?= 8770
TRIALS := --store-dir ../trials/records --cases ../trials

.PHONY: test page reports package

test:
	$(PY) tests/test_book.py
	$(PY) demos/scenarios.py
	$(PY) tests/check_vol4.py
	$(PY) tests/check_small.py
	$(PY) tests/test_server.py

page:
	$(PY) -m registrum web $(TRIALS) --play --port $(PORT)

reports:
	$(PY) -m registrum report --all $(TRIALS) --out ../reports

package:
	$(PY) -m build --outdir dist
