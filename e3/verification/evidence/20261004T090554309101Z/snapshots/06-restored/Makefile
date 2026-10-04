CC = cc
CFLAGS = -O0

app: main.o
	$(CC) main.o -o app

%.o: %.c
	$(CC) $(CFLAGS) -MMD -MP -c $< -o $@

-include main.d

.PHONY: clean
clean:
	rm -f app main.o main.d
