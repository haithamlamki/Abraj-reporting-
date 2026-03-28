"""
Billing PDF Parser with Business Rules
Extracts structured data from billing PDFs following deterministic rules.
"""

import os;
import re;
import json;
from datetime import datetime, timedelta;
from pathlib import Path;
import pdfplumber;
import pandas as pd;
from dateutil import parser as date_parser;
import config;

class BillingParser:
  """Main parser for billing PDFs with business logic.""";

  def __init__(self, fxRate=None):
    """
    Initialize billing parser.

    @param {float|null} fxRate - Foreign exchange rate (OMR to USD)
    """
    self.fxRate = fxRate or config.DEFAULT_FX_RATE;
    self.rawText = '';
    self.tables = [];
    self.ticketInfo = {};
    self.rateLines = [];
    self.dates = {};
    self.nptSummary = {};
    self.qcFlags = [];

  def parseBillingPDF(self, pdfPath):
    """
    Parse billing PDF and extract all data.

    @param {string|Path} pdfPath - Path to PDF file
    @returns {dict} Parsed billing data
    """
    pdfPath = Path(pdfPath);
    if not pdfPath.exists():
      raise FileNotFoundError(f'PDF not found: {pdfPath}');

    print(f'Parsing billing PDF: {pdfPath.name}');

    # Extract raw content
    self.rawText = self._extractText(pdfPath);
    self.tables = self._extractTables(pdfPath);

    # Extract structured data
    self.ticketInfo = self._extractTicketInfo();
    self.rateLines = self._extractRatesAndHours();
    self.dates = self._inferDates();
    self.nptSummary = self._classifyNPT();

    # Build final output
    result = {
      'filename': pdfPath.name,
      'ticket_info': self.ticketInfo,
      'dates': self.dates,
      'rates': self.rateLines,
      'npt_summary': self.nptSummary,
      'fx_rate': self.fxRate,
      'processing_timestamp': datetime.now().isoformat()
    };

    return result;

  def _extractText(self, pdfPath):
    """Extract all text from PDF."""
    text = '';
    try:
      with pdfplumber.open(pdfPath) as pdf:
        for page in pdf.pages:
          pageText = page.extract_text();
          if pageText:
            text += pageText + '\n';
    except Exception as e:
      print(f'Error extracting text: {e}');
    return text;

  def _extractTables(self, pdfPath):
    """Extract all tables from PDF."""
    tables = [];
    try:
      with pdfplumber.open(pdfPath) as pdf:
        for pageNum, page in enumerate(pdf.pages, 1):
          pageTables = page.extract_tables();
          if pageTables:
            for table in pageTables:
              if table and len(table) > 0:
                tables.append({
                  'page': pageNum,
                  'data': table
                });
    except Exception as e:
      print(f'Error extracting tables: {e}');
    return tables;

  def _extractTicketInfo(self):
    """
    Extract ticket metadata.

    @returns {dict} Ticket information
    """
    info = {
      'ticket_number': None,
      'customer': None,
      'rig': None,
      'well': None,
      'month': None,
      'currency': None
    };

    text = self.rawText.lower();

    # Extract Ticket Number
    ticketPatterns = [
      r'ticket\s*#?\s*[:\-]?\s*(\d+)',
      r'invoice\s*#?\s*[:\-]?\s*(\d+)',
      r'billing\s*#?\s*[:\-]?\s*(\d+)'
    ];
    for pattern in ticketPatterns:
      match = re.search(pattern, text, re.IGNORECASE);
      if match:
        info['ticket_number'] = match.group(1);
        break;

    # Extract Rig Number
    rigPatterns = [
      r'rig\s*#?\s*[:\-]?\s*(\d+)',
      r'rig\s+(\d{3})'
    ];
    for pattern in rigPatterns:
      match = re.search(pattern, text, re.IGNORECASE);
      if match:
        info['rig'] = match.group(1);
        break;

    # Extract Well Name
    wellPatterns = [
      r'well\s*[:\-]?\s*([A-Z0-9\-\s]+?)(?:\n|date|rig)',
      r'location\s*[:\-]?\s*([A-Z0-9\-\s]+?)(?:\n|date|rig)'
    ];
    for pattern in wellPatterns:
      match = re.search(pattern, self.rawText, re.IGNORECASE);
      if match:
        wellName = match.group(1).strip();
        if len(wellName) > 2 and len(wellName) < 50:
          info['well'] = wellName;
          break;

    # Extract Month
    for month in config.MONTH_NAMES + config.MONTH_ABBREV:
      if month in text:
        monthIndex = config.MONTH_NAMES.index(month) if month in config.MONTH_NAMES else config.MONTH_ABBREV.index(month);
        info['month'] = config.MONTH_NAMES[monthIndex].capitalize();
        break;

    # Extract Currency
    for symbol, currency in config.CURRENCIES.items():
      if symbol.lower() in text or currency.lower() in text:
        info['currency'] = currency;
        break;

    # Extract Customer (from first table or text)
    customerPatterns = [
      r'customer\s*[:\-]?\s*([A-Z][A-Za-z\s&]+?)(?:\n|date|rig)',
      r'client\s*[:\-]?\s*([A-Z][A-Za-z\s&]+?)(?:\n|date|rig)'
    ];
    for pattern in customerPatterns:
      match = re.search(pattern, self.rawText, re.IGNORECASE);
      if match:
        customer = match.group(1).strip();
        if len(customer) > 2 and len(customer) < 50:
          info['customer'] = customer;
          break;

    return info;

  def _extractRatesAndHours(self):
    """
    Extract rate lines with hours and amounts.

    @returns {list} List of rate line dictionaries
    """
    rateLines = [];

    if not self.tables:
      return rateLines;

    # Find the main billing table (largest table with rate data)
    mainTable = None;
    maxRows = 0;
    for table in self.tables:
      data = table['data'];
      if len(data) > maxRows:
        # Check if table contains rate-related columns
        headerRow = data[0] if data else [];
        headerText = ' '.join([str(cell or '').lower() for cell in headerRow]);
        if any(keyword in headerText for keyword in ['rate', 'hours', 'amount', 'total']):
          maxRows = len(data);
          mainTable = data;

    if not mainTable:
      return rateLines;

    # Process table rows
    for rowIdx, row in enumerate(mainTable):
      if rowIdx == 0:  # Skip header
        continue;

      rowText = ' '.join([str(cell or '') for cell in row]).strip();
      if not rowText:
        continue;

      # Extract date from row
      dateMatch = re.search(r'(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})', rowText);
      rowDate = None;
      if dateMatch:
        try:
          rowDate = date_parser.parse(dateMatch.group(1), dayfirst=True).strftime(config.DATE_FORMAT_ISO);
        except:
          pass;

      # Extract rate type
      rateType = None;
      for cell in row:
        cellStr = str(cell or '').strip();
        if cellStr and len(cellStr) > 3:
          # Check if it matches a known rate type
          for rateCategory, rateNames in config.RATE_TYPES.items():
            for rateName in rateNames:
              if rateName.lower() in cellStr.lower():
                rateType = cellStr;
                break;
            if rateType:
              break;
          if rateType:
            break;

      # Extract hours
      hoursMatch = re.findall(r'(\d+(?:\.\d+)?)', rowText);
      hours = None;
      if hoursMatch:
        for h in hoursMatch:
          hFloat = float(h);
          if 0 < hFloat <= 24:  # Valid hours per day
            hours = hFloat;
            break;

      # Extract amounts
      amountPattern = r'(\d{1,3}(?:,\d{3})*(?:\.\d{2})?)';
      amounts = re.findall(amountPattern, rowText);
      amount = None;
      if amounts:
        # Take the largest number as the amount
        amount = max([float(a.replace(',', '')) for a in amounts]);

      # Add rate line if we have meaningful data
      if rateType or hours or amount:
        rateLine = {
          'date': rowDate,
          'rate_type': rateType,
          'hours': hours,
          'amount': amount,
          'currency': self.ticketInfo.get('currency'),
          'row_text': rowText
        };
        rateLines.append(rateLine);

    return rateLines;

  def _classifyNPT(self):
    """
    Classify NPT according to business rules.

    @returns {dict} NPT summary with breakdown
    """
    abrajNPTHours = 0.0;
    contractualNPTHours = 0.0;
    operationHours = 0.0;
    totalHours = 0.0;
    nptDescriptions = [];

    for rateLine in self.rateLines:
      rateType = (rateLine.get('rate_type') or '').lower();
      hours = rateLine.get('hours') or 0.0;
      totalHours += hours;

      # Check Abraj NPT
      isAbrajNPT = any(keyword in rateType for keyword in config.NPT_KEYWORDS['abraj_npt']);
      
      # Check Contractual NPT
      isContractualNPT = any(keyword in rateType for keyword in config.NPT_KEYWORDS['contractual_npt']);
      
      # Check Operation
      isOperation = any(keyword in rateType for keyword in config.NPT_KEYWORDS['operation']);

      if isAbrajNPT:
        abrajNPTHours += hours;
        # Collect NPT description from same day
        if rateLine.get('date') and rateType not in ['rig move']:
          nptDescriptions.append({
            'date': rateLine['date'],
            'description': rateType,
            'hours': hours
          });
      elif isContractualNPT:
        contractualNPTHours += hours;
      elif isOperation:
        operationHours += hours;

    # Calculate percentages
    abrajNPTPercent = (abrajNPTHours / totalHours * 100) if totalHours > 0 else 0.0;
    contractualNPTPercent = (contractualNPTHours / totalHours * 100) if totalHours > 0 else 0.0;
    operationPercent = (operationHours / totalHours * 100) if totalHours > 0 else 0.0;

    return {
      'abraj_npt_hours': round(abrajNPTHours, 2),
      'contractual_npt_hours': round(contractualNPTHours, 2),
      'operation_hours': round(operationHours, 2),
      'total_hours': round(totalHours, 2),
      'abraj_npt_percent': round(abrajNPTPercent, 2),
      'contractual_npt_percent': round(contractualNPTPercent, 2),
      'operation_percent': round(operationPercent, 2),
      'npt_descriptions': nptDescriptions
    };

  def _inferDates(self):
    """
    Infer dates using business rules.

    @returns {dict} Inferred dates
    """
    dates = {
      'start_date': None,
      'spud_date': None,
      'release_date': None,
      'td': None
    };

    # Extract explicit dates from text
    text = self.rawText;

    # Look for explicit dates in text
    for dateField, keywords in config.DATE_FIELDS.items():
      for keyword in keywords:
        pattern = rf'{keyword}\s*[:\-]?\s*(\d{{1,2}}[/-]\d{{1,2}}[/-]\d{{2,4}})';
        match = re.search(pattern, text, re.IGNORECASE);
        if match:
          try:
            parsedDate = date_parser.parse(match.group(1), dayfirst=True);
            dates[f'{dateField}_date'] = parsedDate.strftime(config.DATE_FORMAT_ISO);
            break;
          except:
            pass;

    # Get all dates from rate lines
    rateDates = [r['date'] for r in self.rateLines if r.get('date')];
    rigMoveDates = [
      r['date'] for r in self.rateLines 
      if r.get('date') and 'rig move' in (r.get('rate_type') or '').lower()
    ];

    if rateDates:
      rateDates.sort();

      # Infer Start Date: first Rig Move date or first date
      if not dates['start_date']:
        if rigMoveDates:
          dates['start_date'] = min(rigMoveDates);
        else:
          dates['start_date'] = rateDates[0];

      # Infer Spud Date: day after last Rig Move
      if not dates['spud_date'] and rigMoveDates:
        lastRigMove = max(rigMoveDates);
        lastRigMoveDate = datetime.strptime(lastRigMove, config.DATE_FORMAT_ISO);
        spudDate = lastRigMoveDate + timedelta(days=1);
        dates['spud_date'] = spudDate.strftime(config.DATE_FORMAT_ISO);

      # Infer Release Date: last date
      if not dates['release_date']:
        dates['release_date'] = rateDates[-1];

    # Extract TD (Total Depth)
    tdPattern = r'(?:well\s+)?td\s*[:\-]?\s*(\d{1,5})\s*(?:m|ft|meters|feet)?';
    tdMatch = re.search(tdPattern, text, re.IGNORECASE);
    if tdMatch:
      dates['td'] = tdMatch.group(1);
    else:
      # Look for depth in rate descriptions
      depthPattern = r'(\d{4,5})\s*(?:m|ft|meters|feet)';
      depthMatches = re.findall(depthPattern, text, re.IGNORECASE);
      if depthMatches:
        dates['td'] = max(depthMatches);  # Take maximum depth

    return dates;

  def generateOutputTables(self, parsedData):
    """
    Generate three output tables from parsed data.

    @param {dict} parsedData - Parsed billing data
    @returns {dict} Three tables (all_details, per_rate, matrix)
    """
    # Table 1: All Details
    allDetails = [];
    for rateLine in parsedData['rates']:
      detail = {
        'Date': rateLine.get('date', ''),
        'Rate Type': rateLine.get('rate_type', ''),
        'Hours': rateLine.get('hours', 0),
        'Amount': rateLine.get('amount', 0),
        'Currency': rateLine.get('currency', ''),
        'Ticket #': parsedData['ticket_info'].get('ticket_number', ''),
        'Rig': parsedData['ticket_info'].get('rig', ''),
        'Well': parsedData['ticket_info'].get('well', ''),
        'Month': parsedData['ticket_info'].get('month', '')
      };
      allDetails.append(detail);

    # Table 2: Per-Rate Normalized (aggregated by rate type)
    rateGroups = {};
    for rateLine in parsedData['rates']:
      rateType = rateLine.get('rate_type', 'Unknown');
      if rateType not in rateGroups:
        rateGroups[rateType] = {'hours': 0, 'amount': 0, 'count': 0};
      rateGroups[rateType]['hours'] += rateLine.get('hours', 0);
      rateGroups[rateType]['amount'] += rateLine.get('amount', 0);
      rateGroups[rateType]['count'] += 1;

    perRate = [];
    for rateType, data in rateGroups.items():
      perRate.append({
        'Rate Type': rateType,
        'Total Hours': round(data['hours'], 2),
        'Total Amount': round(data['amount'], 2),
        'Occurrences': data['count']
      });

    # Table 3: Per-Rate Matrix (pivot with totals)
    nptSummary = parsedData['npt_summary'];
    matrix = [
      {'Category': 'Abraj NPT', 'Hours': nptSummary['abraj_npt_hours'], 'Percentage': nptSummary['abraj_npt_percent']},
      {'Category': 'Contractual NPT', 'Hours': nptSummary['contractual_npt_hours'], 'Percentage': nptSummary['contractual_npt_percent']},
      {'Category': 'Operation', 'Hours': nptSummary['operation_hours'], 'Percentage': nptSummary['operation_percent']},
      {'Category': 'Total', 'Hours': nptSummary['total_hours'], 'Percentage': 100.0}
    ];

    return {
      'all_details': allDetails,
      'per_rate': perRate,
      'matrix': matrix
    };

