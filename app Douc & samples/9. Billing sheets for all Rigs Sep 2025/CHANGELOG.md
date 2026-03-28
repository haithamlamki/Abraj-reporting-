# Changelog / سجل التغييرات

All notable changes to this project will be documented in this file.
جميع التغييرات المهمة في هذا المشروع سيتم توثيقها في هذا الملف.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.1.0] - 2025-11-02

### Added - Billing PDF Analysis System / تم إضافة - نظام تحليل فواتير PDF

**Core Components:**
- Created `config.py` with NPT keywords, FX rates, and QC thresholds
- Created `billingParser.py` with comprehensive PDF parsing and business rules implementation
- Created `qcValidator.py` for data quality validation (hard errors and warnings)
- Created `billingExporter.py` for Excel (5-sheet workbook) and JSON exports

**Business Rules Implementation:**
- Abraj NPT detection: Repair Rate, Breakdown Rate, Reduce Repair Rate, Zero Rate
- Contractual NPT: Rig Move + non-Operation rates
- Operation exclusion from NPT calculations
- Date inference: Start (first Rig Move), Spud (day after last Rig Move), Release (last day), TD (explicit or last depth)
- ISO 8601 date formatting for all dates
- FX conversion (OMR ↔ USD) with configurable rate (default 2.6008)

**Web Interface:**
- Added `/billing` route with comprehensive analysis interface
- Multi-file drag-and-drop PDF upload
- Configurable FX rate input
- Three interactive data tables: All Details, Per-Rate Summary, NPT Matrix
- Real-time QC status badges (errors/warnings/pass)
- Download buttons for Excel and JSON exports

**Data Extraction:**
- Ticket #, Customer, Rig, Well, Month, Currency extraction
- Hours and amounts per rate with detailed line items
- NPT classification and percentage calculations
- Comprehensive metadata capture

**Quality Control:**
- Hard errors: Missing critical fields, hours mismatch, negative values, invalid dates
- Warnings: Missing optional fields, high NPT %, unusual patterns
- Per-file QC reporting
- Color-coded status indicators

**Export Formats:**
- Excel: 5-sheet workbook (All Details, Per-Rate Summary, NPT Analysis, QC Report, Metadata)
- JSON: Structured data with full QC results
- Formatted headers, auto-sized columns, conditional formatting

**Batch Processing:**
- Multi-file processing with per-file error handling
- Continue processing on individual file errors
- Aggregate reporting across all files

**Documentation:**
- Created `BILLING_GUIDE.md` with comprehensive user instructions
- Updated `CHANGELOG.md` with billing system details
- Added navigation link from main dashboard to billing analysis

**Dependencies:**
- Added `xlsxwriter>=3.1.0` for advanced Excel formatting

### Enhanced / تم التحسين

- Extended `webApp.py` with billing analysis routes
- Added session management for billing data storage
- Improved error handling and user feedback
- Created `billing_outputs/` directory for exports

## [1.0.1] - 2025-10-25

### Fixed / تم الإصلاح

- Updated `requirements.txt` to use flexible version constraints compatible with Python 3.13
- Fixed pandas compatibility issue with Python 3.13 by updating to pandas>=2.2.0
- All dependencies now successfully install on Python 3.13.3

### Successfully Processed / تمت المعالجة بنجاح

- Successfully processed 168 PDF files from all Rigs directories
- Generated summary and comprehensive reports in Excel format
- Data extracted and saved to JSON format
- System confirmed working via command line interface

### Enhanced / تم التحسين

- **File Upload Handler**: Enhanced upload function with better error handling and user feedback
- Added detailed error messages for upload failures
- Created `test_upload.py` script for command-line file upload testing
- Created `UPLOAD_GUIDE.md` with instructions for fixing browser issues and uploading files
- Added `requests` library to requirements for upload testing

## [1.0.0] - 2025-10-25

### Added / تم الإضافة

- **Web Application Interface** / واجهة تطبيق الويب
  - Created `webApp.py` with Flask-based web interface
  - Added file upload functionality through web browser
  - Implemented statistics dashboard showing total files, rigs, and pages
  - Added action buttons for processing and report generation
  - Created bilingual interface (Arabic/English) with RTL support
  - Added responsive design with modern styling
  - Implemented flash messages for user feedback
  - Added download functionality for generated reports

- **PDF Extraction System** / نظام استخراج PDF
  - Created `pdfExtractor.py` module for extracting text, tables, and metadata from PDF files
  - Implemented dual extraction methods using `pdfplumber` and `PyPDF2` libraries
  - Added automatic rig number extraction from filenames
  - Created JSON-based data storage system for extracted data
  - Implemented data parsing for billing information (amounts, dates, items)
  - Added Excel export functionality for extracted data

- **File Upload System** / نظام رفع الملفات
  - Created `fileUploader.py` module for handling PDF file uploads
  - Implemented secure filename handling
  - Added rig-specific directory organization
  - Created file conflict resolution with timestamp suffixes
  - Added file listing functionality

- **Report Generation System** / نظام إنشاء التقارير
  - Created `reportGenerator.py` module for generating Excel reports
  - Implemented summary report generation for all processed PDFs
  - Added rig-specific detailed report generation
  - Created comprehensive all-rigs report functionality
  - Implemented Excel formatting with styled headers and auto-sized columns
  - Added data grouping and aggregation features

- **Main Application** / التطبيق الرئيسي
  - Created `main.py` as the main entry point
  - Implemented batch processing for existing PDFs
  - Added command-line interface with multiple commands:
    - `process`: Process all existing PDFs in directory
    - `upload`: Upload and process a single PDF file
    - `reports`: Generate all available reports
    - `rig`: Generate report for specific rig
  - Added error handling and logging

- **Project Documentation** / توثيق المشروع
  - Created `README.md` with comprehensive project documentation
  - Added usage instructions in both English and Arabic
  - Documented all modules and their functionality
  - Added installation and setup instructions
  - Created `QUICKSTART.md` with quick start guide

- **Dependencies** / التبعيات
  - Created `requirements.txt` with all required Python packages:
    - PyPDF2==3.0.1
    - pdfplumber==0.10.3
    - pandas==2.1.4
    - openpyxl==3.1.2
    - python-dateutil==2.8.2
    - flask==3.0.0
    - werkzeug==3.0.1

### Technical Details / التفاصيل التقنية

- **Code Style**: Following 2-space indent, semicolons, camelCase/PascalCase conventions
- **File Organization**: Modular structure with separate files for each major functionality
- **Data Storage**: JSON format for flexibility and human readability
- **Output Format**: Excel files (.xlsx) for reports
- **Error Handling**: Comprehensive try-catch blocks with error messages
- **Internationalization**: Bilingual support (English/Arabic) in documentation

### Directory Structure / هيكل المجلدات

Created automatic directory structure:
- `uploads/`: For uploaded PDF files (with rig subdirectories)
- `extracted_data/`: For JSON data files
- `reports/`: For generated Excel reports

### Features / المميزات

- Automatic rig number detection from filenames
- Batch processing of multiple PDF files
- Structured data extraction (text, tables, metadata)
- Excel report generation with formatting
- File organization by rig number
- Timestamp-based conflict resolution
- Comprehensive error handling

