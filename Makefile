# This file is part of ranger, the console file manager.
# License: GNU GPL version 3, see the file "AUTHORS" for details.

NAME = danger
PKG = philes
SOURCE = src/ranger
SOURCE_PYTHONPATH = "$(CURDIR)/src:$$PYTHONPATH"
VERSION = $(shell PYTHONPATH=$(SOURCE_PYTHONPATH) $(PYTHON) -c 'from ranger import __version__; print(__version__)')
NAME_RIFLE = rifle
VERSION_RIFLE = $(VERSION)
SNAPSHOT_NAME ?= $(NAME)-$(VERSION)-$(shell git rev-parse HEAD | cut -b 1-8).tar.gz
PYTHON ?= python3
PIP ?= $(PYTHON) -m pip
PYTEST ?= $(PYTHON) -m pytest
TWINE ?= $(PYTHON) -m twine
DOCDIR ?= doc/pydoc
PYOPTIMIZE ?= 1
FILTER ?= .
PROD_INDEX = https://pypi.org/simple/
TEST_INDEX = https://test.pypi.org/simple/
LEGACY_LAUNCHER = $(HOME)/.global/bin/$(NAME)

CWD = $(shell pwd)

bold := $(shell tput bold 2>/dev/null)
normal := $(shell tput sgr0 2>/dev/null)

default: test compile
	@echo 'Run `make options` for a list of all options'

options: help
	@echo
	@echo 'Options:'
	@echo 'PYTHON = $(PYTHON)'
	@echo 'PYOPTIMIZE = $(PYOPTIMIZE)'
	@echo 'DOCDIR = $(DOCDIR)'

help:
	@echo 'make:                 Test and compile $(NAME).'
	@echo 'make build:           Build a wheel and source distribution'
	@echo 'make install:         Install the local wheel'
	@echo 'make develop:         Install the source checkout in editable mode'
	@echo 'make uninstall:       Uninstall $(PKG)'
	@echo 'make check:           Run the file manager tests'
	@echo 'make pull-test:       Install from TestPyPI'
	@echo 'make pull-prod:       Install from PyPI'
	@echo 'make push-test:       Build and upload to TestPyPI'
	@echo 'make push-prod:       Build and upload to PyPI'
	@echo 'make clean:           Remove compiled files and build artifacts'
	@echo 'make doc:             Create the pydoc documentation'
	@echo 'make cleandoc:        Remove the pydoc documentation'
	@echo 'make man:             Compile the manpage with "pod2man"'
	@echo 'make manhtml:         Compile the html manpage with "pod2html"'
	@echo 'make snapshot:        Create a tar.gz of the current git revision'
	@echo 'make test:            Test everything'
	@echo 'make test_pylint:     Test using pylint'
	@echo 'make test_flake8:     Test using flake8'
	@echo 'make test_doctest:    Test using doctest'
	@echo 'make test_pytest:     Test using pytest'
	@echo 'make test_other:      Verify the manpage is complete'
	@echo 'make test_py:         Run all python tests, including manpage completeness'
	@echo 'make test_shellcheck: Test using shellcheck'
	@echo 'make todo:            Look for TODO and XXX markers in the source code'

build:
	@$(PYTHON) -c 'import build.__main__' >/dev/null 2>&1 || $(PIP) install build
	rm -rf -- dist
	$(PYTHON) -m build

