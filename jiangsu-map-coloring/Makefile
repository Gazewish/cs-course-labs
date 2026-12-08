CC      = gcc
CFLAGS  = -O2 -Wall -Wextra -std=c99
TARGET  = jiangsu_coloring.exe
SRCS    = src/main.c src/graph.c src/coloring.c src/io_util.c

all: $(TARGET)

$(TARGET): $(SRCS) src/graph.h src/coloring.h src/io_util.h
	$(CC) $(CFLAGS) $(SRCS) -o $(TARGET)

run: $(TARGET)
	./$(TARGET)

auto: $(TARGET)
	./$(TARGET) --auto

test: $(TARGET)
	./$(TARGET) --test-textbook

clean:
	rm -f $(TARGET)
