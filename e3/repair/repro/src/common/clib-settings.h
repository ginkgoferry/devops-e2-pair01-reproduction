#ifndef CLIB_SETTINGS_H
#define CLIB_SETTINGS_H

/*
 * The CLIB_VERSION macro below is the value the incremental-build bug
 * (MISSING dependency MD-CLIB-001) exposes.
 *
 * `clib-configure` embeds this macro at compile time, so editing this
 * header SHOULD force a rebuild of `clib-configure`.  But the Makefile
 * does not declare this header as a prerequisite for the `clib-configure`
 * target, so a plain `make` after editing this file reports "up to date"
 * and the binary keeps printing the OLD version.
 *
 * Reproduction (B-07): change CLIB_VERSION 0.1.0 -> 0.2.0, run `make`,
 * then `./clib-configure` still prints 0.1.0.
 */
#define CLIB_VERSION "0.1.0"

const char *clib_settings_version(void);

#endif /* CLIB_SETTINGS_H */