install: build
	$(PIP) install dist/*.whl

develop:
	$(PIP) install -e .
	@if [ "$$(readlink "$(LEGACY_LAUNCHER)")" = "$(CURDIR)/danger.py" ]; then \
		rm -- "$(LEGACY_LAUNCHER)"; \
	fi

uninstall:
	$(PIP) uninstall -y $(PKG)

check:
	PYTHONPATH=$(SOURCE_PYTHONPATH) $(PYTEST) -v tests/ranger

pull-test:
	@set -eu; \
	dir=$$(mktemp -d); \
	trap 'rm -rf -- "$$dir"' EXIT; \
	$(PIP) download --index-url "$(TEST_INDEX)" --only-binary=:all: --no-deps \
		--dest "$$dir" $(PKG); \
	$(PIP) install --index-url "$(PROD_INDEX)" --force-reinstall "$$dir"/*.whl

pull-prod:
	$(PIP) install --index-url "$(PROD_INDEX)" --force-reinstall $(PKG)

twine:
	@$(TWINE) --version >/dev/null 2>&1 || $(PIP) install twine

push-test: build twine
	$(TWINE) check dist/*
	$(TWINE) upload --repository testpypi dist/*

push-prod: build twine
	$(TWINE) check dist/*
	$(TWINE) upload --repository pypi dist/*

pypi_sdist: push-prod

compile: clean-bytecode
	PYTHONOPTIMIZE=$(PYOPTIMIZE) $(PYTHON) -m compileall -q src

clean: clean-bytecode
	rm -rf -- dist build src/*.egg-info

clean-bytecode:
	find src -name '*.py[co]' -delete
	find src -depth -name __pycache__ -type d -exec rm -r -- {} \;

doc: cleandoc
	mkdir -p "$(DOCDIR)"
	cd "$(DOCDIR)" && \
		PYTHONPATH=$(SOURCE_PYTHONPATH) \
		$(PYTHON) -c 'import pydoc; pydoc.writedocs("$(CWD)/src")'
	find "$(DOCDIR)" -name '*.html' -exec sed -i 's|'"$(CWD)"'|../..|g' -- {} \;

TEST_PATHS_MAIN = \
	$(shell find $(SOURCE) -mindepth 1 -maxdepth 1 -type d \
		! -name '__pycache__' \
		! -path '$(SOURCE)/config' \
		! -path '$(SOURCE)/data' \
	) \
	$(SOURCE)/__init__.py \
	$(shell find ./doc/tools ./examples -type f -name '*.py') \
	./danger.py \
	./src/danger \
	./tests
TEST_PATH_CONFIG = $(SOURCE)/config

test_pylint:
	@echo "$(bold)Running pylint...$(normal)"
	PYTHONPATH=$(SOURCE_PYTHONPATH) pylint $(TEST_PATHS_MAIN)
	PYTHONPATH=$(SOURCE_PYTHONPATH) pylint --rcfile=$(TEST_PATH_CONFIG)/.pylintrc $(TEST_PATH_CONFIG)

test_flake8:
	@echo "$(bold)Running flake8...$(normal)"
	flake8 $(TEST_PATHS_MAIN) $(TEST_PATH_CONFIG)
	@echo

test_doctest:
	@echo "$(bold)Running doctests...$(normal)"
	@set -e; \
	for FILE in $(shell grep -IHm 1 doctest -r $(SOURCE) | grep $(FILTER) | cut -d: -f1); do \
		echo "Testing $$FILE..."; \
		RANGER_DOCTEST=1 PYTHONPATH=$(SOURCE_PYTHONPATH) $(PYTHON) "$$FILE"; \
	done
	@echo

test_pytest:
	@echo "$(bold)Running py.test tests...$(normal)"
	PYTHONPATH=$(SOURCE_PYTHONPATH) $(PYTEST) -v tests
	@echo

test_py: test_pylint test_flake8 test_doctest test_pytest test_other
	@echo "$(bold)Finished python and documentation tests!$(normal)"
	@echo

test_shellcheck:
	@echo "$(bold)Running shellcheck...$(normal)"
	sed '2,$$s/^\([[:blank:]]*\)#/\1/' $(SOURCE)/data/scope.sh \
	| shellcheck -a -
	@echo

test_other:
	@echo "$(bold)Checking completeness of man page...$(normal)"
	@PYTHONPATH=$(SOURCE_PYTHONPATH) $(PYTHON) tests/manpage_completion_test.py
	@echo

test: test_py test_shellcheck
	@echo "$(bold)Finished testing: All tests passed!$(normal)"

doc/danger.1: doc/danger.pod
	pod2man --stderr --center='Danger manual' \
		--date='$(NAME)-$(VERSION)' \
		--release=$(shell date -u '+%Y-%m-%d') \
		doc/danger.pod doc/danger.1

doc/rifle.1: doc/rifle.pod
	pod2man --stderr --center='rifle manual' \
		--date='$(NAME_RIFLE)-$(VERSION_RIFLE)' \
		--release=$(shell date -u '+%Y-%m-%d') \
		doc/rifle.pod doc/rifle.1

man: doc/danger.1 doc/rifle.1

manhtml:
	pod2html doc/danger.pod --outfile=doc/danger.1.html

cleandoc:
	test -d $(DOCDIR) && rm -- $(DOCDIR)/*.html || true

snapshot:
	git archive --prefix='$(NAME)-$(VERSION)/' --format=tar HEAD | gzip > $(SNAPSHOT_NAME)

dist: snapshot

todo:
	@grep --color -Ion '\(TODO\|XXX\).*' -r src

.PHONY: build check clean clean-bytecode cleandoc compile default develop dist doc help \
	install man manhtml options pull-prod pull-test push-prod push-test pypi_sdist \
	snapshot test test_pylint test_flake8 test_doctest test_pytest test_other test_py \
	test_shellcheck todo twine uninstall


.PHONY: db
db: ; @cat -- README.md
