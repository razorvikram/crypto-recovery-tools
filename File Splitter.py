import os
import tkinter as tk
from tkinter import filedialog, messagebox, simpledialog

def split_file(input_filename, num_parts):
    """Split a file into specified number of equal parts"""
    if not input_filename:  # If no file selected
        return
        
    try:
        # Get the base filename and extension
        base_name, ext = os.path.splitext(input_filename)
        
        # Count total lines in the file
        total_lines = 0
        with open(input_filename, 'r', encoding='utf-8') as input_file:
            for _ in input_file:
                total_lines += 1
        
        # Calculate lines per file
        lines_per_file = total_lines // num_parts
        # Handle remainder
        remainder = total_lines % num_parts
        
        # Split the file
        with open(input_filename, 'r', encoding='utf-8') as input_file:
            for part in range(1, num_parts + 1):
                output_filename = f"{base_name}_part{part}{ext}"
                lines_for_this_file = lines_per_file + (1 if part <= remainder else 0)
                
                with open(output_filename, 'w', encoding='utf-8') as output_file:
                    for _ in range(lines_for_this_file):
                        line = input_file.readline()
                        if not line:  # End of file
                            break
                        output_file.write(line)
            
        messagebox.showinfo("Success", f"File split into {num_parts} equal parts")
        
    except Exception as e:
        messagebox.showerror("Error", str(e))

def browse_and_split():
    """Open file browser and split the selected file"""
    file_path = filedialog.askopenfilename(
        title="Select file to split",
        filetypes=[("Text files", "*.txt"), ("All files", "*.*")]
    )
    
    if file_path:
        # Ask for number of parts
        num_parts = simpledialog.askinteger("Input", "Enter number of parts to split file into:", 
                                            minvalue=2, maxvalue=100)
        if num_parts:
            split_file(file_path, num_parts)

# Create simple GUI window
root = tk.Tk()
root.title("File Splitter")
root.geometry("300x120")

# Add button
button = tk.Button(root, text="Select File to Split", command=browse_and_split)
button.pack(pady=20)

# Add label
label = tk.Label(root, text="Files will be split into equal parts")
label.pack(pady=10)

# Start the application
root.mainloop()