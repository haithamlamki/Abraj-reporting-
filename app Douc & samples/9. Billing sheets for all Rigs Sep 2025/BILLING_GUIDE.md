# Billing PDF Analysis System - User Guide

نظام تحليل فواتير PDF - دليل المستخدم

## Overview / نظرة عامة

The Billing PDF Analysis System is a comprehensive tool for extracting, validating, and analyzing billing data from PDF documents. It applies deterministic business rules to classify NPT (Non-Productive Time), infer dates, and generate analysis-ready reports.

نظام تحليل فواتير PDF هو أداة شاملة لاستخراج وتحقق وتحليل بيانات الفواتير من مستندات PDF. يطبق قواعد عمل محددة لتصنيف NPT وتحديد التواريخ وإنشاء تقارير جاهزة للتحليل.

## Getting Started / البدء

### Access the System / الوصول إلى النظام

1. Start the web server: `python webApp.py`
2. Open browser: `http://localhost:5000`
3. Click "📊 Billing Analysis System" button

## Features / المميزات

### 1. PDF Data Extraction / استخراج بيانات PDF

Automatically extracts:
- **Ticket Number** / رقم التذكرة
- **Customer** / العميل
- **Rig Number** / رقم الحفارة
- **Well Name** / اسم البئر
- **Month** / الشهر
- **Currency** / العملة
- **Rates and Hours** / الأسعار والساعات
- **Amounts** / المبالغ

### 2. NPT Classification / تصنيف NPT

The system classifies hours into three categories:

**Abraj NPT** (Non-Productive Time - Abraj Responsibility):
- Repair Rate
- Breakdown Rate
- Reduce Repair Rate
- Zero Rate

**Contractual NPT** (Non-Productive Time - Contractual):
- Rig Move
- Reduced Rate
- Force Majeure
- Special Rate
- Other

**Operation** (Productive Time):
- Operation
- Drilling
- Rotating
- Tripping

### 3. Date Inference / تحديد التواريخ

Automatically infers dates using business rules:

- **Start Date**: First Rig Move date, or first dated row
- **Spud Date**: Day after last Rig Move (if not explicit)
- **Release Date**: Last day in billing period
- **TD (Total Depth)**: Explicit "Well TD" or last drilling depth

All dates are formatted in ISO 8601 format (YYYY-MM-DD).

### 4. Quality Control / مراقبة الجودة

The system performs validation checks:

**Hard Errors** (Must Fix):
- Missing Ticket Number, Rig, or Well
- Hours sum mismatch
- Negative hours or amounts
- Invalid date sequences

**Warnings** (Review Recommended):
- Missing optional fields
- High NPT percentages (>50%)
- Unusual data patterns

### 5. Output Formats / صيغ المخرجات

**Excel Export** (Multi-Sheet Workbook):
- Sheet 1: All Details (every line item)
- Sheet 2: Per-Rate Summary (aggregated)
- Sheet 3: NPT Analysis (breakdown)
- Sheet 4: QC Report (validation results)
- Sheet 5: Metadata (processing info)

**JSON Export** (Structured Data):
- Machine-readable format
- Suitable for API integration
- Complete data with QC results

## How to Use / كيفية الاستخدام

### Step 1: Upload PDFs / الخطوة 1: رفع ملفات PDF

1. Navigate to Billing Analysis page
2. **Drag & drop** PDF files into the upload area, or click to select
3. You can upload **multiple files** at once
4. Set **FX Rate** (default: 2.6008 OMR to USD)
5. Click **"Process PDFs"**

### Step 2: Review Results / الخطوة 2: مراجعة النتائج

After processing, you'll see:

- **Processing Status**: Per-file success/error status
- **QC Summary**: Total errors and warnings
- **Data Tables**: Three interactive views

### Step 3: Explore Data Tables / الخطوة 3: استكشاف جداول البيانات

Switch between three views:

**All Details**:
- Every rate line from all files
- Complete transaction-level data
- Sortable and scrollable

**Per-Rate Summary**:
- Aggregated by rate type
- Total hours and amounts
- Occurrence counts

**NPT Matrix**:
- Category breakdown (Abraj NPT, Contractual NPT, Operation)
- Hours and percentages
- Total summary

### Step 4: Download Reports / الخطوة 4: تحميل التقارير

Click download buttons to export:

- **Download Excel**: Formatted workbook with all sheets
- **Download JSON**: Structured data for systems integration

## Business Rules / قواعد العمل

### NPT Classification Rules / قواعد تصنيف NPT

1. **Abraj NPT ONLY includes**:
   - Repair Rate
   - Breakdown Rate
   - Reduce Repair Rate
   - Zero Rate

2. **Contractual NPT includes**:
   - Rig Move (ALWAYS Contractual, NEVER Abraj)
   - All non-Operation rates

3. **Operation is NOT NPT**:
   - Any operation-related activity is productive time

### Date Inference Rules / قواعد تحديد التواريخ

- **Start**: First Rig Move day (or first dated row if no Rig Move)
- **Spud**: Explicit if found; otherwise day after last Rig Move
- **Release**: Explicit if found; otherwise last day of billing
- **TD**: Explicit "Well TD" or last drilling depth mentioned

### FX Conversion / تحويل العملات

- Default rate: 2.6008 OMR to USD
- User-configurable per upload
- Both currencies calculated in outputs

## Troubleshooting / حل المشاكل

### PDF Not Processing

**Issue**: PDF fails to process

**Solutions**:
- Check file is not corrupted
- Verify file is not password-protected
- Ensure file contains table data
- Check file format (must be .pdf)

### Missing Data

**Issue**: Some fields not extracted

**Possible Causes**:
- PDF format is non-standard
- Field labels are different
- Data is in images (not text)

**Solutions**:
- Check QC Report for warnings
- Manually verify extracted data
- Report unusual PDF formats

### High Error Count

**Issue**: Many QC errors

**Solutions**:
- Review QC Report sheet in Excel export
- Fix hard errors first (critical)
- Address warnings if necessary
- Check source PDF quality

## Best Practices / أفضل الممارسات

1. **Upload Multiple Files**: Process entire batches at once
2. **Review QC Flags**: Always check for errors and warnings
3. **Verify Critical Fields**: Ticket#, Rig, Well must be present
4. **Check NPT %**: High NPT percentages may indicate issues
5. **Use Consistent FX Rate**: Set once per batch for accuracy
6. **Download Both Formats**: Excel for analysis, JSON for systems

## File Organization / تنظيم الملفات

After processing:
- Uploaded PDFs: `uploads/billing_*.pdf`
- Exported Excel: `billing_outputs/billing_analysis_*.xlsx`
- Exported JSON: `billing_outputs/billing_analysis_*.json`

## Support / الدعم

For issues or questions:
1. Check this guide first
2. Review CHANGELOG.md for recent updates
3. Check QC Report for specific errors
4. Contact system administrator

## Version / الإصدار

Current Version: 1.0.0

Last Updated: 2025-11-02

