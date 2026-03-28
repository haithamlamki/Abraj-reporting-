"""
Report Generator Module
Generates reports from extracted PDF data.
"""

import os;
from datetime import datetime;
from pathlib import Path;
import pandas as pd;
from openpyxl import load_workbook;
from openpyxl.styles import Font, PatternFill, Alignment;
from openpyxl.utils import get_column_letter;

class ReportGenerator:
  """Generates reports from extracted billing data.""";

  def __init__(self, dataFile='extracted_data/extracted_data.json'):
    """
    Initialize report generator.

    @param {string} dataFile - Path to extracted data JSON file
    """
    self.dataFile = Path(dataFile);
    self.reportsDir = Path('reports');
    self.reportsDir.mkdir(exist_ok=True);

  def loadData(self):
    """
    Load extracted data from JSON file.

    @returns {Array} Extracted data array
    """
    import json;
    if not self.dataFile.exists():
      return [];

    try:
      with open(self.dataFile, 'r', encoding='utf-8') as f:
        return json.load(f);
    except Exception as e:
      print(f'Error loading data: {e}');
      return [];

  def generateSummaryReport(self, outputPath=None):
    """
    Generate summary report of all processed PDFs.

    @param {string|null} outputPath - Output file path
    @returns {string} Path to generated report
    """
    if outputPath is None:
      timestamp = datetime.now().strftime('%Y%m%d_%H%M%S');
      outputPath = self.reportsDir / f'summary_report_{timestamp}.xlsx';

    data = self.loadData();
    if not data:
      print('No data available for report generation');
      return None;

    records = [];
    for record in data:
      metadata = record['metadata'];
      billingData = record.get('billingData', {});
      records.append({
        'Rig Number': metadata.get('rigNumber', 'N/A'),
        'File Name': metadata.get('fileName', ''),
        'File Size (bytes)': metadata.get('fileSize', 0),
        'Page Count': metadata.get('pageCount', 0),
        'Upload Date': metadata.get('uploadDate', ''),
        'Extraction Date': record.get('extractionDate', ''),
        'Number of Amounts': len(billingData.get('amounts', [])),
        'Number of Dates': len(billingData.get('dates', [])),
        'Number of Tables': len(record.get('tables', []))
      });

    df = pd.DataFrame(records);
    df.to_excel(outputPath, index=False, engine='openpyxl');

    # Format Excel file
    self.formatExcelFile(outputPath);

    print(f'Summary report generated: {outputPath}');
    return str(outputPath);

  def generateRigReport(self, rigNumber, outputPath=None):
    """
    Generate detailed report for specific rig.

    @param {string} rigNumber - Rig number
    @param {string|null} outputPath - Output file path
    @returns {string} Path to generated report
    """
    if outputPath is None:
      timestamp = datetime.now().strftime('%Y%m%d_%H%M%S');
      outputPath = self.reportsDir / f'rig_{rigNumber}_report_{timestamp}.xlsx';

    data = self.loadData();
    rigData = [r for r in data if r['metadata'].get('rigNumber') == rigNumber];

    if not rigData:
      print(f'No data found for Rig {rigNumber}');
      return None;

    with pd.ExcelWriter(outputPath, engine='openpyxl') as writer:
      # Summary sheet
      summaryRecords = [];
      for record in rigData:
        metadata = record['metadata'];
        summaryRecords.append({
          'File Name': metadata.get('fileName', ''),
          'Upload Date': metadata.get('uploadDate', ''),
          'Page Count': metadata.get('pageCount', 0),
          'File Size': metadata.get('fileSize', 0)
        });
      summaryDf = pd.DataFrame(summaryRecords);
      summaryDf.to_excel(writer, sheet_name='Summary', index=False);

      # Detailed data sheets
      for idx, record in enumerate(rigData):
        sheetName = f'File_{idx + 1}'[:31];
        metadata = record['metadata'];
        billingData = record.get('billingData', {});

        detailData = {
          'Information': [
            'File Name', 'Rig Number', 'Upload Date',
            'Page Count', 'File Size', 'Extraction Date'
          ],
          'Value': [
            metadata.get('fileName', ''),
            metadata.get('rigNumber', ''),
            metadata.get('uploadDate', ''),
            metadata.get('pageCount', 0),
            metadata.get('fileSize', 0),
            record.get('extractionDate', '')
          ]
        };
        detailDf = pd.DataFrame(detailData);
        detailDf.to_excel(writer, sheet_name=sheetName, index=False);

    # Format Excel file
    self.formatExcelFile(outputPath);

    print(f'Rig {rigNumber} report generated: {outputPath}');
    return str(outputPath);

  def generateAllRigsReport(self, outputPath=None):
    """
    Generate comprehensive report for all rigs.

    @param {string|null} outputPath - Output file path
    @returns {string} Path to generated report
    """
    if outputPath is None:
      timestamp = datetime.now().strftime('%Y%m%d_%H%M%S');
      outputPath = self.reportsDir / f'all_rigs_report_{timestamp}.xlsx';

    data = self.loadData();
    if not data:
      print('No data available');
      return None;

    # Group by rig number
    rigsDict = {};
    for record in data:
      rigNum = record['metadata'].get('rigNumber', 'Unknown');
      if rigNum not in rigsDict:
        rigsDict[rigNum] = [];
      rigsDict[rigNum].append(record);

    with pd.ExcelWriter(outputPath, engine='openpyxl') as writer:
      # Overall summary
      summaryRecords = [];
      for rigNum, records in rigsDict.items():
        summaryRecords.append({
          'Rig Number': rigNum,
          'Number of Files': len(records),
          'Total Pages': sum(r['metadata'].get('pageCount', 0) for r in records),
          'Total Size (bytes)': sum(r['metadata'].get('fileSize', 0) for r in records)
        });
      summaryDf = pd.DataFrame(summaryRecords);
      summaryDf.to_excel(writer, sheet_name='Overall Summary', index=False);

      # Per-rig sheets
      for rigNum, records in rigsDict.items():
        sheetName = f'Rig_{rigNum}'[:31];
        rigRecords = [];
        for record in records:
          metadata = record['metadata'];
          rigRecords.append({
            'File Name': metadata.get('fileName', ''),
            'Upload Date': metadata.get('uploadDate', ''),
            'Page Count': metadata.get('pageCount', 0),
            'File Size': metadata.get('fileSize', 0)
          });
        rigDf = pd.DataFrame(rigRecords);
        rigDf.to_excel(writer, sheet_name=sheetName, index=False);

    # Format Excel file
    self.formatExcelFile(outputPath);

    print(f'All rigs report generated: {outputPath}');
    return str(outputPath);

  def formatExcelFile(self, filePath):
    """
    Format Excel file with styles.

    @param {string|Path} filePath - Excel file path
    """
    try:
      wb = load_workbook(filePath);
      headerFill = PatternFill(start_color='366092', end_color='366092', fill_type='solid');
      headerFont = Font(bold=True, color='FFFFFF');

      for sheetName in wb.sheetnames:
        ws = wb[sheetName];
        
        # Format header row
        if ws.max_row > 0:
          for cell in ws[1]:
            cell.fill = headerFill;
            cell.font = headerFont;
            cell.alignment = Alignment(horizontal='center', vertical='center');

        # Auto-adjust column widths
        for column in ws.columns:
          maxLength = 0;
          columnLetter = get_column_letter(column[0].column);
          for cell in column:
            try:
              if len(str(cell.value)) > maxLength:
                maxLength = len(str(cell.value));
            except:
              pass;
          adjustedWidth = min(maxLength + 2, 50);
          ws.column_dimensions[columnLetter].width = adjustedWidth;

      wb.save(filePath);
    except Exception as e:
      print(f'Error formatting Excel file: {e}');

