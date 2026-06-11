#!/usr/bin/env python3
"""
RAPL energy measurement for TorchScript (.pt) model inference.

This is a Python port of main.cpp / measure.cpp for systems where the
CMake + LibTorch (C++) build cannot be configured (e.g. a CUDA-enabled
torch wheel is installed but no CUDA toolkit is present, so
`find_package(Torch)` fails). It performs the same differential RAPL
measurement: read energy_uj before/after running N forward passes,
repeated S times.

Models are looked up in ../dataset/ML Models/ if the given path does not
exist as-is, so e.g. `python3 ml_measure.py squeezenet.pt` resolves to
`../dataset/ML Models/squeezenet.pt`.

Usage: python3 ml_measure.py <model.pt> [S] [N]
Output: one energy-per-inference value (Joules) per line on stdout.
"""
import os
import sys
import torch

RAPL_PATH = "/sys/class/powercap/intel-rapl/intel-rapl:0/intel-rapl:0:0/energy_uj"
DATASET_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "dataset", "ML Models")


def read_energy_uj():
    with open(RAPL_PATH) as f:
        return int(f.read())


def resolve_model_path(model_path):
    if os.path.exists(model_path):
        return model_path
    candidate = os.path.join(DATASET_DIR, model_path)
    if os.path.exists(candidate):
        return candidate
    raise FileNotFoundError(f"model not found: {model_path} (also tried {candidate})")


def main():
    if len(sys.argv) < 2:
        print(f"usage: {sys.argv[0]} <model.pt> [S] [N]", file=sys.stderr)
        return 1

    model_path = resolve_model_path(sys.argv[1])
    S = int(sys.argv[2]) if len(sys.argv) > 2 else 100
    N = int(sys.argv[3]) if len(sys.argv) > 3 else 50

    torch.set_num_threads(1)

    model = torch.jit.load(model_path)
    model.eval()

    x = torch.rand(1, 3, 224, 224)

    with torch.no_grad():
        for _ in range(10):
            model(x)

        for _ in range(S):
            start = read_energy_uj()
            for _ in range(N):
                model(x)
            stop = read_energy_uj()

            energy_per_inference = (stop - start) / 1e6 / N  # Joules
            print(energy_per_inference)


if __name__ == "__main__":
    main()
