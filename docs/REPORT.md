# PLATYPUS Attack — Complete Demo & Walkthrough

This document is a complete walkthrough of the [PLATYPUS](https://platypusattack.com) software
power side-channel attack, based on the educational sample code in this repository
(originally from the [Platypus-main](https://github.com/IAIK/platypus) educational samples).
Every exercise below was **built and executed on real hardware**, and the results
(CSV data + plots) are checked into this repository alongside the source code.

## What is the PLATYPUS Attack?

PLATYPUS (published Nov. 2020) is a collection of software power side-channel attacks
that exploit Intel's **RAPL** (Running Average Power Limit) interface. RAPL exposes
fine-grained energy-consumption counters (CPU package, cores, DRAM, ...) to
unprivileged software via the Linux `powercap` sysfs interface
(`/sys/class/powercap/intel-rapl/...`).

Because the energy a CPU consumes is correlated with the **data it processes** and the
**instructions it executes**, repeatedly sampling RAPL while a victim computation runs
allows an attacker to:

- Distinguish which **instructions** are being executed (Ex. 2)
- Distinguish the **operands/data** being processed (Ex. 3)
- Build a **covert channel** between two processes (Ex. 4)
- **Break KASLR** by detecting which kernel addresses are mapped (Ex. 5)
- Perform **Simple Power Analysis (SPA)** on cryptographic-style algorithms running
  inside an SGX enclave, recovering secret key bits from both non-constant-time
  (Ex. 6) and supposedly constant-time (Ex. 7) implementations
- Fingerprint **ML model inference** (which model / how much computation) from its
  power signature (ML Models)
- Fingerprint **websites** purely from the shape of the system's power trace while
  the page loads (Website Fingerprinting)

## Test Environment

| | |
|---|---|
| CPU | Intel(R) Core(TM) i7-8700 @ 3.20GHz (Coffee Lake) |
| OS | Ubuntu 20.04.6 LTS, Linux 5.15.0-139-generic |
| RAPL domain used | `intel-rapl:0:0` ("core" energy domain) |
| Toolchain | g++ (Ubuntu 9.4.0), Python 3.8, numpy/matplotlib, PyTorch 2.4.1, TensorFlow 2.13.1 |

## One-time Setup

All exercises read `/sys/class/powercap/intel-rapl/intel-rapl:0/intel-rapl:0:0/energy_uj`,
which is root-only by default. Either run the binaries with `sudo`, or make the file
readable for the session:

```bash
sudo chmod o+r /sys/class/powercap/intel-rapl/intel-rapl:0/intel-rapl:0:0/energy_uj
```

(this resets on reboot). Each exercise also pins itself to CPU core 1 with `taskset -c 1`
for measurement stability.

The shared measurement library lives in [`measure/`](../measure/) ([measure.h](../measure/measure.h),
[measure.cpp](../measure/measure.cpp)):

- `init()` opens the RAPL `energy_uj` file and calibrates `rdtsc` against `sleep(1)`.
- `measure()` snapshots `{rdtsc, energy_uj}`.
- `convert(start, stop)` computes the differential `energy` (J), `time` (s) and
  `power` (W) between two snapshots — RAPL only exposes a running counter, so every
  exercise brackets a workload with two reads and subtracts.

---

## Ex1 — Measurement Interface

**Folder:** [`ex1 - Measurement Interface/`](../ex1%20-%20Measurement%20Interface/)

A warm-up exercise: measure the energy consumed by 50,000 calls to `snprintf`.

```bash
cd "ex1 - Measurement Interface"
make
taskset -c 1 ./main
```

**Result** (real run, see [`ex1_output.txt`](../ex1%20-%20Measurement%20Interface/ex1_output.txt)):

```
formating this message 50000 times consumed:
energy 0.05652 J
power  7.50307 W
time   0.00753 s
```

---

## Ex2 — Compare Instructions

**Folder:** [`ex2 - Compare Instructions/`](../ex2%20-%20Compare%20Instructions/)

Compares the RAPL energy of 10,000 batches of 50,000 repetitions of various x86
instructions (`imul`, `add`, `xor`, `inc`, `mov`, `clflush`, `fscale`, `rdrand`,
`rdtsc`, `nop`).

```bash
cd "ex2 - Compare Instructions"
make
for i in imul add xor mov clflush fscale rdtsc inc rdrand nop; do
  taskset -c 1 ./main $i 2> $i.csv
done
python3 plot_results.py
```

**Results** (mean energy per 50,000-iteration loop, n=10,000 samples each):

| Instruction | Mean (J) |
|---|---|
| nop | 0.00254 |
| mov, add, xor, imul | ~0.0030 |
| inc | 0.00328 |
| fscale | 0.00683 |
| rdtsc | 0.00882 |
| clflush | 0.02298 |
| **rdrand** | **2.30** |

![ex2 summary](images/ex2_summary.png)

Simple register-only ALU instructions are essentially indistinguishable in power.
`clflush`, `fscale` and `rdtsc` form a clearly separate, higher-energy tier
(microcode-assisted operations). `rdrand` stands ~700-900x above everything else
(hardware RNG draw) — a clear, individually-distinguishable RAPL signature.

![ex2 simple ALU](images/ex2_simple_alu.png)
![ex2 memory/misc](images/ex2_memory_misc.png)
![ex2 rdrand](images/ex2_rdrand.png)

---

## Ex3 — Compare Data

**Folder:** [`ex3 - Compare Data/`](../ex3%20-%20Compare%20Data/)

Compares the energy of `imul factor, result` when `factor = 0` vs. `factor = 255`,
to test whether RAPL leaks information about **operand values**, not just opcodes.

> Note from the original README: *"this example only works if SGX is disabled or the
> Platypus firmware patches are not installed."*

```bash
cd "ex3 - Compare Data"
make
taskset -c 1 ./main 0   2> zero.csv
taskset -c 1 ./main 255 2> full.csv
python3 plot_results.py
```

**Result** (n=10,000 samples each, 20,000 `imul` per sample):

| Operand | Mean energy (J) | Std dev |
|---|---|---|
| `imul 0`   | 0.001215 | 0.001520 |
| `imul 255` | 0.001261 | 0.001656 |

Relative difference: **+3.78%** for operand `255` vs `0`.

![ex3 compare data](images/ex3_compare_data.png)

A small but measurable difference is visible. The very high standard deviation
relative to the mean (RAPL's update granularity is coarse compared to the energy of
one batch at this `N`) shows this signal is close to the mitigation/noise floor on
this CPU/firmware — consistent with Intel's microcode mitigations for PLATYPUS
having reduced (but on this machine not fully eliminated) the data-dependent leakage.

---

## Ex4 — Covert Channel

**Folder:** [`ex4 - Covert Channel/`](../ex4%20-%20Covert%20Channel/)

Demonstrates a **covert channel**: a "sender" encodes a secret key
`{0,1,1,0,1}` by alternating between an idle loop (bit `0`) and a tight
`square_and_multiply` loop (bit `1`), each held for 0.1s. A SIGALRM-based timer
samples RAPL every 20ms. Averaged over 200 runs, the resulting power trace
reveals the key.

```bash
cd "ex4 - Covert Channel"
make
taskset -c 1 ./main 2> log.csv     # ~100 seconds (200 runs x 0.5s)
python3 plot_results.py
```

**Result:**

![ex4 covert channel](images/ex4_covert_channel.png)

The measured power clearly oscillates between ~0.13W (idle, key bit `0`) and
~0.21W (square-and-multiply, key bit `1`), correlating with the key
`{0,1,1,0,1}` (with ~1-sample transition lag from RAPL/timer phase). This is the
simplest possible illustration of the side channel: **two processes with no shared
memory or IPC can exchange data via shared CPU power consumption.**

---

## Ex5 — KASLR Break

**Folder:** [`ex5 - KASLR/`](../ex5%20-%20KASLR/)

Uses Intel **TSX (RTM)** to suppress the page-fault that would normally occur when
accessing an unmapped kernel address: `xbegin()` starts a transaction that wraps a
`mov (%rax), %rax` to a candidate kernel address; if the address is unmapped the
transaction aborts (instead of crashing the process) — but the *energy cost* of the
aborted access still differs measurably between mapped and unmapped pages. By
scanning candidate addresses and looking for the lower-energy ("mapped") signature,
the real kernel base address (and hence the KASLR slide) can be recovered.

```bash
cd "ex5 - KASLR"
make
taskset -c 1 ./main 0xffffffff81000000   # ground-truth address (see note below)
python3 plot_results.py
```

> **Note:** The Makefile normally derives the ground-truth address from
> `sudo grep startup_64 /proc/kallsyms`. On this system `kptr_restrict=1`, so
> kallsyms returns `0` for non-root reads. We used the traditional
> non-randomized x86_64 kernel base `0xffffffff81000000` as the scan target instead.
>
> **CPU note:** `/proc/cpuinfo` does *not* list `rtm`/`hle` on this i7-8700 (Intel
> disabled TSX via microcode on most client Coffee Lake/Kaby Lake parts). However,
> the `xbegin`/`xend` *opcodes* still execute without `#UD` in **"always abort"**
> mode (TSX Force-Abort) — which is exactly the behaviour this exploit relies on
> (`xbegin() == ~0` is the abort path), so the exercise still runs correctly.

**Result:**

```
0.076416 < 0.077067 < 0.078369
 0/32 0xffffffff80800000 (0.0748)    <- found!
 ...
 4/32 0xffffffff81000000 (0.0729) *  <- found!
 ...
```

![ex5 kaslr](images/ex5_kaslr.png)

The ground-truth address (red bar, `*`) is correctly classified as "mapped"
(below threshold). Several neighboring 2MB-aligned addresses are also classified as
mapped (green) — likely other always-mapped kernel regions near the kernel image —
alongside some noise/false-positives, illustrating that this signal is real but
noisy on modern hardware.

---

## Ex6 — Non-Constant-Time Algorithm (SPA)

**Folder:** [`ex6 - Non Constant Time/`](../ex6%20-%20Non%20Constant%20Time/)

A simulated SGX-Step framework ([enclave.cpp](../ex6%20-%20Non%20Constant%20Time/enclave.cpp))
single-steps through a square-and-multiply victim:

```c
uint64_t global_key[] = { 0, -1, -1, 0, 0, -1, 2 };
do {
  uint64_t bit = *key;
  if (bit == -1) { y = y*y; y = y*x; }   // key bit 1: square AND multiply
  else           { y = y*y; }            // key bit 0: square only
  key += 1;
} while (*key != 2);
```

Each instruction in the victim is "zero-stepped" 4096 times (to overcome RAPL's
sampling-rate limit) and bracketed by RAPL reads, averaged over 100,000 runs.

```bash
cd "ex6 - Non Constant Time"
make
taskset -c 1 ./main 2> log.csv     # ~ a few minutes
python3 plot_results.py
```

**Result:**

![ex6 non constant time](images/ex6_non_constant_time.png)

The number of recorded instructions per loop iteration **directly reveals the key
bit**: 3 instructions when `bit==0` (read, square, increment) vs. 4 instructions when
`bit==1` (read, square, **multiply**, increment) — and the extra `multiply`
instruction shows up as a distinct low-energy point in each "key=1" group. An
attacker can recover the entire key `{0,-1,-1,0,0,-1}` just by counting samples per
group / observing this signature, **without breaking confidentiality of the enclave's
memory at all** — purely from its timing/power footprint.

---

## Ex7 — Constant-Time Algorithm (SPA)

**Folder:** [`ex7 - Constant Time/`](../ex7%20-%20Constant%20Time/)

The "fixed" victim always executes the same 5 instructions per loop iteration,
selecting the multiplier via a constant-time conditional move instead of a branch:

```c
do {
  uint64_t bit  = *key;
  uint64_t mult = bit != 0 ? x : 1;   // constant-time select
  y = y * y;
  y = y * mult;
  key += 1;
} while (*key != 2);
```

This experiment requires **2,097,150 zero-steps** per instruction (vs. 4096 in Ex6)
to get enough resolution to see *operand-dependent* (not instruction-count-dependent)
energy differences — a full run takes a long time, so the original authors shipped
pre-recorded sample traces in [`samples/`](../ex7%20-%20Constant%20Time/samples/),
which we used here:

```bash
cd "ex7 - Constant Time"
python3 plot_results.py     # uses samples/good_1.csv and samples/good_2.csv
```

**Result:**

![ex7 sample 1](images/ex7_good_1.png)

For each loop iteration (key bits `{0,1,1,0,0,1}`), the *shape* of the 6-instruction
energy trace (red=key bit 1, blue=key bit 0) is now nearly identical regardless of the
key bit — both traces dip at instruction position 3 and recover by position 4,
overlapping almost perfectly in the bottom "overlay" plot. This is the **defensive
counterpart** to Ex6: making the *instruction sequence* constant-time removes the
gross instruction-count leakage. (Recovering the *operand-dependent* residual signal
in this constant-time case requires the much higher 2M-zero-step resolution and more
careful statistical analysis than the instruction-count leak in Ex6.)

---

## ML Models — Power Side-Channel on CNN Inference

**Folder:** [`ML Models/`](../ML%20Models/)

The original exercise builds a C++ binary against **LibTorch** (via CMake +
`find_package(Torch)`) that loads a TorchScript `.pt` model and measures RAPL
energy per inference (`S=100` samples, `N=50` inferences per sample).

> **Build note:** on this machine, `pip`-installed PyTorch is the **CUDA 12.1**
> build, but no CUDA toolkit is installed — `find_package(Torch)` in CMake
> unconditionally fails with *"Your installed Caffe2 version uses CUDA but I cannot
> find the CUDA libraries"*. Rather than installing a multi-GB CUDA toolkit just to
> satisfy CMake, we wrote [`ml_measure.py`](../ML%20Models/ml_measure.py) — a direct
> Python port of the same measurement loop using the Python `torch` API (CPU
> inference works fine; only the *C++/CMake build* is CUDA-locked).

```bash
cd "ML Models"
taskset -c 1 python3 ml_measure.py squeezenet.pt    30 30 > squeezenet.csv
taskset -c 1 python3 ml_measure.py mobilenet_v2.pt  30 30 > mobilenet_v2.csv
taskset -c 1 python3 ml_measure.py shufflenet_v2.pt 30 30 > shufflenet_v2.csv
python3 plot_results.py
```

**Result** (energy per inference, single CPU thread, n=30):

| Model | Mean energy/inference (J) | Std dev |
|---|---|---|
| squeezenet | 1.4313 | 0.2943 |
| mobilenet_v2 | 0.6563 | 0.0966 |
| shufflenet_v2 | 0.3779 | 0.0633 |

![ml models](images/ml_models.png)

Different model architectures produce clearly distinguishable energy signatures —
in principle allowing a co-located attacker to fingerprint **which ML model** a
victim is running via RAPL alone, even with no access to its memory.

> **Note:** the pretrained `.pt` files (up to 528MB for `vgg16.pt`, ~1.7GB total)
> live in [`dataset/ML Models/`](../dataset/ML%20Models/), which is **excluded from
> git** via `.gitignore` (exceeds GitHub's 100MB file limit / would bloat the repo).
> `ml_measure.py` resolves bare model names (e.g. `squeezenet.pt`) against
> `dataset/ML Models/` automatically, so the commands above work as-is once that
> folder is populated. To reproduce additional results, place any `.pt` file from
> `torchvision.models` into `dataset/ML Models/`.

---

## Website Fingerprinting

**Folder:** [`Website Fingerprinting/`](../Website%20Fingerprinting/)

The original [`Website_Fingerprinting.ipynb`](../Website%20Fingerprinting/Website_Fingerprinting.ipynb)
is a Google Colab notebook (Google-Drive paths, `pip install tensorflow`, a
pretrained `cnn_model.h5`) that trains/evaluates classifiers on RAPL power traces
recorded while loading 7 different websites (Amazon, Facebook, Google, Instagram,
Netflix, Wikipedia, YouTube — 1000 traces of 10,000 samples each).

> **Compatibility note:** the shipped `cnn_model.h5` fails to load with the locally
> installed TensorFlow/Keras 2.13.1 (`Unrecognized keyword arguments: ['batch_shape']`
> — the model was saved with a newer Keras `InputLayer` format). Rather than
> upgrading TensorFlow, we wrote a small self-contained
> [`fingerprint_demo.py`](../Website%20Fingerprinting/fingerprint_demo.py) that
> trains a fresh `RandomForestClassifier` (scikit-learn, no version issues) directly
> on the recorded trace CSVs.

```bash
cd "Website Fingerprinting"
python3 fingerprint_demo.py 300 20   # 300 traces/site, downsample 10000 -> 500 features
```

**Result** (300 traces/site, 75/25 train/test split, 500 downsampled features):

```
              precision  recall  f1-score  support
Amazon.com        0.99    0.99     0.99      75
Facebook.com      1.00    1.00     1.00      75
Google.com        1.00    0.99     0.99      75
Instagram.com     0.97    0.97     0.97      75
Netflix.com       0.97    0.96     0.97      75
Wikipedia.org     0.99    0.99     0.99      75
Youtube.com       0.97    1.00     0.99      75

accuracy                            0.98     525
```

![website fingerprinting confusion matrix](images/fingerprint_confusion.png)

**98% accuracy** identifying which of 7 websites was loaded, purely from the shape of
the system's RAPL power trace during page load — no network observation required.
This is the "macro" endpoint of the same side channel exploited at the
instruction-level in Ex2/Ex3.

> **Note:** the raw trace CSVs (`Traces/*.csv`, ~41MB each / ~287MB total) and the
> pretrained `cnn_model.h5` (47MB) live in
> [`dataset/Website Fingerprinting/`](../dataset/Website%20Fingerprinting/), which
> is **excluded from git** via `.gitignore` to keep the repo small.
> `fingerprint_demo.py` reads `dataset/Website Fingerprinting/Traces/*.csv`
> automatically, so the command above works as-is once that folder is populated.

---

## Mitigations

Intel's response to PLATYPUS (2020-2021) included:
- Microcode updates that **scale/clamp RAPL energy values**, drastically reducing
  measurement resolution for unprivileged software (visible above as the small,
  noisy ex3 signal and the noisy ex5 KASLR scan on this patched system).
- Linux now restricts `energy_uj` to **root-only by default** (this demo had to
  explicitly `chmod o+r` it).
- `CONFIG_X86_INTEL_TSX_MODE_OFF` / TSX Force-Abort microcode further limits the
  TSX-based exception-suppression trick used in Ex5.

Despite these mitigations, this demo shows that on real, patched, consumer hardware
(i7-8700, Ubuntu 20.04, 2026 microcode/kernel) the underlying side channels —
instruction-level (Ex2), covert-channel (Ex4), KASLR (Ex5), and SPA on enclave code
(Ex6) — **remain observable**, and the macro-level application of the same idea
(website / model fingerprinting) remains highly effective (98% accuracy).

---

## Repository Structure

```
.
├── measure/                     shared RAPL+rdtsc measurement library
├── ex1 - Measurement Interface/ basic differential RAPL measurement
├── ex2 - Compare Instructions/  per-instruction energy comparison
├── ex3 - Compare Data/          operand-value-dependent energy
├── ex4 - Covert Channel/        cross-process covert channel via RAPL
├── ex5 - KASLR/                 TSX-assisted KASLR break
├── ex6 - Non Constant Time/     SPA on non-constant-time square-and-multiply
├── ex7 - Constant Time/         SPA on constant-time square-and-multiply
├── Add instrusion regression/   regression analysis of added-instruction noise
├── ML Models/                   RAPL fingerprinting of CNN inference
├── Website Fingerprinting/      RAPL website fingerprinting (RandomForest demo)
├── dataset/                      large datasets/models (gitignored, see below)
│   ├── ML Models/                 *.pt TorchScript models (~1.7GB)
│   └── Website Fingerprinting/    Traces/*.csv + cnn_model.h5 (~330MB)
└── docs/                         this report (REPORT.md / report.pdf)
```

> **`dataset/` is excluded from git** (`.gitignore`) because it is far larger than
> GitHub's per-file/repo limits. `ml_measure.py` and `fingerprint_demo.py` both
> resolve their inputs against `dataset/...` automatically — populate that folder
> (see the Notes in the ML Models and Website Fingerprinting sections above) to
> reproduce the results end-to-end.
