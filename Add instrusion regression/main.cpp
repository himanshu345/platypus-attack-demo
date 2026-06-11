#include "../measure/measure.h"
#include <stdio.h>
#include <string.h>

#define S 10000
#define N 50000
#define NUM_FILES 1000

int main(int argc, char *argv[]) {
  if (argc != 2) {
    printf("usage: %s [add]\n", argv[0]);
    return -1;
  }

  // Initialize the measurement library
  init();

  // Measure 'add' instruction energy consumption
  if (strcmp(argv[1], "add") == 0) {
    for (int file_num = 0; file_num < NUM_FILES; ++file_num) {
      char filename[20];
      snprintf(filename, sizeof(filename), "add%d.csv", file_num);

      FILE *fp = fopen(filename, "w");
      if (fp == NULL) {
        perror("Failed to open file");
        return -1;
      }

      for (int s = 0; s < S; ++s) {
        volatile uint64_t sum = 0;
        Measurement start = measure();

        for (int i = 0; i < N; ++i) {
          asm volatile("add $0x55, %0" : "=r"(sum) : "r"(sum));
        }

        Measurement stop = measure();
        Sample sample = convert(start, stop);

        // Write the energy measurement to the CSV file
        fprintf(fp, "%f\n", sample.energy);
      }

      fclose(fp);
    }
  }

  return 0;
}

