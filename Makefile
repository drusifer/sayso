# Thin forwarding shim to Taskfile.yml (go-task) for `make` and `bobp make` muscle memory.
# All tasks, dependencies, and caching live in Taskfile.yml.
# First-time setup (OS packages, mise, task, gitleaks): make bootstrap

# The only platform switch. PATH picks up mise-installed tools even if the caller's
# shell has not run `mise activate`.
ifeq ($(OS),Windows_NT)
# Windows separates PATH entries with `;`, so the Unix form would corrupt it.
export PATH := $(LOCALAPPDATA)\mise\shims;$(LOCALAPPDATA)\Microsoft\WinGet\Links;$(PATH)
MISE := mise
# Python, Git and make are prerequisites.
INSTALL_SYSTEM_DEPS := command -v mise >/dev/null 2>&1 || winget install -e --id jdx.mise --accept-source-agreements --accept-package-agreements
GET_MISE := :
# The shims are not on the user's PATH: run Task through mise.
TASK_FALLBACK := $(shell command -v mise >/dev/null 2>&1 && echo mise exec -- task)
else
export PATH := $(HOME)/.local/share/mise/shims:$(HOME)/.local/bin:/snap/bin:$(PATH)
MISE := $(shell command -v mise 2>/dev/null || echo $(HOME)/.local/bin/mise)
# The only command that uses sudo: OS packages cannot come from mise (see docs/SDLC.md).
INSTALL_SYSTEM_DEPS := sudo dnf install -y python3-gobject ibus-libs git curl pipx
GET_MISE = test -x "$(MISE)" || curl -fsSL https://mise.run | sh
TASK_FALLBACK :=
endif

TASK := $(or $(shell command -v task 2>/dev/null || command -v go-task 2>/dev/null),$(TASK_FALLBACK))

.PHONY: all help _check-task bootstrap install-tools install-system-deps

all: help

# The bootstrap targets live here because they must work before `task` is installed.
bootstrap: install-system-deps install-tools ## One-time setup: OS packages, mise, task, gitleaks

install-tools: ## Install mise (user-level, no sudo) and the tools pinned in mise.toml
	@$(GET_MISE)
	$(MISE) trust mise.toml
	$(MISE) install
	$(MISE) reshim

install-system-deps: ## Install OS packages (Linux: dnf with sudo; Windows: mise via winget)
	$(INSTALL_SYSTEM_DEPS)

help: _check-task
	@$(TASK) --list

_check-task:
	@if [ -z "$(TASK)" ]; then \
		echo "Error: 'task' (go-task) is not installed."; \
		echo "Run 'make bootstrap' (or 'make install-tools') or install Task directly (https://taskfile.dev/installation/)."; \
		exit 1; \
	fi

# Prevent the catch-all rule from matching build files themselves.
Makefile Taskfile.yml mise.toml: ;

%: _check-task
	@$(TASK) $@ $(if $(ARGS),-- $(ARGS))
