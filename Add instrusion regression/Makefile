.SILENT:

all: main

lib:
	make -C ../measure/

main: lib main.cpp
	g++ main.cpp -L../measure -I../measure -l:libmeasure.a -o main

# Run the program 1000 times, saving to add0.csv, add1.csv, ..., add999.csv
run: main
	for i in $(shell seq 0 999); do \
		sudo taskset -c 1 ./main add 2> add$$i.csv; \
	done

# Plot all CSV files
plot:
	python3 plot.py

# Clean all generated files
clean:
	make -C ../measure/ clean
	rm -f main add*.csv

