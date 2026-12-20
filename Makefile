.DEFAULT_GOAL := help
# Native shells and explicit tool paths, following BobProtocol. Override per machine.
VENV ?= venv
ifeq ($(OS),Windows_NT)
SHELL := $(SystemRoot)/System32/cmd.exe
.SHELLFLAGS := /c
SYSTEM_PY ?= $(LOCALAPPDATA)/Python/pythoncore-3.14-64/python.exe
PY ?= $(VENV)/Scripts/python.exe
GIT ?= $(ProgramFiles)/Git/cmd/git.exe
GITLEAKS ?= $(LOCALAPPDATA)/mise/installs/gitleaks/8/gitleaks.exe
CREATE_VENV = if not exist "$(PY)" "$(SYSTEM_PY)" -m venv "$(VENV)"
else
SHELL := /bin/sh
SYSTEM_PY ?= /usr/bin/python3
PY ?= $(VENV)/bin/python
GIT ?= /usr/bin/git
GITLEAKS ?= $(HOME)/.local/bin/gitleaks
GH ?= /usr/bin/gh
PIPX ?= $(HOME)/.local/bin/pipx
CREATE_VENV = test -f "$(PY)" || "$(SYSTEM_PY)" -m venv --system-site-packages "$(VENV)"
endif
export PYTHONPATH := .
STAMP := $(VENV)/.setup.stamp
.PHONY: help setup test test-q lint format run package clean distclean install install-hooks install-shortcut install-system-deps bootstrap install-tools security-scan security-scan-secrets release
.PHONY: lint-duplicates check-system-deps
help: ## Show targets
	@"$(SYSTEM_PY)" -c "import re; [print(m[1].ljust(23),m[2]) for l in open('Makefile') if (m:=re.match(r'^([a-z-]+):.*?## (.*)',l))]"
setup: $(STAMP) ## Prepare venv, preserving existing interpreter
$(STAMP): pyproject.toml Makefile
	$(CREATE_VENV)
	"$(PY)" -m pip install -e ".[dev]"
	"$(PY)" -c "from pathlib import Path; Path('$(STAMP)').touch()"
test: setup ## Run tests; pass ARGS for selection
	"$(PY)" -m pytest --cov=sayso --cov-report=term-missing $(ARGS)
test-q: setup ## Quiet targeted tests; pass ARGS
	"$(PY)" -m pytest -q $(ARGS)
lint: setup ## All static analysis gates
	"$(PY)" -m ruff check sayso tests
	"$(PY)" -m ruff format --check sayso tests
	"$(PY)" -m radon cc -s -nb sayso
	"$(PY)" -m vulture sayso spikes/windows_trial/trial.py
	"$(PY)" -m bandit -q -r sayso
	$(MAKE) lint-duplicates
lint-duplicates: ## Focused duplicate-code gate
	"$(PY)" -I -m pylint --disable=all --enable=duplicate-code $(ARGS) sayso
format: setup ## Format and lint-fix
	"$(PY)" -m ruff format sayso tests
	"$(PY)" -m ruff check --fix sayso tests
run: setup ## Launch Qt; Linux gracefully releases existing owners first
ifneq ($(OS),Windows_NT)
	"$(PY)" -m sayso.linux.dev_run
endif
	"$(PY)" -m sayso.main $(ARGS)
package: setup ## Build inspection wheel
	"$(PY)" -m pip wheel --no-deps --wheel-dir build/package .
install-hooks: ## Enable secret scan hook
	"$(GITLEAKS)" version
	"$(GIT)" config core.hooksPath .githooks
ifneq ($(OS),Windows_NT)
	chmod +x .githooks/pre-commit
endif
security-scan: security-scan-secrets ## Scan git history
security-scan-secrets: ## Run gitleaks
	"$(GITLEAKS)" detect --source .
clean: ## Remove outputs but preserve venv and active build log
	"$(SYSTEM_PY)" -c "import pathlib,shutil; roots=['dist','.pytest_cache','.ruff_cache','htmlcov','.coverage','.task','build/lib','build/package']; roots += [str(p) for p in pathlib.Path('.').glob('*.egg-info')]; [(shutil.rmtree(p) if p.is_dir() else p.unlink()) for s in roots if (p:=pathlib.Path(s)).exists()]"
distclean: clean ## Also remove project venv
	"$(SYSTEM_PY)" -c "import pathlib,shutil; p=pathlib.Path('$(VENV)').resolve(); assert p.parent == pathlib.Path.cwd().resolve(), 'venv must be an immediate project child'; shutil.rmtree(p) if p.exists() else None"
ifeq ($(OS),Windows_NT)
install install-shortcut install-system-deps check-system-deps bootstrap release:
	$(error Linux-only target; Windows uses setup and run from source)
else
install-system-deps: ## Linux native prerequisites
	sudo dnf install -y python3-gobject ibus-libs git curl pipx
bootstrap: install-system-deps setup ## Linux native prerequisites and venv
check-system-deps:
	"$(SYSTEM_PY)" -c "import gi; gi.require_version('IBus','1.0'); gi.require_version('Pango','1.0')"
install: check-system-deps install-hooks ## Linux desktop install
	"$(SYSTEM_PY)" -c "import pathlib,shutil; roots=[pathlib.Path('build/lib'),pathlib.Path('sayso.egg-info'),*pathlib.Path('build').glob('bdist.*')]; [shutil.rmtree(p) for p in roots if p.is_dir()]"
	"$(PIPX)" install . --system-site-packages --force
	"$(HOME)/.local/bin/sayso" setup
install-shortcut: setup ## Linux desktop shortcut
	"$(PY)" -m sayso.linux.shortcut
VERSION = $(shell "$(SYSTEM_PY)" -c "import tomllib; print(tomllib.load(open('pyproject.toml','rb'))['project']['version'])")
release: test lint security-scan ## Linux owner-authorized release
	@test -n "$(VERSION)" || { echo 'Cannot read version'; exit 1; }
	@test "$$("$(GIT)" rev-parse --abbrev-ref HEAD)" = main || { echo 'Release requires main'; exit 1; }
	"$(GIT)" diff --quiet HEAD -- sayso pyproject.toml
	"$(GIT)" fetch origin main
	@test "$$("$(GIT)" rev-parse HEAD)" = "$$("$(GIT)" rev-parse origin/main)" || { echo 'Push main before release'; exit 1; }
	@if "$(GIT)" rev-parse --verify refs/tags/v$(VERSION) >/dev/null 2>&1; then echo 'Version tag already exists'; exit 1; fi
	"$(GIT)" tag v$(VERSION)
	"$(GIT)" push origin main v$(VERSION)
	"$(GH)" release create v$(VERSION) --generate-notes
endif
install-tools:
	$(error Install Python, make, Git and gitleaks or set tool overrides; Task/mise no longer required)
