import tkinter as tk
from tkinter import filedialog, ttk
import os
from threading import Thread
import logging
from datetime import datetime

# Configure logging
logging.basicConfig(
    filename=f'find_replace_{datetime.now().strftime("%Y%m%d_%H%M%S")}.log',
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

def find_and_replace_fast(input_file, output_file, search_text, replace_text, chunk_size=1048576, progress_callback=None):
    """Optimized find and replace for maximum speed."""
    try:
        total_size = os.path.getsize(input_file)
        processed_size = 0
        replacement_count = 0
        
        with open(input_file, 'rb') as infile, \
             open(output_file, 'wb') as outfile:
            
            logging.info(f"Starting processing: {input_file} -> {output_file}")
            logging.info(f"Search text: '{search_text}', Replace text: '{replace_text}'")
            
            # Convert strings to bytes for binary processing
            search_bytes = search_text.encode('utf-8')
            replace_bytes = replace_text.encode('utf-8')
            
            buffer = b""
            
            while True:
                chunk = infile.read(chunk_size)
                if not chunk:
                    # Process remaining buffer
                    if buffer:
                        replaced_data = buffer.replace(search_bytes, replace_bytes)
                        replacement_count += buffer.count(search_bytes)
                        outfile.write(replaced_data)
                    break
                
                buffer += chunk
                processed_size += len(chunk)
                
                # Process in large chunks
                if len(buffer) >= chunk_size * 2:  # Process when buffer is large enough
                    replaced_data = buffer.replace(search_bytes, replace_bytes)
                    replacement_count += buffer.count(search_bytes)
                    outfile.write(replaced_data)
                    buffer = b""
                
                # Update progress
                if progress_callback and total_size > 0:
                    progress = (processed_size / total_size) * 100
                    progress_callback(progress, replacement_count)
            
            logging.info(f"Completed: Made {replacement_count} replacements")
            return True, replacement_count
            
    except Exception as e:
        logging.error(f"Error occurred: {str(e)}")
        return False, str(e)

class FindReplaceApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Fast Find and Replace Tool")
        self.root.geometry("500x350")
        
        # Input file
        tk.Label(root, text="Input File:").grid(row=0, column=0, padx=5, pady=5, sticky="e")
        self.input_entry = tk.Entry(root, width=40)
        self.input_entry.grid(row=0, column=1, padx=5, pady=5)
        tk.Button(root, text="Browse", command=self.browse_input).grid(row=0, column=2, padx=5, pady=5)
        
        # Output file
        tk.Label(root, text="Output File:").grid(row=1, column=0, padx=5, pady=5, sticky="e")
        self.output_entry = tk.Entry(root, width=40)
        self.output_entry.grid(row=1, column=1, padx=5, pady=5)
        tk.Button(root, text="Browse", command=self.browse_output).grid(row=1, column=2, padx=5, pady=5)
        
        # Search text
        tk.Label(root, text="Find:").grid(row=2, column=0, padx=5, pady=5, sticky="e")
        self.search_entry = tk.Entry(root, width=40)
        self.search_entry.grid(row=2, column=1, padx=5, pady=5, columnspan=2)
        
        # Replace text
        tk.Label(root, text="Replace with:").grid(row=3, column=0, padx=5, pady=5, sticky="e")
        self.replace_entry = tk.Entry(root, width=40)
        self.replace_entry.grid(row=3, column=1, padx=5, pady=5, columnspan=2)
        
        # Progress bar
        self.progress = ttk.Progressbar(root, length=400, mode='determinate')
        self.progress.grid(row=4, column=0, columnspan=3, padx=5, pady=10)
        
        # Status label
        self.status_label = tk.Label(root, text="Ready", wraplength=480)
        self.status_label.grid(row=5, column=0, columnspan=3, padx=5, pady=5)
        
        # Start button
        tk.Button(root, text="Start", command=self.start_process).grid(row=6, column=1, pady=10)
        
    def browse_input(self):
        filename = filedialog.askopenfilename(filetypes=[("Text files", "*.txt"), ("All files", "*.*")])
        if filename:
            self.input_entry.delete(0, tk.END)
            self.input_entry.insert(0, filename)
            
    def browse_output(self):
        filename = filedialog.asksaveasfilename(defaultextension=".txt", 
                                              filetypes=[("Text files", "*.txt"), ("All files", "*.*")])
        if filename:
            self.output_entry.delete(0, tk.END)
            self.output_entry.insert(0, filename)
            
    def update_progress(self, value, replacements):
        self.progress['value'] = value
        self.status_label.config(text=f"Processing... {value:.1f}% complete ({replacements} replacements)")
        self.root.update_idletasks()
        
    def start_process(self):
        input_file = self.input_entry.get()
        output_file = self.output_entry.get()
        search_text = self.search_entry.get()
        replace_text = self.replace_entry.get()
        
        if not all([input_file, output_file, search_text]):
            self.status_label.config(text="Error: Please fill all required fields")
            return
            
        self.status_label.config(text="Starting process...")
        self.progress['value'] = 0
        
        def process_thread():
            success, result = find_and_replace_fast(
                input_file, 
                output_file, 
                search_text, 
                replace_text,
                progress_callback=self.update_progress
            )
            
            if success:
                self.status_label.config(text=f"Completed! Made {result} replacements")
            else:
                self.status_label.config(text=f"Error: {result}")
                
        Thread(target=process_thread).start()

def main():
    root = tk.Tk()
    app = FindReplaceApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()