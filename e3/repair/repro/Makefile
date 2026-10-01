# Reproduction Makefile for the clibs/clib MISSING dependency (MD-CLIB-001).
#
# `clib-configure` embeds CLIB_VERSION from src/common/clib-settings.h, but
# the rule below only lists .c prerequisites.  The header dependency is
# MISSING: editing src/common/clib-settings.h does not trigger a rebuild,
# so a plain incremental `make` keeps the stale binary (漏重建).

CC     ?= cc
CFLAGS ?= -Wall -std=c99 -Isrc

BINS = clib-configure clib-search

all: $(BINS)

# MISSING dependency (MD-CLIB-001):
#   target       : clib-configure
#   dependency   : src/common/clib-settings.h
#   build_file   : Makefile (this rule, below)
clib-configure: src/clib-configure.c src/common/clib-settings.c
	$(CC) $(CFLAGS) -o $@ src/clib-configure.c src/common/clib-settings.c

# REDUNDANT dependency (RD-CLIB-001):
#   target       : clib-search
#   dependency   : src/common/unused-example.h (declared but never included)
clib-search: src/clib-search.c src/common/unused-example.h
	$(CC) $(CFLAGS) -o $@ src/clib-search.c

clean:
	rm -f $(BINS)

.PHONY: all clean
