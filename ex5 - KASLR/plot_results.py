import re
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

with open("ex5_output.txt") as f:
    lines = f.readlines()

header = lines[0]
mapped, threshold, unmapped = [float(x) for x in re.findall(r"[\d.]+", header)]

addrs, energies, is_real, is_found = [], [], [], []
for line in lines[1:]:
    m = re.match(r"\s*\d+/32\s+(0x[0-9a-f]+)\s+\(([\d.]+)\)\s*(\*)?\s*(<- found!)?", line)
    if not m:
        continue
    addrs.append(m.group(1))
    energies.append(float(m.group(2)))
    is_real.append(bool(m.group(3)))
    is_found.append(bool(m.group(4)))

x = np.arange(len(addrs))
colors = ["tab:red" if r else ("tab:green" if f else "tab:blue") for r, f in zip(is_real, is_found)]

plt.figure(figsize=(12, 5))
plt.bar(x, energies, color=colors)
plt.axhline(threshold, color="black", linestyle="--", label=f"threshold = {threshold:.4f}")
plt.xticks(x, addrs, rotation=90, fontsize=7)
plt.ylabel("Energy (J) - lower means 'mapped'")
plt.title("RAPL KASLR scan: red = ground-truth address, green = classified as mapped, blue = classified as unmapped")
plt.legend()
plt.tight_layout()
plt.savefig("plot_kaslr.png", dpi=120)
plt.close()
print("saved plot_kaslr.png")
print(f"mapped(real)={mapped}  threshold={threshold}  unmapped(start)={unmapped}")
