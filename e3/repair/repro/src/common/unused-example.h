#ifndef UNUSED_EXAMPLE_H
#define UNUSED_EXAMPLE_H

/*
 * Declared as a prerequisite of the `clib-search` target in the Makefile,
 * but never #included by any source file.  This is the REDUNDANT
 * dependency (RD-CLIB-001) recorded in the E2 contract; it is NOT part of
 * member 2's repair scope (MDFixer only consumes MISSING findings).
 */
#define UNUSED_EXAMPLE_TOKEN 42

#endif /* UNUSED_EXAMPLE_H */
