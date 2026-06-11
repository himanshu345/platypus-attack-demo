#include "../measure/measure.h"

#include <stdio.h>
#include <string.h>

#define S 10000
#define N 50000

int main(int argc, char *argv[]) {

  if (argc != 2) {
    printf("usage: %s [imul|add|xor|inc|mov|clflush|nop|fscale|rdrand|rdtsc]\n", argv[0]);
    return -1;
  }

  // init the measurement library
  init();

  // measure imul
  if (strcmp(argv[1], "imul") == 0) {
    for (int s = 0; s < S; ++s) {
      volatile uint64_t prod = 3;
      Measurement start = measure();
      for (int i = 0; i < N; ++i) {
        asm volatile("imul $0x55, %0":"=r"(prod):"r"(prod));
      }
      Measurement stop = measure();
      Sample sample = convert(start, stop);
      fprintf(stderr, "%f\n", sample.energy);
    }
  } 
  // measure add
  else if (strcmp(argv[1], "add") == 0) {
    for (int s = 0; s < S; ++s) {
      volatile uint64_t sum = 0;
      Measurement start = measure();
      for (int i = 0; i < N; ++i) {
        asm volatile("add $0x55, %0":"=r"(sum):"r"(sum));
      }
      Measurement stop = measure();
      Sample sample = convert(start, stop);
      fprintf(stderr, "%f\n", sample.energy);
    }
  }
  else if (strcmp(argv[1], "xor") == 0) {
  for (int s = 0; s < S; ++s) {
    volatile uint64_t x = 0xAA; // Some arbitrary value
    Measurement start = measure();
    for (int i = 0; i < N; ++i) {
      asm volatile("xor $0x55, %0":"=r"(x):"r"(x));
    }
    Measurement stop = measure();
    Sample sample = convert(start, stop);
    fprintf(stderr, "%f\n", sample.energy);
  }
}
else if (strcmp(argv[1], "inc") == 0) {
  for (int s = 0; s < S; ++s) {
    volatile uint64_t count = 0; // Initialize counter
    Measurement start = measure();
    for (int i = 0; i < N; ++i) {
      asm volatile("inc %0" : "=r"(count) : "0"(count));
    }
    Measurement stop = measure();
    Sample sample = convert(start, stop);
    fprintf(stderr, "%f\n", sample.energy);
  }
}
else if (strcmp(argv[1], "mov") == 0) {
  for (int s = 0; s < S; ++s) {
    volatile uint64_t src = 0x12345678, dst = 0;
    Measurement start = measure();
    for (int i = 0; i < N; ++i) {
      asm volatile("mov %1, %0" : "=r"(dst) : "r"(src));
    }
    Measurement stop = measure();
    Sample sample = convert(start, stop);
    fprintf(stderr, "%f\n", sample.energy);
  }
}
else if (strcmp(argv[1], "clflush") == 0) {
    static volatile uint64_t cache_line[8] __attribute__((aligned(64))); // Align to 64 bytes
    for (int s = 0; s < S; ++s) {
      Measurement start = measure();
      for (int i = 0; i < N; ++i) {
        asm volatile("clflush (%0)" :: "r"(&cache_line)); // Flush cache line
      }
      Measurement stop = measure();
      Sample sample = convert(start, stop);
      fprintf(stderr, "%f\n", sample.energy);
    }
    }



  // measure nop
  else if (strcmp(argv[1], "nop") == 0) {
    for (int s = 0; s < S; ++s) {
      Measurement start = measure();
      for (int i = 0; i < N; ++i) {
        asm volatile("nop");
      }
      Measurement stop = measure();
      Sample sample = convert(start, stop);
      fprintf(stderr, "%f\n", sample.energy);
    }
  }
  
  // Measure fscale
  else if (strcmp(argv[1], "fscale") == 0) {
    for (int s = 0; s < S; ++s) {
      volatile double x = 2.5, y = 1.5, result;
      Measurement start = measure();
      for (int i = 0; i < N; ++i) {
        asm volatile("fscale" : "=t"(result) : "0"(x), "u"(y));
      }
      Measurement stop = measure();
      Sample sample = convert(start, stop);
      fprintf(stderr, "%f\n", sample.energy);
    }
  }
  // Measure rdrand
  else if (strcmp(argv[1], "rdrand") == 0) {
    for (int s = 0; s < S; ++s) {
      volatile uint64_t rand_val;
      Measurement start = measure();
      for (int i = 0; i < N; ++i) {
        asm volatile("rdrand %0" : "=r"(rand_val));
      }
      Measurement stop = measure();
      Sample sample = convert(start, stop);
      fprintf(stderr, "%f\n", sample.energy);
    }
  }
  // Measure rdtsc
  else if (strcmp(argv[1], "rdtsc") == 0) {
    for (int s = 0; s < S; ++s) {
      volatile uint64_t tsc;
      Measurement start = measure();
      for (int i = 0; i < N; ++i) {
        unsigned int lo, hi;
        asm volatile("rdtsc" : "=a"(lo), "=d"(hi));
        tsc = ((uint64_t)hi << 32) | lo;
      }
      Measurement stop = measure();
      Sample sample = convert(start, stop);
      fprintf(stderr, "%f\n", sample.energy);
    }
  }
  return 0;
}
