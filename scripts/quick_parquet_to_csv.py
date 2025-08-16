#!/usr/bin/env python3
"""Quick one-liner to convert parquet to CSV."""

import pandas as pd
import sys

if len(sys.argv) != 2:
    print("Usage: python quick_parquet_to_csv.py <file.parquet>")
    sys.exit(1)

file = sys.argv[1]
df = pd.read_parquet(file)
csv_file = file.replace('.parquet', '.csv')
df.to_csv(csv_file, index=False)
print(f"✅ Converted {file} -> {csv_file}")
