# Platypus Attack - Complete Demo

This repository is a fully-run, real-hardware demo of the IAIK PLATYPUS
educational samples (Ex1-Ex7), plus the bonus **ML Models** power
side-channel and **Website Fingerprinting** exercises.

Every exercise has been built and executed end-to-end on an
**Intel i7-8700, Ubuntu 20.04.6 LTS (kernel 5.15.0-139)**, with the
recorded CSV data, generated plots, and full write-up checked into this
repo:

- **[docs/REPORT.md](docs/REPORT.md)** - full write-up: background,
  environment/setup, and per-exercise description + how-to-run commands +
  real measured results/plots for every exercise.
- **[docs/report.pdf](docs/report.pdf)** - the same report as a PDF
  (built with `pdflatex docs/report.tex`).
- **[docs/images/](docs/images/)** - all result plots (PNG).

### Quick Results Summary

| Exercise | Result |
|---|---|
| Ex1 | 50,000x `snprintf` consumed 0.0565 J (7.50 W avg, 7.5 ms) |
| Ex2 | `rdrand` consumes ~2.30 J/loop, ~700-900x more than `nop`/`mov`/`add`/`xor`/`imul` (~0.003 J) |
| Ex3 | `imul 255` consumes +3.78% more energy than `imul 0` (data-dependent leakage) |
| Ex4 | Covert channel recovers key `{0,1,1,0,1}` from a 0.13W/0.21W power oscillation |
| Ex5 | TSX-based KASLR scan correctly classifies the kernel base address as "mapped" |
| Ex6 | SPA recovers secret key `{0,-1,-1,0,0,-1}` from instruction-count leakage (non-constant-time) |
| Ex7 | Constant-time victim's per-instruction power traces overlap for both key bits (mitigated) |
| ML Models | squeezenet/mobilenet_v2/shufflenet_v2 each have a distinct energy/inference signature |
| Website Fingerprinting | RandomForest classifier reaches **98% accuracy** identifying 1 of 7 websites from its RAPL power trace |

See [docs/REPORT.md](docs/REPORT.md) for full details, commands, and plots.

### Dataset folder

The `ML Models` and `Website Fingerprinting` exercises depend on large
pretrained models / recorded traces (~2GB total) that are **not committed to
git** (see `.gitignore`). To reproduce those two sections, populate:

```
dataset/
├── ML Models/                  # *.pt TorchScript models from torchvision.models
└── Website Fingerprinting/
    ├── Traces/                 # <Website>_power_traces.csv files
    └── cnn_model.h5
```

`ml_measure.py` and `fingerprint_demo.py` automatically resolve their inputs
against this `dataset/` folder.

---

### What is the Platypus Attack
The Platypus attack is a collection of software-based power side-channel attacks, published in November 2020.
This repository provides samples for the attacks discussed in the actual paper.

For more information please visit the official [site](https://platypusattack.com). Or you can find the paper at [here](https://platypusattack.com/platypus.pdf).

### Note
All these examples were tested on Intel CPUs, AMD CPUs also expose the RAPL interface, and therefore, these examples should work on AMD as well. Except the KASLR break which is using TSX. 

### Setup
These samples use the exposed RAPL interface, a Linux-based OS with the [PowerCap](https://www.kernel.org/doc/html/latest/power/powercap/powercap.html) framework installed.
The presence of the interface can be tested by executing:

    sudo cat /sys/class/powercap/intel-rapl:0/energy_uj 

If the above results in error, please execute the following command:

    sudo apt update
    sudo apt install powercap-utils 

All of the provided samples contain Makefiles to build the example. Therefore a basic compiler toolchain (gcc, g++, ld, make) must be installed.

If no toolchain is installed, execute:

    sudo apt update
    sudo apt install build-essential

Some of the examples provide a visual representation of the data by executing a python script. Therefore, make sure `python3` is installed:

    sudo apt update
    sudo apt install python3
    sudo apt install pip3

The plot scripts use `numpy` and `matplotlib`, install these with:

    python3 -m pip install numpy
    python3 -m pip install matplotlib
     
### Example Summary

#### Ex1
Get in touch with the measurement interface.

#### Ex2 
Compare the energy consumption of different instructions.

#### Ex3
Compare the energy consumption of different data operands.

#### Ex4
A basic covert channel which measures the energy periodically in the background.

#### Ex5 
Kernel Address Space Layout randomization break using TSX.
(This example only works when the CPU supports TSX)

#### Ex6
Using a simulation of [SGX-Step](https://github.com/jovanbulck/sgx-step) to extract secret information of a square and multiply algorithm, which is non constant time.

#### Ex7
Using a simulation of [SGX-Step](https://github.com/jovanbulck/sgx-step) to extract secret information of a square and multiply algorithm, which is constant time.
