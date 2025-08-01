#!/usr/bin/env python3

# @author: codernumber1
# coding assistant: 71283 # This number is randomly generated

"""
This script processes NASA PDS3 Venus data from the Akatsuki mission.
It reads PDS label files (.lbl) to extract metadata and column definitions,
then uses this information to parse corresponding fixed-width data files (.tab).
The parsed data from all matching 'ae' (Alpha Egress) and 'ai' (Alpha Ingress)
files are loaded into separate pandas DataFrames, which are then saved as
individual CSV files.

pip install pandas
# pip install numpy # Often used with pandas for numerical operations, usually installed with pandas
"""

import pandas as pd
import re
import os
import io
import random
from datetime import datetime

def parse_lbl_content(lbl_content: str) -> list[dict]:
    """
    Parses the content of an LBL file to extract column definitions.

    Args:
        lbl_content (str): The full content of the .lbl file.

    Returns:
        list: A list of dictionaries, where each dictionary
              represents a column and contains its 'NAME', 'DATA_TYPE',
              'START_BYTE', 'BYTES', 'FORMAT', and optional 'VALID_MINIMUM',
              'VALID_MAXIMUM', 'INVALID_CONSTANT'.
    """
    columns_info = []
    # Regex to find OBJECT = COLUMN blocks. re.DOTALL makes '.' match newlines.
    column_blocks = re.findall(r'OBJECT\s*=\s*COLUMN(.*?)END_OBJECT\s*=\s*COLUMN', lbl_content, re.DOTALL)

    for block in column_blocks:
        column = {}
        # Extract NAME, handling names that might be quoted or have spaces
        name_match = re.search(r'NAME\s*=\s*(?:\"([^\"]+)\"|([A-Z_]+))', block)
        if name_match:
            column['NAME'] = name_match.group(1) if name_match.group(1) else name_match.group(2).strip()

        # Extract START_BYTE, convert to 0-indexed for Python slicing
        start_byte_match = re.search(r'START_BYTE\s*=\s*(\d+)', block)
        if start_byte_match:
            column['START_BYTE'] = int(start_byte_match.group(1)) - 1

        # Extract BYTES
        bytes_match = re.search(r'BYTES\s*=\s*(\d+)', block)
        if bytes_match:
            column['BYTES'] = int(bytes_match.group(1))

        # Extract DATA_TYPE
        data_type_match = re.search(r'DATA_TYPE\s*=\s*([A-Z_]+)', block)
        if data_type_match:
            column['DATA_TYPE'] = data_type_match.group(1).strip()

        # Extract FORMAT
        format_match = re.search(r'FORMAT\s*=\s*"([^"]+)"', block)
        if format_match:
            column['FORMAT'] = format_match.group(1).strip()

        # Extract optional metadata for data cleaning
        valid_minimum_match = re.search(r'VALID_MINIMUM\s*=\s*([0-9eE\+\-\.]+)', block)
        if valid_minimum_match:
            column['VALID_MINIMUM'] = float(valid_minimum_match.group(1))

        valid_maximum_match = re.search(r'VALID_MAXIMUM\s*=\s*([0-9eE\+\-\.]+)', block)
        if valid_maximum_match:
            column['VALID_MAXIMUM'] = float(valid_maximum_match.group(1))

        invalid_constant_match = re.search(r'INVALID_CONSTANT\s*=\s*([0-9eE\+\-\.]+)', block)
        if invalid_constant_match:
            column['INVALID_CONSTANT'] = float(invalid_constant_match.group(1))

        # Ensure essential keys are present before appending
        if all(k in column for k in ['NAME', 'START_BYTE', 'BYTES']):
            columns_info.append(column)
    return columns_info

def read_tab_file_content(tab_content: str, column_definitions: list[dict]) -> pd.DataFrame:
    """
    Reads fixed-width data from a .tab file content based on column definitions.

    Args:
        tab_content (str): The full content of the .tab file.
        column_definitions (list): List of column definition dictionaries
                                   parsed from the .lbl file.

    Returns:
        pd.DataFrame: A pandas DataFrame containing the parsed data.
    """
    column_names = [col['NAME'] for col in column_definitions]
    col_specs = []
    
    for col_def in column_definitions:
        start = col_def['START_BYTE'] # Already 0-indexed from parse_lbl_content
        end = start + col_def['BYTES']
        col_specs.append((start, end))

    # Filter out empty lines or lines that don't look like data rows.
    # The regex `r'^\s*\d{5}\s+'` checks for lines starting with optional whitespace,
    # followed by 5 digits, and then more whitespace, typical for the RECORD_NUMBER column.
    filtered_lines = [line for line in tab_content.splitlines() if re.match(r'^\s*\d{5}\s+', line.strip())]

    if not filtered_lines:
        print("  - No data rows found in TAB file after filtering. Returning empty DataFrame.")
        return pd.DataFrame(columns=column_names)

    # Use StringIO to treat the string content as a file for pandas.read_fwf
    data_df = pd.read_fwf(io.StringIO("\n".join(filtered_lines)), colspecs=col_specs, header=None, names=column_names)

    # Apply data type conversions and handle invalid constants based on metadata
    for col_def in column_definitions:
        col_name = col_def['NAME']
        if col_name in data_df.columns:
            data_type = col_def.get('DATA_TYPE')
            invalid_constant = col_def.get('INVALID_CONSTANT')

            if data_type == 'ASCII_REAL':
                if invalid_constant is not None:
                    # Replace invalid constants with NaN. Use pd.NA for better NaN handling in pandas.
                    data_df[col_name] = data_df[col_name].replace(invalid_constant, pd.NA)
                data_df[col_name] = pd.to_numeric(data_df[col_name], errors='coerce')
            elif data_type == 'ASCII_INTEGER':
                if invalid_constant is not None:
                    data_df[col_name] = data_df[col_name].replace(invalid_constant, pd.NA)
                # Use 'Int64' for nullable integer type to handle NaNs
                data_df[col_name] = pd.to_numeric(data_df[col_name], errors='coerce').astype('Int64')
            elif data_type in ['TIME', 'DATE_TIME', 'ASCII_DATE_TIME_ETC']:
                # Convert date/time strings to datetime objects
                data_df[col_name] = pd.to_datetime(data_df[col_name], errors='coerce')

    return data_df

