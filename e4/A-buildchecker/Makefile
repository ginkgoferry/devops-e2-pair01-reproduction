# A组 E4 一键入口。每次 make 使用一个新的 work/<时间>/，避免覆盖旧证据。
SHELL       := /bin/bash
.SHELLFLAGS := --noprofile --norc -eu -o pipefail -c
.NOTPARALLEL:
SERVICE     := buildchecker
STUDENT_ID  := $(or $(shell git config user.name 2>/dev/null),local)
IMAGE       := e4-$(SERVICE):$(STUDENT_ID)
STAMP       := $(shell date -u +%Y%m%dT%H%M%SZ)-$(shell python3 -c 'import uuid; print(uuid.uuid4().hex[:8])')
RUN         := work/$(STAMP)
TIMEOUT     := 600
BUILD_TIMEOUT ?= 1200
DOCTOR_FLAGS ?=
RUN_UID := $(if $(filter 0,$(shell id -u)),10001,$(shell id -u))
RUN_GID := $(if $(filter 0,$(shell id -u)),10001,$(shell id -g))
MIN_MEM_GIB ?= 3.5
BASE_IMAGE  := $(shell sed -n 's/^ARG BASE_IMAGE=//p' services/$(SERVICE)/Dockerfile)
export STUDENT_ID
COMPOSE     := docker compose -p e4-$(SERVICE)-$(shell echo $(STUDENT_ID) | tr A-Z a-z)

.PHONY: all doctor build test smoke scan shell lock clean

all: doctor build test smoke scan secret-selftest policy
	python3 scripts/finalize_run.py "$(RUN)"
	@echo "证据目录：$(RUN)"

$(RUN)/source.json:
	@mkdir -p "$(RUN)"
	python3 scripts/record_run.py --out "$(RUN)/source.json"

.env:
	umask 077; cp .env.example .env && chmod 600 .env

doctor: | $(RUN)/source.json
	python3 scripts/doctor.py $(DOCTOR_FLAGS) --min-mem-gib "$(MIN_MEM_GIB)" --out "$(RUN)/env.json"

build: .env | $(RUN)/source.json
	set -o pipefail; timeout $(BUILD_TIMEOUT) $(COMPOSE) --progress=plain build 2>&1 | tee "$(RUN)/build.log"
	set -o pipefail; docker image inspect "$(IMAGE)" --format '{"image":"$(IMAGE)","id":"{{.Id}}","arch":"{{.Architecture}}","created":"{{.Created}}","user":"{{.Config.User}}","base_image":"$(BASE_IMAGE)"}' | tee "$(RUN)/image.json"
	set -o pipefail; $(COMPOSE) run --rm --no-deps -T --interactive=false $(SERVICE) cat /opt/toolchain.lock | tee "$(RUN)/toolchain.lock"

test: .env | $(RUN)/source.json
	set -o pipefail; timeout $(TIMEOUT) $(COMPOSE) run --rm -T --interactive=false $(SERVICE) pytest 2>&1 | tee "$(RUN)/test.log"
	set -o pipefail; python3 -m unittest discover -s scripts/tests -v 2>&1 | tee "$(RUN)/runner-test.log"

smoke: .env | $(RUN)/source.json
	@if [ "$$(id -u)" = 0 ]; then chmod 777 "$(RUN)"; fi
	set -o pipefail; timeout $(TIMEOUT) $(COMPOSE) run --rm -T --interactive=false --user $(RUN_UID):$(RUN_GID) -e HOME=/tmp -v "$$PWD/$(RUN):/app/work/run" $(SERVICE) python3 -m $(SERVICE) smoke --trace-out /app/work/run/trace.log | tee "$(RUN)/smoke.json"

scan: | $(RUN)/source.json
	set -o pipefail; python3 scripts/secret_scan.py "$$(git rev-parse --show-toplevel)" --env-file "$(CURDIR)/.env" --history --evidence "$(CURDIR)/$(RUN)" --image "$(IMAGE)" | tee "$(RUN)/secret-scan.txt"

.PHONY: secret-selftest
secret-selftest: | $(RUN)/source.json
	set -o pipefail; python3 scripts/secret_selftest.py | tee "$(RUN)/secret-selftest.json"

shell: .env
	@mkdir -p work
	$(COMPOSE) run --rm --user $(RUN_UID):$(RUN_GID) -e HOME=/tmp -v "$$PWD/work:/app/work" $(SERVICE) bash

lock:
	docker run --rm --user $$(id -u):$$(id -g) -e HOME=/tmp -v "$$PWD":/src -w /src $(BASE_IMAGE) sh -c '\
	  python3 -m venv /tmp/v && /tmp/v/bin/pip install -q uv==0.12.19 && \
	  /tmp/v/bin/uv pip compile requirements-dev.in --generate-hashes --python-version 3.13 --python-platform linux -o requirements-dev.lock'

clean:
	-docker image rm "$(IMAGE)"

.PHONY: policy
policy: .env | $(RUN)/source.json
	set -o pipefail; timeout $(TIMEOUT) $(COMPOSE) run --rm -T --interactive=false $(SERVICE) python3 -m buildchecker.runtime | tee "$(RUN)/runtime-policy.json"
