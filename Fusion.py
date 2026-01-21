#!/usr/bin/env python3
import os
import argparse
from tqdm import tqdm
import tkinter as tk
from tkinter import filedialog

def count_lines(filename):
    """Count the number of lines in a file."""
    with open(filename, 'r', encoding='utf-8') as f:
        return sum(1 for _ in f)

def combine_files(input_files, output_file):
    """Combine multiple text files with progress bar."""
    # Count lines in each file and prepare for progress tracking
    file_stats = []
    total_lines = 0
    
    for file_path in input_files:
        lines = count_lines(file_path)
        total_lines += lines
        file_stats.append((file_path, lines))
        print(f"File: {file_path}: {lines} lines")
    
    print(f"Combined total: {total_lines} lines")
    
    # Create output file and combine the content
    with open(output_file, 'w', encoding='utf-8') as outfile:
        for file_path, line_count in file_stats:
            with open(file_path, 'r', encoding='utf-8') as infile:
                with tqdm(total=line_count, desc=f"Processing {os.path.basename(file_path)}", unit="lines") as pbar:
                    for line in infile:
                        outfile.write(line)
                        pbar.update(1)
    
    print(f"Files successfully combined into {output_file}")

def browse_files(title="Select files"):
    """Open a file browser dialog and return multiple selected file paths."""
    root = tk.Tk()
    root.withdraw()  # Hide the main window
    file_paths = filedialog.askopenfilenames(title=title, filetypes=[("Text files", "*.txt"), ("All files", "*.*")])
    return list(file_paths)  # Convert tuple to list

def browse_save_file(title="Save file as"):
    """Open a file browser dialog for saving a file and return the selected path."""
    root = tk.Tk()
    root.withdraw()  # Hide the main window
    file_path = filedialog.asksaveasfilename(
        title=title, 
        filetypes=[("Text files", "*.txt"), ("All files", "*.*")],
        defaultextension=".txt"  # Ensure default extension is .txt
    )
    
    # If the user didn't add .txt extension and didn't select any other extension,
    # append .txt to ensure text file format
    if file_path and not os.path.splitext(file_path)[1]:
        file_path += '.txt'
        
    return file_path

def main():
    parser = argparse.ArgumentParser(description='Combine multiple text files with progress bar.')
    parser.add_argument('--input', nargs='+', help='Paths to the input files')
    parser.add_argument('--output', help='Path to the output file (will be in .txt format)')
    parser.add_argument('--gui', action='store_true', help='Use GUI file browser instead of command line arguments')
    
    args = parser.parse_args()
    
    # If --gui flag is provided or no required arguments are provided, use GUI
    if args.gui or (not args.input and not args.output):
        print("Opening file browser dialogs...")
        
        input_files = browse_files("Select input files (can select multiple)")
        if not input_files:
            print("Input file selection cancelled.")
            return
        
        output_file = browse_save_file("Save combined file as")
        if not output_file:
            print("Output file selection cancelled.")
            return
    else:
        # Use command line arguments
        if not args.input or not args.output:
            parser.print_help()
            return
        
        input_files = args.input
        output_file = args.output
        
        # Ensure output has .txt extension
        if not output_file.endswith('.txt'):
            output_file += '.txt'
    
    # Check if input files exist
    for file_path in input_files:
        if not os.path.isfile(file_path):
            print(f"Error: File {file_path} does not exist")
            return
    
    # Combine files
    combine_files(input_files, output_file)

if __name__ == "__main__":
    main()