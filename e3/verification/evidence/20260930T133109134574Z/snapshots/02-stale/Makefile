CC = cc
CFLAGS = -O0

app: main.o
	$(CC) main.o -o app

%.o: %.c
	$(CC) $(CFLAGS) -c $< -o $@

.PHONY: clean
clean:
	rm -f app main.o main.d