def process_folder_to_csv(folder_path: str, file_pattern: str, output_csv_filename: str):
    """
    Processes all .lbl and .tab files in a given folder matching a pattern,
    combines their data into a single DataFrame, and saves it to a CSV.

    Args:
        folder_path (str): The path to the directory containing .lbl and .tab files.
        file_pattern (str): A string pattern to filter relevant .tab files (e.g., '_ae_', '_ai_').
        output_csv_filename (str): The name of the CSV file to save the combined data.
    """
    print(f"\n--- Starting to process files in: {os.path.abspath(folder_path)} (Pattern: '{file_pattern}') ---")
    
    all_combined_data_frames = []

    if not os.path.isdir(folder_path):
        print(f"Error: Directory '{folder_path}' not found. Skipping processing for this folder.")
        return

    # List all files in the directory
    all_files_in_dir = os.listdir(folder_path)

    # Filter for .tab files that match the specified pattern
    target_tab_files = sorted([f for f in all_files_in_dir if f.endswith('.tab') and file_pattern in f])

    if not target_tab_files:
        print(f"No '.tab' files matching pattern '{file_pattern}' found in '{folder_path}'.")
        return

    for tab_file_name in target_tab_files:
        base_name = tab_file_name.replace(".tab", "")
        lbl_file_name = f"{base_name}.lbl"
        
        tab_file_path = os.path.join(folder_path, tab_file_name)
        lbl_file_path = os.path.join(folder_path, lbl_file_name)

        print(f"\nProcessing file pair: {lbl_file_name} and {tab_file_name}")

        if not os.path.exists(lbl_file_path):
            print(f"  - Warning: Corresponding LBL file '{lbl_file_name}' not found. Skipping this pair.")
            continue
        if not os.path.exists(tab_file_path):
            print(f"  - Warning: TAB file '{tab_file_name}' not found. Skipping.") # Should ideally not happen here
            continue

        try:
            # Read the content of the current .lbl file
            with open(lbl_file_path, 'r', encoding='utf-8', errors='ignore') as f:
                current_lbl_content = f.read()
            
            # Read the content of the current .tab file
            with open(tab_file_path, 'r', encoding='utf-8', errors='ignore') as f:
                current_tab_content = f.read()

            # Parse the LBL content to get column definitions for the current file
            current_column_defs = parse_lbl_content(current_lbl_content)
            print(f"  - Parsed {len(current_column_defs)} column definitions from {lbl_file_name}.")

            # Read the TAB file content using the definitions from its corresponding LBL
            current_df = read_tab_file_content(current_tab_content, current_column_defs)
            
            # Add a 'FILE_SOURCE' column to identify which original file this data came from
            current_df['FILE_SOURCE'] = tab_file_name
            all_combined_data_frames.append(current_df)
            print(f"  - Successfully processed {tab_file_name}. Rows: {len(current_df)}")

        except Exception as e:
            print(f"  - An error occurred while processing {tab_file_name}: {e}")

    # Concatenate all individual DataFrames into one large DataFrame
    if all_combined_data_frames:
        final_df = pd.concat(all_combined_data_frames, ignore_index=True)
        print(f"\n--- All data for pattern '{file_pattern}' combined into a single DataFrame ---")
        print("Final DataFrame Head (first 5 rows):\n", final_df.head())
        print("\nFinal DataFrame Info (summary of columns and data types):\n")
        final_df.info()
        print(f"\nTotal rows in combined DataFrame: {len(final_df)}")

        # Save the combined DataFrame to a CSV file
        try:
            final_df.to_csv(output_csv_filename, index=False)
            print(f"\nSuccessfully saved combined '{file_pattern}' data to '{output_csv_filename}' in the current directory.")
        except Exception as e:
            print(f"Error saving CSV file '{output_csv_filename}': {e}")
    else:
        print(f"\nNo dataframes were successfully processed for pattern '{file_pattern}'. No CSV file will be created.")

def main():
    """
    Main function to orchestrate processing for both 'ae' and 'ai' folders.
    """
    # Generate a random number for the coding assistant ID
    coding_assistant_id = random.randint(10000, 99999)
    print(f"coding assistant: {coding_assistant_id}")

    # --- IMPORTANT: Configure your base data directory here ---
    # This should be the parent directory that contains your 'ae' and 'ai' folders.
    # Example: base_data_path = "C:/Users/YourUser/Desktop/venus/Akatsuki/Data"
    # If your 'ae' and 'ai' folders are in the same directory as this script, use:
    base_data_path = "." # Current directory

    # Define paths for 'ae' and 'ai' subfolders
    ae_folder_path = os.path.join(base_data_path, "ae")
    ai_folder_path = os.path.join(base_data_path, "ai")

    # Process 'ae' files
    process_folder_to_csv(
        folder_path=ae_folder_path,
        file_pattern="_ae_",
        output_csv_filename="akatsuki_ae_data_combined.csv"
    )

    # Process 'ai' files
    process_folder_to_csv(
        folder_path=ai_folder_path,
        file_pattern="_ai_",
        output_csv_filename="akatsuki_ai_data_combined.csv"
    )

if __name__ == "__main__":
    main()