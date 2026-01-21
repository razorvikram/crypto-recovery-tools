import os
import time
import argparse
import tkinter as tk
from tkinter import filedialog
from collections import defaultdict
from tqdm import tqdm

def browse_file(title="Select File", file_types=[("Text files", "*.txt"), ("All files", "*.*")]):
    """Open a file browser dialog and return the selected file path"""
    root = tk.Tk()
    root.withdraw()  # Hide the main window
    file_path = filedialog.askopenfilename(title=title, filetypes=file_types)
    root.destroy()
    return file_path

def browse_save_file(title="Save File", default_ext=".txt", file_types=[("Text files", "*.txt"), ("All files", "*.*")]):
    """Open a save file dialog and return the selected file path"""
    root = tk.Tk()
    root.withdraw()  # Hide the main window
    file_path = filedialog.asksaveasfilename(title=title, defaultextension=default_ext, filetypes=file_types)
    root.destroy()
    return file_path

def count_lines_with_progress(file_path):
    """Count lines in a file with progress tracking"""
    # Get file size for progress estimation
    file_size = os.path.getsize(file_path)
    
    total_lines = 0
    bytes_read = 0
    
    with open(file_path, 'rb') as f:
        # Use tqdm to show progress based on file size
        pbar = tqdm(total=file_size, desc="Counting lines", unit="B", unit_scale=True)
        
        # Read in chunks to avoid loading the entire file
        chunk_size = 1024 * 1024  # 1MB chunks
        
        while True:
            chunk = f.read(chunk_size)
            if not chunk:
                break
            
            # Count newlines in this chunk
            total_lines += chunk.count(b'\n')
            bytes_read += len(chunk)
            pbar.update(len(chunk))
        
        pbar.close()
    
    # Add 1 if file doesn't end with newline
    with open(file_path, 'rb') as f:
        f.seek(max(0, os.path.getsize(file_path) - 1))
        if f.read(1) != b'\n':
            total_lines += 1
    
    return total_lines

def process_file(input_path, output_path=None, remove_duplicates=False):
    """
    Process the file to identify duplicate lines and optionally remove them
    
    Args:
        input_path (str): Path to the input file
        output_path (str, optional): Path to save the output file with duplicates removed
        remove_duplicates (bool): Whether to remove duplicates (save only first occurrence)
    """
    if not input_path:
        print("No input file selected.")
        return
        
    if not os.path.exists(input_path):
        print(f"Error: Input file '{input_path}' does not exist.")
        return
    
    # If no output path is provided but we want to remove duplicates,
    # create a default output path
    if remove_duplicates and not output_path:
        base, ext = os.path.splitext(input_path)
        output_path = f"{base}_no_duplicates{ext}"
    
    print(f"File: {os.path.basename(input_path)} ({os.path.getsize(input_path) / (1024*1024):.2f} MB)")
    
    # First pass: Count lines with progress bar
    total_lines = count_lines_with_progress(input_path)
    print(f"Total lines: {total_lines:,}")
    
    # Second pass: Identify duplicates
    print(f"Processing file to identify duplicates...")
    duplicate_lines = defaultdict(list)
    seen_lines = set()
    unique_lines = []
    
    start_time = time.time()
    
    with open(input_path, 'r', encoding='utf-8', errors='replace') as f:
        for line_num, line in enumerate(tqdm(f, total=total_lines, desc="Finding duplicates", unit="lines")):
            line = line.rstrip('\n')
            
            if line in seen_lines:
                # This is a duplicate
                duplicate_lines[line].append(line_num + 1)  # +1 for human-readable line numbers
            else:
                seen_lines.add(line)
                if remove_duplicates:
                    unique_lines.append(line)
    
    # Report results
    elapsed = time.time() - start_time
    duplicate_count = len(duplicate_lines)
    unique_count = len(seen_lines)
    
    print(f"\nResults:")
    print(f"- Processed {total_lines:,} lines in {elapsed:.2f} seconds")
    print(f"- Found {unique_count:,} unique lines")
    print(f"- Found {duplicate_count:,} lines with duplicates")
    
    # Display some sample duplicates (limit to 5)
    if duplicate_count > 0:
        print("\nSample duplicates:")
        for i, (line, positions) in enumerate(list(duplicate_lines.items())[:5], 1):
            # Truncate long lines for display
            display_line = line if len(line) < 80 else line[:77] + "..."
            print(f"{i}. '{display_line}' appears at lines: {', '.join(str(pos) for pos in positions[:10])}" + 
                  (f" and {len(positions) - 10} more locations" if len(positions) > 10 else ""))
    
    # Save unique lines if requested
    if remove_duplicates:
        print(f"\nSaving file with duplicates removed to: {output_path}")
        with open(output_path, 'w', encoding='utf-8') as out_f:
            for line in tqdm(unique_lines, desc="Saving unique lines", unit="lines"):
                out_f.write(line + '\n')
        
        print(f"Done! Removed {total_lines - len(unique_lines):,} duplicate lines.")
        print(f"Output file size: {os.path.getsize(output_path) / (1024*1024):.2f} MB")

def main():
    parser = argparse.ArgumentParser(description="Identify and remove duplicate lines from large text files")
    parser.add_argument("-i", "--input", help="Path to the input text file")
    parser.add_argument("-o", "--output", help="Path to save the output file with duplicates removed")
    parser.add_argument("-r", "--remove", action="store_true", help="Remove duplicates (save only first occurrence)")
    parser.add_argument("-b", "--browse", action="store_true", help="Use file browser to select input and output files")
    
    args = parser.parse_args()
    
    input_path = args.input
    output_path = args.output
    remove_duplicates = args.remove
    
    # If browse flag is set or no input file is provided, open file browser
    if args.browse or not input_path:
        print("Opening file browser to select input file...")
        input_path = browse_file(title="Select Input File")
        
        if not input_path:
            print("No input file selected. Exiting.")
            return
    
    # If remove duplicates is set but no output path is provided, and browse flag is set
    if remove_duplicates and not output_path and args.browse:
        print("Opening file browser to select output file...")
        base, ext = os.path.splitext(input_path)
        default_name = f"{base}_no_duplicates{ext}"
        output_path = browse_save_file(title="Save Output File", default_ext=ext)
        
        if not output_path and args.browse:
            print("No output file selected. Using default name.")
            output_path = default_name
    
    process_file(input_path, output_path, remove_duplicates)

if __name__ == "__main__":
    main()