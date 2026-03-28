# PDF Billing Sheets Processing System

نظام معالجة ملفات PDF لفواتير Rigs - نظام شامل لاستخراج البيانات وتنظيمها وإنشاء التقارير.

A comprehensive system for processing PDF billing sheets, extracting data, organizing it in structured tables, and generating reports.

## Features / المميزات

- **PDF Data Extraction**: Extract text, tables, and metadata from PDF files
- **Data Organization**: Store extracted data in structured JSON format
- **Report Generation**: Generate Excel reports with formatted data
- **Batch Processing**: Process multiple PDF files at once
- **Rig-Specific Organization**: Organize files by rig number

## Installation / التثبيت

1. Install required packages:
```bash
pip install -r requirements.txt
```

## Usage / الاستخدام

### Web Interface / الواجهة الويب (Recommended / موصى به)

For an easy-to-use web interface, run:

```bash
python webApp.py
```

Then open your browser and navigate to: `http://localhost:5000`

Features:
- Upload PDF files through web browser
- View statistics dashboard
- Process all files with one click
- Generate and download reports
- Bilingual interface (Arabic/English)

### Command Line Interface / واجهة سطر الأوامر

### Process All Existing PDFs / معالجة جميع ملفات PDF الموجودة

```bash
python main.py process
```

This will:
- Scan all PDF files in the directory and subdirectories
- Extract data from each PDF
- Save extracted data to `extracted_data/extracted_data.json`
- Generate summary and detailed reports

### Upload and Process a Single PDF / رفع ومعالجة ملف PDF واحد

```bash
python main.py upload <pdf_path> [rig_number]
```

Example:
```bash
python main.py upload "Rig 103/invoice.pdf" 103
```

### Generate Reports / إنشاء التقارير

```bash
# Generate all reports
python main.py reports

# Generate report for specific rig
python main.py rig 103
```

## Project Structure / هيكل المشروع

```
.
├── main.py                 # Main application entry point (CLI)
├── webApp.py              # Web application interface
├── pdfExtractor.py        # PDF extraction module
├── fileUploader.py        # File upload handler
├── reportGenerator.py     # Report generation module
├── requirements.txt       # Python dependencies
├── README.md              # Project documentation
├── CHANGELOG.md           # Change log
├── uploads/               # Uploaded PDF files directory
├── extracted_data/        # Extracted data JSON files
└── reports/               # Generated Excel reports
```

## Modules / الوحدات

### PDFExtractor
- Extracts text, tables, and metadata from PDF files
- Parses billing data (amounts, dates, items)
- Stores data in JSON format
- Exports to Excel

### FileUploader
- Handles PDF file uploads
- Organizes files by rig number
- Manages file conflicts

### ReportGenerator
- Generates summary reports
- Creates rig-specific reports
- Formats Excel files with styling
- Generates comprehensive all-rigs reports

## Output Files / ملفات الإخراج

- `extracted_data/extracted_data.json`: All extracted data in JSON format
- `reports/summary_report_*.xlsx`: Summary of all processed files
- `reports/all_rigs_report_*.xlsx`: Comprehensive report for all rigs
- `reports/rig_*_report_*.xlsx`: Detailed reports for specific rigs

## Notes / ملاحظات

- The system automatically extracts rig numbers from filenames
- Files are organized by rig number in subdirectories
- All dates are stored in ISO format
- Reports are formatted with headers and auto-sized columns

