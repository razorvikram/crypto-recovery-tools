import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext, ttk
import os
import threading
from collections import OrderedDict

class PhraseFilterApp:
    def __init__(self, master):
        self.master = master
        master.title("Phrase Filter Application")
        master.geometry("600x550")  # Increased height to accommodate two progress bars

        # Input File Selection
        self.input_label = tk.Label(master, text="Select Input File:")
        self.input_label.pack(pady=(10,0))

        self.input_path = tk.StringVar()
        self.input_entry = tk.Entry(master, textvariable=self.input_path, width=50)
        self.input_entry.pack(pady=(5,0))

        self.browse_button = tk.Button(master, text="Browse", command=self.browse_input_file)
        self.browse_button.pack(pady=(5,10))

        # Filter Options Frame
        self.options_frame = tk.Frame(master)
        self.options_frame.pack(pady=(10,10))

        # Remove Blank Lines Checkbox
        self.remove_blanks_var = tk.BooleanVar(value=True)
        self.remove_blanks_check = tk.Checkbutton(
            self.options_frame, 
            text="Remove Blank Lines", 
            variable=self.remove_blanks_var
        )
        self.remove_blanks_check.pack(side=tk.LEFT, padx=(0,10))

        # Remove Commas Checkbox
        self.remove_commas_var = tk.BooleanVar(value=False)
        self.remove_commas_check = tk.Checkbutton(
            self.options_frame,
            text="Remove Commas",
            variable=self.remove_commas_var
        )
        self.remove_commas_check.pack(side=tk.LEFT, padx=(0,10))

        # Filter Button
        self.filter_button = tk.Button(master, text="Filter Phrases", command=self.start_filtering)
        self.filter_button.pack(pady=(10,10))

        # Reading Progress Bar
        self.read_progress_label = tk.Label(master, text="Reading Progress:")
        self.read_progress_label.pack()
        self.read_progress = ttk.Progressbar(master, length=400, mode='determinate')
        self.read_progress.pack(pady=(0,5))
        self.read_status = tk.Label(master, text="")
        self.read_status.pack(pady=(0,10))

        # Writing Progress Bar
        self.write_progress_label = tk.Label(master, text="Writing Progress:")
        self.write_progress_label.pack()
        self.write_progress = ttk.Progressbar(master, length=400, mode='determinate')
        self.write_progress.pack(pady=(0,5))
        self.write_status = tk.Label(master, text="")
        self.write_status.pack(pady=(0,10))

        # Log Window
        self.log_label = tk.Label(master, text="Log Output:")
        self.log_label.pack(pady=(10,0))

        self.log_window = scrolledtext.ScrolledText(master, wrap=tk.WORD, width=70, height=15)
        self.log_window.pack(pady=(5,10))

        self.is_processing = False

    def browse_input_file(self):
        """Open file dialog to select input file"""
        filename = filedialog.askopenfilename(
            title="Select Input File",
            filetypes=[("Text Files", "*.txt"), ("All Files", "*.*")]
        )
        if filename:
            self.input_path.set(filename)

    def update_read_progress(self, value, message):
        """Update reading progress bar and label"""
        self.read_progress['value'] = value
        self.read_status.config(text=message)
        self.master.update_idletasks()

    def update_write_progress(self, value, message):
        """Update writing progress bar and label"""
        self.write_progress['value'] = value
        self.write_status.config(text=message)
        self.master.update_idletasks()

    def reset_progress(self):
        """Reset both progress bars"""
        self.update_read_progress(0, "")
        self.update_write_progress(0, "")

    def start_filtering(self):
        """Start filtering process in a separate thread"""
        if self.is_processing:
            messagebox.showwarning("Warning", "Processing already in progress")
            return

        input_file = self.input_path.get()
        if not input_file:
            messagebox.showerror("Error", "Please select an input file")
            return

        self.is_processing = True
        self.filter_button.config(state='disabled')
        self.log_window.delete(1.0, tk.END)
        self.reset_progress()
        
        thread = threading.Thread(target=self.filter_phrases, args=(input_file,))
        thread.daemon = True
        thread.start()

    def filter_phrases(self, input_file):
        """Filter duplicate phrases and track empty lines"""
        try:
            file_size = os.path.getsize(input_file)
            self.update_read_progress(0, f"Starting to process file ({file_size:,} bytes)")

            # Create output file path
            base_path = os.path.dirname(input_file)
            base_filename = os.path.splitext(os.path.basename(input_file))[0]
            output_file = os.path.join(base_path, f"{base_filename}_filtered.txt")

            unique_phrases = OrderedDict()
            total_lines = 0
            empty_lines = 0
            remove_blanks = self.remove_blanks_var.get()
            remove_commas = self.remove_commas_var.get()
            bytes_processed = 0
            commas_removed = 0

            # Process input file
            with open(input_file, 'r', encoding='utf-8', errors='ignore') as infile:
                for line in infile:
                    total_lines += 1
                    bytes_processed += len(line.encode('utf-8'))
                    
                    # Update reading progress every ~1MB
                    if bytes_processed % (1024 * 1024) < len(line.encode('utf-8')):
                        progress = min(100, (bytes_processed / file_size) * 100)
                        self.update_read_progress(
                            progress, 
                            f"Reading: {progress:.1f}% ({bytes_processed:,} bytes)"
                        )

                    stripped_line = line.strip()
                    if not stripped_line:
                        if remove_blanks:
                            empty_lines += 1
                        continue

                    processed_line = stripped_line
                    if remove_commas:
                        comma_count = processed_line.count(',')
                        if comma_count > 0:
                            commas_removed += comma_count
                            processed_line = processed_line.replace(',', '')

                    normalized_line = processed_line.lower()
                    if normalized_line not in unique_phrases:
                        unique_phrases[normalized_line] = processed_line

            # Write results
            unique_count = len(unique_phrases)
            lines_written = 0
            
            with open(output_file, 'w', encoding='utf-8') as outfile:
                for i, phrase in enumerate(unique_phrases.values()):
                    outfile.write(phrase + '\n')
                    lines_written += 1
                    
                    # Update writing progress
                    if lines_written % 1000 == 0 or lines_written == unique_count:
                        write_progress = (lines_written / unique_count) * 100
                        self.update_write_progress(
                            write_progress,
                            f"Writing: {write_progress:.1f}% ({lines_written:,} / {unique_count:,} lines)"
                        )

            # Log results
            self.log_window.insert(tk.END, f"Input File: {input_file}\n")
            self.log_window.insert(tk.END, f"Output File: {output_file}\n")
            self.log_window.insert(tk.END, f"Total Lines Processed: {total_lines:,}\n")
            self.log_window.insert(tk.END, f"Unique Phrases: {unique_count:,}\n")
            self.log_window.insert(tk.END, f"Duplicates Removed: {total_lines - empty_lines - unique_count:,}\n")
            if remove_blanks:
                self.log_window.insert(tk.END, f"Empty Lines Removed: {empty_lines:,}\n")
            if remove_commas:
                self.log_window.insert(tk.END, f"Commas Removed: {commas_removed:,}\n")
            self.log_window.insert(tk.END, f"File Size: {file_size:,} bytes\n")

            self.update_read_progress(100, "Reading complete!")
            self.update_write_progress(100, "Writing complete!")
            messagebox.showinfo("Success", "Phrases filtered successfully!")

        except MemoryError:
            messagebox.showerror("Error", "File too large to process - insufficient memory")
            self.reset_progress()
        except Exception as e:
            messagebox.showerror("Error", f"An error occurred: {str(e)}")
            self.reset_progress()
        finally:
            self.is_processing = False
            self.filter_button.config(state='normal')

def main():
    root = tk.Tk()
    app = PhraseFilterApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()