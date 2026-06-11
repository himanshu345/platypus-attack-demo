import numpy as np
import matplotlib.pyplot as plt

# Loop through files file0.csv to file999.csv
filename0 = f"add0.csv"
try:
    data = np.loadtxt(filename0, delimiter=';')

    # Create histogram and plot
    hist, bins = np.histogram(data, bins=50)
    plt.plot(bins[1:], hist, label=f"file0")

except Exception as e:
    print(f"Error reading {filename0}: {e}")
filenamenoise = f"add_noise0.csv"
try:
    data = np.loadtxt(filenamenoise, delimiter=';')

    # Create histogram and plot
    hist, bins = np.histogram(data, bins=50)
    plt.plot(bins[1:], hist, label=f"filenoise")

except Exception as e:
    print(f"Error reading {filenamenoise}: {e}")

plt.ylabel("Density")
plt.xlabel("Energy in uJ")
plt.title("Instruction Comparison")
plt.legend(fontsize='small', ncol=4, bbox_to_anchor=(1.05, 1), loc='upper left')  # Adjust legend for clarity
plt.grid()
plt.tight_layout()  # Adjust layout to prevent overlap
plt.show()
