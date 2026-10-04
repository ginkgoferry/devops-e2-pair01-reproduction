CC = cc
CFLAGS = -O0

app: main.o
	@echo "intentional invalid candidate"
	@false

%.o: %.c
	$(CC) $(CFLAGS) -MMD -MP -c $< -o $@

-include main.d

.PHONY: clean
clean:
	rm -f app main.o main.d
