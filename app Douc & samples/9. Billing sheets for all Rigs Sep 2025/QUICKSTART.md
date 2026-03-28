# Quick Start Guide / دليل البدء السريع

## Step 1: Install Dependencies / الخطوة 1: تثبيت التبعيات

```bash
pip install -r requirements.txt
```

## Step 2: Choose Your Interface / الخطوة 2: اختر الواجهة

### Option A: Web Interface (Easy) / الواجهة الويب (سهلة)

```bash
python webApp.py
```

Open browser: `http://localhost:5000`

### Option B: Command Line / سطر الأوامر

```bash
# Process all existing PDFs
python main.py process

# Generate reports
python main.py reports
```

## Step 3: Access Your Results / الخطوة 3: الوصول إلى النتائج

- **Extracted Data**: `extracted_data/extracted_data.json`
- **Reports**: `reports/` directory
  - `summary_report_*.xlsx` - Summary of all files
  - `all_rigs_report_*.xlsx` - Comprehensive report
  - `rig_*_report_*.xlsx` - Individual rig reports

## Troubleshooting / حل المشاكل

If you encounter errors:
1. Make sure all dependencies are installed: `pip install -r requirements.txt`
2. Check that PDF files are not corrupted
3. Ensure you have write permissions in the directory

