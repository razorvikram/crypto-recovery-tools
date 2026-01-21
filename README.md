# Text Processing Toolkit (Large File Utilities)

A Python-based toolkit containing multiple utilities designed to process, clean, compare, and transform large-scale text files efficiently.  
This repository includes tools for filtering, deduplication, search & replace, merging/splitting workflows, and structured dataset preparation.

---

## Included Tools

- **Compare.py**  
  Compare two text files and extract unique lines.

- **Duplicate Line Analyzer.py**  
  Detect and analyze duplicate lines in large text files.

- **Filter tool.py**  
  Apply rule-based filtering to large datasets.

- **Find and Replace.py**  
  Perform fast find/replace operations across large files.

- **Fusion.py**  
  Merge multiple text sources into a single combined output.

- **Comma Remover.py**  
  Clean formatting issues by removing commas / separators.

- **Equate.exe / Generator.exe**  
  Pre-built executables for specific internal automation workflows.

---

## Tech Stack
- Python 3
- File Handling (stream processing)
- Regex / String Processing
- tqdm (progress visualization)
- Tkinter (file selection UI where applicable)

---

## Setup

### 1) Install dependencies
```bash
pip install -r requirements.txt
2) Run any tool
bash
Copy code
python Compare.py
Example:

bash
Copy code
python "Find and Replace.py"
Notes
Designed for handling large text datasets

Some tools may generate output files in the working directory

For best results, run using a virtual environment