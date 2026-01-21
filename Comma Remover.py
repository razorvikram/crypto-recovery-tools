import os
import tkinter as tk
from tkinter import filedialog, Label, Button, Frame
from tqdm import tqdm
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("comma_remover.log"),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger("CommaRemover")

class CommaRemoverApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Comma Remover")
        self.root.geometry("500x220")
        
        self.input_file = ""
        self.output_file = ""
        
        # Create UI elements
        frame = Frame(root, padx=20, pady=20)
        frame.pack(fill=tk.BOTH, expand=True)
        
        # Input file section
        Label(frame, text="Input File:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.input_label = Label(frame, text="No file selected", width=40, anchor="w", bg="#f0f0f0")
        self.input_label.grid(row=0, column=1, sticky=tk.W, pady=5)
        Button(frame, text="Browse", command=self.browse_input).grid(row=0, column=2, padx=5, pady=5)
        
        # Output file section
        Label(frame, text="Output File:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.output_label = Label(frame, text="No file selected", width=40, anchor="w", bg="#f0f0f0")
        self.output_label.grid(row=1, column=1, sticky=tk.W, pady=5)
        Button(frame, text="Browse", command=self.browse_output).grid(row=1, column=2, padx=5, pady=5)
        
        # Process button
        self.process_button = Button(frame, text="Process File", command=self.process_file, state=tk.DISABLED)
        self.process_button.grid(row=2, column=0, columnspan=3, pady=20)
        
        # Status label
        self.status_label = Label(frame, text="Ready to start", bg="#f0f0f0", width=50)
        self.status_label.grid(row=3, column=0, columnspan=3, pady=5)
    
    def browse_input(self):
        self.input_file = filedialog.askopenfilename(
            title="Select Input File",
            filetypes=(("Text files", "*.txt"), ("All files", "*.*"))
        )
        if self.input_file:
            self.input_label.config(text=os.path.basename(self.input_file))
            logger.info(f"Input file selected: {self.input_file}")
            self.check_process_button()
    
    def browse_output(self):
        self.output_file = filedialog.asksaveasfilename(
            title="Select Output File",
            defaultextension=".txt",
            filetypes=(("Text files", "*.txt"), ("All files", "*.*"))
        )
        if self.output_file:
            self.output_label.config(text=os.path.basename(self.output_file))
            logger.info(f"Output file selected: {self.output_file}")
            self.check_process_button()
    
    def check_process_button(self):
        if self.input_file and self.output_file:
            self.process_button.config(state=tk.NORMAL)
        else:
            self.process_button.config(state=tk.DISABLED)
    
    def process_file(self):
        if not self.input_file or not self.output_file:
            logger.error("Input or output file not selected")
            self.status_label.config(text="Error: Please select both input and output files")
            return
        
        self.process_button.config(state=tk.DISABLED)
        self.status_label.config(text="Processing file...")
        self.root.update()
        
        try:
            # Get file size for tqdm
            file_size = os.path.getsize(self.input_file)
            processed_size = 0
            logger.info(f"Starting to process file of size {file_size} bytes")
            
            chunk_size = 1024 * 1024  # 1MB chunks
            
            with open(self.input_file, 'r', encoding='utf-8') as infile, \
                 open(self.output_file, 'w', encoding='utf-8') as outfile, \
                 tqdm(total=file_size, unit='B', unit_scale=True, desc="Processing") as pbar:
                
                while True:
                    chunk = infile.read(chunk_size)
                    if not chunk:
                        break
                    
                    # Remove commas from the chunk
                    processed_chunk = chunk.replace(',', '')
                    outfile.write(processed_chunk)
                    
                    # Update progress bar
                    chunk_size_bytes = len(chunk.encode('utf-8'))
                    processed_size += chunk_size_bytes
                    pbar.update(chunk_size_bytes)
                    
                    # Log progress periodically
                    if processed_size % (10 * chunk_size) < chunk_size:
                        percent = (processed_size / file_size) * 100
                        logger.info(f"Processed {processed_size}/{file_size} bytes ({percent:.2f}%)")
            
            logger.info(f"Processing complete. Output saved to {self.output_file}")
            self.status_label.config(text="Processing complete!")
            
        except Exception as e:
            error_msg = f"Error during processing: {str(e)}"
            logger.error(error_msg)
            self.status_label.config(text=error_msg)
        
        finally:
            self.process_button.config(state=tk.NORMAL)

if __name__ == "__main__":
    root = tk.Tk()
    app = CommaRemoverApp(root)
    root.mainloop()