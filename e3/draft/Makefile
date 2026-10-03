CC ?= gcc
CFLAGS ?= -Wall -Wextra -O2

.PHONY: all clean

all: hello

hello: src/main.c
	$(CC) $(CFLAGS) src/main.c -o hello

clean:
	rm -f hello
