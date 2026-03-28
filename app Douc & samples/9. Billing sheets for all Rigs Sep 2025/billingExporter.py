"""
Billing Data Exporter
Exports parsed billing data to Excel and JSON formats.
"""

import json;
from datetime import datetime;
from pathlib import Path;
import pandas as pd;
from openpyxl import load_workbook;
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side;
from openpyxl.utils import get_column_letter;
import config;

class BillingExporter:
  """Exports billing data to Excel and JSON formats.""";

  def __init__(self, outputDir='billing_outputs'):
    """
    Initialize billing exporter.

    @param {string} outputDir - Directory for output files
    """
    self.outputDir = Path(outputDir);
    self.outputDir.mkdir(exist_ok=True);

  def exportToExcel(self, parsedDataList, qcResultsList, filename=None):
    """
    Export billing data to Excel with multiple sheets.

    @param {list} parsedDataList - List of parsed billing data
    @param {list} qcResultsList - List of QC results
    @param {string|null} filename - Output filename
    @returns {string} Path to exported file
    """
    if filename is None:
      timestamp = datetime.now().strftime('%Y%m%d_%H%M%S');
      filename = f'billing_analysis_{timestamp}.xlsx';

    outputPath = self.outputDir / filename;

    # Create Excel writer
    with pd.ExcelWriter(outputPath, engine='openpyxl') as writer:
      # Sheet 1: All Details
      self._createAllDetailsSheet(writer, parsedDataList);

      # Sheet 2: Per-Rate Summary
      self._createPerRateSummarySheet(writer, parsedDataList);

      # Sheet 3: NPT Analysis
      self._createNPTAnalysisSheet(writer, parsedDataList);

      # Sheet 4: QC Report
      self._createQCReportSheet(writer, parsedDataList, qcResultsList);

      # Sheet 5: Metadata
      self._createMetadataSheet(writer, parsedDataList);

    # Format the workbook
    self._formatWorkbook(outputPath);

    print(f'Excel export complete: {outputPath}');
    return str(outputPath);

  def _createAllDetailsSheet(self, writer, parsedDataList):
    """Create All Details sheet with every line item."""
    allDetails = [];

    for parsedData in parsedDataList:
      ticketInfo = parsedData['ticket_info'];
      for rateLine in parsedData['rates']:
        detail = {
          'Ticket #': ticketInfo.get('ticket_number', ''),
          'Customer': ticketInfo.get('customer', ''),
          'Rig': ticketInfo.get('rig', ''),
          'Well': ticketInfo.get('well', ''),
          'Month': ticketInfo.get('month', ''),
          'Date': rateLine.get('date', ''),
          'Rate Type': rateLine.get('rate_type', ''),
          'Hours': rateLine.get('hours', 0),
          'Amount': rateLine.get('amount', 0),
          'Currency': rateLine.get('currency', ticketInfo.get('currency', 'OMR'))
        };
        allDetails.append(detail);

    if allDetails:
      df = pd.DataFrame(allDetails);
      df.to_excel(writer, sheet_name='All Details', index=False);

  def _createPerRateSummarySheet(self, writer, parsedDataList):
    """Create Per-Rate Summary sheet with aggregated data."""
    summaryData = [];

    for parsedData in parsedDataList:
      ticketInfo = parsedData['ticket_info'];
      rateGroups = {};

      # Group by rate type
      for rateLine in parsedData['rates']:
        rateType = rateLine.get('rate_type', 'Unknown');
        if rateType not in rateGroups:
          rateGroups[rateType] = {'hours': 0, 'amount': 0};
        rateGroups[rateType]['hours'] += rateLine.get('hours', 0);
        rateGroups[rateType]['amount'] += rateLine.get('amount', 0);

      # Add to summary
      for rateType, data in rateGroups.items():
        summaryData.append({
          'Ticket #': ticketInfo.get('ticket_number', ''),
          'Rig': ticketInfo.get('rig', ''),
          'Well': ticketInfo.get('well', ''),
          'Rate Type': rateType,
          'Total Hours': round(data['hours'], 2),
          'Total Amount': round(data['amount'], 2),
          'Currency': ticketInfo.get('currency', 'OMR')
        });

    if summaryData:
      df = pd.DataFrame(summaryData);
      df.to_excel(writer, sheet_name='Per-Rate Summary', index=False);

  def _createNPTAnalysisSheet(self, writer, parsedDataList):
    """Create NPT Analysis sheet."""
    nptData = [];

    for parsedData in parsedDataList:
      ticketInfo = parsedData['ticket_info'];
      nptSummary = parsedData['npt_summary'];

      nptData.append({
        'Ticket #': ticketInfo.get('ticket_number', ''),
        'Rig': ticketInfo.get('rig', ''),
        'Well': ticketInfo.get('well', ''),
        'Month': ticketInfo.get('month', ''),
        'Abraj NPT Hours': nptSummary['abraj_npt_hours'],
        'Abraj NPT %': nptSummary['abraj_npt_percent'],
        'Contractual NPT Hours': nptSummary['contractual_npt_hours'],
        'Contractual NPT %': nptSummary['contractual_npt_percent'],
        'Operation Hours': nptSummary['operation_hours'],
        'Operation %': nptSummary['operation_percent'],
        'Total Hours': nptSummary['total_hours']
      });

    if nptData:
      df = pd.DataFrame(nptData);
      df.to_excel(writer, sheet_name='NPT Analysis', index=False);

  def _createQCReportSheet(self, writer, parsedDataList, qcResultsList):
    """Create QC Report sheet."""
    qcData = [];

    for parsedData, qcResults in zip(parsedDataList, qcResultsList):
      ticketInfo = parsedData['ticket_info'];

      # Add hard errors
      for error in qcResults.get('hard_errors', []):
        qcData.append({
          'Ticket #': ticketInfo.get('ticket_number', ''),
          'Rig': ticketInfo.get('rig', ''),
          'Severity': 'HARD ERROR',
          'Field': error['field'],
          'Message': error['message']
        });

      # Add warnings
      for warning in qcResults.get('warnings', []):
        qcData.append({
          'Ticket #': ticketInfo.get('ticket_number', ''),
          'Rig': ticketInfo.get('rig', ''),
          'Severity': 'WARNING',
          'Field': warning['field'],
          'Message': warning['message']
        });

      # Add success message if no issues
      if not qcResults.get('has_hard_errors') and not qcResults.get('has_warnings'):
        qcData.append({
          'Ticket #': ticketInfo.get('ticket_number', ''),
          'Rig': ticketInfo.get('rig', ''),
          'Severity': 'PASS',
          'Field': 'All Checks',
          'Message': 'All QC checks passed successfully'
        });

    if qcData:
      df = pd.DataFrame(qcData);
      df.to_excel(writer, sheet_name='QC Report', index=False);

  def _createMetadataSheet(self, writer, parsedDataList):
    """Create Metadata sheet."""
    metadataRows = [];

    metadataRows.append({'Field': 'Export Date', 'Value': datetime.now().strftime('%Y-%m-%d %H:%M:%S')});
    metadataRows.append({'Field': 'Total Files Processed', 'Value': len(parsedDataList)});
    
    if parsedDataList:
      metadataRows.append({'Field': 'FX Rate Used', 'Value': parsedDataList[0].get('fx_rate', config.DEFAULT_FX_RATE)});

    # Add file list
    metadataRows.append({'Field': '', 'Value': ''});
    metadataRows.append({'Field': 'Processed Files:', 'Value': ''});
    for idx, parsedData in enumerate(parsedDataList, 1):
      metadataRows.append({'Field': f'File {idx}', 'Value': parsedData['filename']});

    df = pd.DataFrame(metadataRows);
    df.to_excel(writer, sheet_name='Metadata', index=False);

  def _formatWorkbook(self, filePath):
    """Apply formatting to Excel workbook."""
    try:
      wb = load_workbook(filePath);

      # Define styles
      headerFill = PatternFill(start_color='366092', end_color='366092', fill_type='solid');
      headerFont = Font(bold=True, color='FFFFFF', size=11);
      errorFill = PatternFill(start_color='FFE6E6', end_color='FFE6E6', fill_type='solid');
      warningFill = PatternFill(start_color='FFF4E6', end_color='FFF4E6', fill_type='solid');
      passFill = PatternFill(start_color='E6F4EA', end_color='E6F4EA', fill_type='solid');
      thinBorder = Border(
        left=Side(style='thin'),
        right=Side(style='thin'),
        top=Side(style='thin'),
        bottom=Side(style='thin')
      );

      for sheetName in wb.sheetnames:
        ws = wb[sheetName];

        # Format header row
        if ws.max_row > 0:
          for cell in ws[1]:
            cell.fill = headerFill;
            cell.font = headerFont;
            cell.alignment = Alignment(horizontal='center', vertical='center');
            cell.border = thinBorder;

        # Auto-adjust column widths
        for column in ws.columns:
          maxLength = 0;
          columnLetter = get_column_letter(column[0].column);
          for cell in column:
            try:
              if cell.value and len(str(cell.value)) > maxLength:
                maxLength = len(str(cell.value));
            except:
              pass;
          adjustedWidth = min(maxLength + 3, 60);
          ws.column_dimensions[columnLetter].width = adjustedWidth;

        # Freeze header row
        ws.freeze_panes = 'A2';

        # Special formatting for QC Report sheet
        if sheetName == 'QC Report' and ws.max_row > 1:
          for row in ws.iter_rows(min_row=2, max_row=ws.max_row):
            severity = row[2].value if len(row) > 2 else None;
            if severity == 'HARD ERROR':
              for cell in row:
                cell.fill = errorFill;
            elif severity == 'WARNING':
              for cell in row:
                cell.fill = warningFill;
            elif severity == 'PASS':
              for cell in row:
                cell.fill = passFill;

      wb.save(filePath);
    except Exception as e:
      print(f'Error formatting workbook: {e}');

  def exportToJSON(self, parsedDataList, qcResultsList, filename=None):
    """
    Export billing data to JSON format.

    @param {list} parsedDataList - List of parsed billing data
    @param {list} qcResultsList - List of QC results
    @param {string|null} filename - Output filename
    @returns {string} Path to exported file
    """
    if filename is None:
      timestamp = datetime.now().strftime('%Y%m%d_%H%M%S');
      filename = f'billing_analysis_{timestamp}.json';

    outputPath = self.outputDir / filename;

    # Build JSON structure
    jsonData = {
      'metadata': {
        'export_date': datetime.now().isoformat(),
        'total_files': len(parsedDataList),
        'fx_rate': parsedDataList[0].get('fx_rate', config.DEFAULT_FX_RATE) if parsedDataList else config.DEFAULT_FX_RATE
      },
      'files': []
    };

    for parsedData, qcResults in zip(parsedDataList, qcResultsList):
      fileData = {
        'filename': parsedData['filename'],
        'ticket_info': parsedData['ticket_info'],
        'dates': parsedData['dates'],
        'rates': parsedData['rates'],
        'npt_summary': parsedData['npt_summary'],
        'qc_results': {
          'has_errors': qcResults.get('has_hard_errors', False),
          'has_warnings': qcResults.get('has_warnings', False),
          'hard_errors': qcResults.get('hard_errors', []),
          'warnings': qcResults.get('warnings', [])
        }
      };
      jsonData['files'].append(fileData);

    # Write JSON file
    with open(outputPath, 'w', encoding='utf-8') as f:
      json.dump(jsonData, f, ensure_ascii=False, indent=2);

    print(f'JSON export complete: {outputPath}');
    return str(outputPath);

