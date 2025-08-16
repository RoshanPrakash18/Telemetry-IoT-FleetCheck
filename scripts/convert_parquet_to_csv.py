#!/usr/bin/env python3
"""
Script to convert parquet files to CSV format.

Usage:
    python convert_parquet_to_csv.py [input_parquet_file] [output_csv_file]
    
If no arguments provided, it will convert the default vehicle_telemetry.parquet file.
"""

import pandas as pd
import argparse
import os
import sys
from pathlib import Path

def convert_parquet_to_csv(parquet_path, csv_path):
    """Convert a parquet file to CSV format."""
    try:
        print(f"Reading parquet file: {parquet_path}")
        df = pd.read_parquet(parquet_path)
        
        print(f"Converting to CSV and saving to: {csv_path}")
        df.to_csv(csv_path, index=False)
        
        print(f"✅ Successfully converted {parquet_path} to {csv_path}")
        print(f"📊 Shape: {df.shape[0]} rows × {df.shape[1]} columns")
        print(f"📋 Columns: {list(df.columns)}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error converting file: {str(e)}")
        return False

def main():
    parser = argparse.ArgumentParser(description='Convert parquet files to CSV format')
    parser.add_argument('input', nargs='?', 
                       default='data/raw/vehicle_telemetry.parquet',
                       help='Input parquet file path (default: data/raw/vehicle_telemetry.parquet)')
    parser.add_argument('output', nargs='?',
                       help='Output CSV file path (default: same as input with .csv extension)')
    
    args = parser.parse_args()
    
    # Set default output path if not provided
    if args.output is None:
        args.output = str(Path(args.input).with_suffix('.csv'))
    
    # Check if input file exists
    if not os.path.exists(args.input):
        print(f"❌ Input file not found: {args.input}")
        sys.exit(1)
    
    # Create output directory if it doesn't exist
    output_dir = os.path.dirname(args.output)
    if output_dir and not os.path.exists(output_dir):
        os.makedirs(output_dir)
    
    # Convert the file
    success = convert_parquet_to_csv(args.input, args.output)
    
    if success:
        print(f"\n🎉 Conversion completed successfully!")
        print(f"📁 Output file: {args.output}")
    else:
        sys.exit(1)

if __name__ == "__main__":
    main()
