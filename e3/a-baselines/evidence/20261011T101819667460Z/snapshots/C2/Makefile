CC = gcc
CFLAGS = -O0 -DMODE=7
.PHONY: all clean
all: app
app: main.o
	$(CC) main.o -o app
main.o: main.c config.h
	$(CC) $(CFLAGS) -c main.c -o main.o
clean:
	rm -f main.o app
