# PDF Tools Automation

A simple terminal-based PDF utility built with Python.

## Features

- Merge all PDFs in the project folder
- Split one PDF or all PDFs into page-wise files
- Compress one PDF or all PDFs
- Extract text and images from a PDF
- Clean terminal UI with colored menus

## Requirements

- Python 3
- Packages from `requirements.txt`

## Installation

```bash
pip3 install -r requirements.txt
```

## Run

```bash
python3 script.py
```

## How It Works

Place your PDF files in the project root folder, then run the script and choose an option from the terminal menu.

Generated files are saved inside the `output/` folder:

- Merged PDFs: `output/merged_<timestamp>.pdf`
- Split PDFs: `output/split_<pdf_name>_<timestamp>/`
- Compressed PDFs: `output/compressed_<pdf_name>_<timestamp>.pdf`
- Extracted content: `output/extracted_<pdf_name>_<timestamp>/`

## Project Structure

```text
PDF-Tools-Automation/
├── script.py
├── requirements.txt
├── README.md
└── output/
```

## Dependencies

- `pypdf`
- `PyMuPDF`

## Notes

- Keep source PDF files in the root project directory.
- The script automatically creates the `output/` folder if it does not exist.
- Terminal colors depend on terminal support.

## License

MIT
