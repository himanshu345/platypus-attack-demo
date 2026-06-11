#!/usr/bin/env python3
"""
Self-contained Website Fingerprinting demo using the recorded RAPL power
traces in ../dataset/Website Fingerprinting/Traces/*.csv.

The original Website_Fingerprinting.ipynb is a Google Colab notebook tied to
Google Drive paths and a pretrained cnn_model.h5 that fails to load with the
locally installed Keras version (saved with a newer Keras 'batch_shape'
InputLayer format). This script instead trains a fresh classifier directly
on the local trace data, demonstrating the same core result: a website can
be identified from the shape of its CPU power trace alone.

Usage: python3 fingerprint_demo.py [rows_per_site] [downsample_factor]
"""
import sys
import glob
import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from sklearn.preprocessing import LabelEncoder
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, confusion_matrix, ConfusionMatrixDisplay

ROWS_PER_SITE = int(sys.argv[1]) if len(sys.argv) > 1 else 300
DOWNSAMPLE = int(sys.argv[2]) if len(sys.argv) > 2 else 20

TRACES_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "dataset", "Website Fingerprinting", "Traces")

trace_cols = [f"Trace_{i}" for i in range(1, 10001, DOWNSAMPLE)]
usecols = ["Website"] + trace_cols

X_parts, y_parts = [], []
for path in sorted(glob.glob(os.path.join(TRACES_DIR, "*_power_traces.csv"))):
    df = pd.read_csv(path, usecols=usecols, nrows=ROWS_PER_SITE)
    X_parts.append(df[trace_cols].to_numpy(dtype=np.float32))
    y_parts.append(df["Website"].to_numpy())
    print(f"loaded {path}: {df.shape}")

X = np.vstack(X_parts)
y = np.concatenate(y_parts)

le = LabelEncoder()
y_enc = le.fit_transform(y)

X_train, X_test, y_train, y_test = train_test_split(
    X, y_enc, test_size=0.25, random_state=42, stratify=y_enc
)

clf = RandomForestClassifier(n_estimators=200, random_state=42, n_jobs=-1)
clf.fit(X_train, y_train)
y_pred = clf.predict(X_test)

report = classification_report(y_test, y_pred, target_names=le.classes_)
print(report)
with open("classification_report.txt", "w") as f:
    f.write(f"rows_per_site={ROWS_PER_SITE} downsample={DOWNSAMPLE} "
            f"features={len(trace_cols)} train={len(X_train)} test={len(X_test)}\n\n")
    f.write(report)

cm = confusion_matrix(y_test, y_pred)
disp = ConfusionMatrixDisplay(confusion_matrix=cm, display_labels=le.classes_)
fig, ax = plt.subplots(figsize=(8, 8))
disp.plot(ax=ax, xticks_rotation=45, colorbar=False)
plt.title("Website Fingerprinting via RAPL Power Traces\n(RandomForest on subsampled traces)")
plt.tight_layout()
plt.savefig("plot_confusion_matrix.png", dpi=120)
plt.close()
print("saved plot_confusion_matrix.png and classification_report.txt")
