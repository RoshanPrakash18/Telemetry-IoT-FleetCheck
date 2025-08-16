#!/usr/bin/env python3
"""
Simple utility to convert parquet to CSV.

Usage:
    python parquet2csv.py data/raw/vehicle_telemetry.parquet
    python parquet2csv.py input.parquet output.csv
"""

import sys
import os
import pandas as pd
from pathlib import Path

def convert_file(input_file, output_file=None):
    """Convert a single parquet file to CSV."""
    if output_file is None:
        output_file = str(Path(input_file).with_suffix('.csv'))
    
    if not os.path.exists(input_file):
        print(f"Error: Input file '{input_file}' not found.")
        return False
    
    try:
        print(f"Reading: {input_file}")
        df = pd.read_parquet(input_file)
        
        print(f"Writing: {output_file}")
        df.to_csv(output_file, index=False)
        
        print(f"✅ Converted {input_file} -> {output_file}")
        print(f"   Shape: {df.shape[0]} rows, {df.shape[1]} columns")
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python parquet2csv.py <input.parquet> [output.csv]")
        sys.exit(1)
    
    input_file = sys.argv[1]
    output_file = sys.argv[2] if len(sys.argv) > 2 else None
    
    convert_file(input_file, output_file)
