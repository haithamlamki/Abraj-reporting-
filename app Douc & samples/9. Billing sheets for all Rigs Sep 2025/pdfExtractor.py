"""
PDF Data Extraction Module
Extracts data from PDF files and organizes them in structured format.
"""

import os;
import re;
import json;
from datetime import datetime;
from pathlib import Path;
import pdfplumber;
import PyPDF2;
import pandas as pd;

class PDFExtractor:
  """Extracts and processes data from PDF billing sheets.""";

  def __init__(self, uploadDir='uploads', outputDir='extracted_data'):
    """
    Initialize PDF extractor.

    @param {string} uploadDir - Directory for uploaded PDFs
    @param {string} outputDir - Directory for extracted data
    """
    self.uploadDir = Path(uploadDir);
    self.outputDir = Path(outputDir);
    self.uploadDir.mkdir(exist_ok=True);
    self.outputDir.mkdir(exist_ok=True);
    self.dataFile = self.outputDir / 'extracted_data.json';
    self.extractedData = self.loadData();

  def loadData(self):
    """Load existing extracted data from JSON file."""
    if self.dataFile.exists():
      try:
        with open(self.dataFile, 'r', encoding='utf-8') as f:
          return json.load(f);
      except Exception as e:
        print(f'Error loading data: {e}');
        return [];
    return [];

  def saveData(self):
    """Save extracted data to JSON file."""
    try:
      with open(self.dataFile, 'w', encoding='utf-8') as f:
        json.dump(self.extractedData, f, ensure_ascii=False, indent=2);
      return True;
    except Exception as e:
      print(f'Error saving data: {e}');
      return False;

  def extractTextFromPDF(self, pdfPath):
    """
    Extract all text from PDF file.

    @param {string|Path} pdfPath - Path to PDF file
    @returns {string} Extracted text
    """
    text = '';
    try:
      with pdfplumber.open(pdfPath) as pdf:
        for page in pdf.pages:
          pageText = page.extract_text();
          if pageText:
            text += pageText + '\n';
    except Exception as e:
      print(f'Error extracting text with pdfplumber: {e}');
      try:
        with open(pdfPath, 'rb') as file:
          pdfReader = PyPDF2.PdfReader(file);
          for page in pdfReader.pages:
            text += page.extract_text() + '\n';
      except Exception as e2:
        print(f'Error extracting text with PyPDF2: {e2}');
        return None;
    return text;

  def extractTablesFromPDF(self, pdfPath):
    """
    Extract tables from PDF file.

    @param {string|Path} pdfPath - Path to PDF file
    @returns {Array} List of extracted tables
    """
    tables = [];
    try:
      with pdfplumber.open(pdfPath) as pdf:
        for pageNum, page in enumerate(pdf.pages, 1):
          pageTables = page.extract_tables();
          if pageTables:
            for table in pageTables:
              if table:
                tables.append({
                  'page': pageNum,
                  'data': table
                });
    except Exception as e:
      print(f'Error extracting tables: {e}');
    return tables;

  def extractMetadata(self, pdfPath):
    """
    Extract metadata from PDF file.

    @param {string|Path} pdfPath - Path to PDF file
    @returns {Object} PDF metadata
    """
    metadata = {
      'fileName': Path(pdfPath).name,
      'filePath': str(pdfPath),
      'fileSize': os.path.getsize(pdfPath),
      'uploadDate': datetime.now().isoformat(),
      'pageCount': 0,
      'rigNumber': None,
      'billingDate': None
    };

    try:
      with open(pdfPath, 'rb') as file:
        pdfReader = PyPDF2.PdfReader(file);
        metadata['pageCount'] = len(pdfReader.pages);
        if pdfReader.metadata:
          if pdfReader.metadata.title:
            metadata['title'] = pdfReader.metadata.title;
          if pdfReader.metadata.author:
            metadata['author'] = pdfReader.metadata.author;
          if pdfReader.metadata.creation_date:
            metadata['creationDate'] = str(pdfReader.metadata.creation_date);
    except Exception as e:
      print(f'Error extracting metadata: {e}');

    # Extract rig number from filename
    rigMatch = re.search(r'[Rr]ig\s*(\d+)', metadata['fileName'], re.IGNORECASE);
    if rigMatch:
      metadata['rigNumber'] = rigMatch.group(1);

    return metadata;

  def parseBillingData(self, text, tables):
    """
    Parse billing data from extracted text and tables.

    @param {string} text - Extracted text
    @param {Array} tables - Extracted tables
    @returns {Object} Parsed billing data
    """
    billingData = {
      'amounts': [],
      'dates': [],
      'items': [],
      'totals': []
    };

    # Extract monetary values
    amountPattern = r'[\d,]+\.?\d*\s*(?:OMR|USD|ريال|دولار)?';
    amounts = re.findall(amountPattern, text);
    billingData['amounts'] = amounts;

    # Extract dates
    datePattern = r'\d{1,2}[/-]\d{1,2}[/-]\d{2,4}';
    dates = re.findall(datePattern, text);
    billingData['dates'] = dates;

    # Process tables for structured data
    if tables:
      for table in tables:
        df = pd.DataFrame(table['data']);
        if not df.empty:
          billingData['items'].append({
            'page': table['page'],
            'tableData': df.to_dict('records')
          });

    return billingData;

  def processPDF(self, pdfPath, rigNumber=None):
    """
    Process a PDF file and extract all data.

    @param {string|Path} pdfPath - Path to PDF file
    @param {string|null} rigNumber - Optional rig number
    @returns {Object|null} Extracted data or None on error
    """
    pdfPath = Path(pdfPath);
    if not pdfPath.exists():
      print(f'PDF file not found: {pdfPath}');
      return None;

    print(f'Processing PDF: {pdfPath.name}');

    metadata = self.extractMetadata(pdfPath);
    if rigNumber:
      metadata['rigNumber'] = rigNumber;

    text = self.extractTextFromPDF(pdfPath);
    if text is None:
      return None;

    tables = self.extractTablesFromPDF(pdfPath);
    billingData = self.parseBillingData(text, tables);

    extractedData = {
      'metadata': metadata,
      'text': text[:10000],  # Store first 10000 chars
      'tables': tables,
      'billingData': billingData,
      'extractionDate': datetime.now().isoformat()
    };

    return extractedData;

  def addToDatabase(self, extractedData):
    """
    Add extracted data to database.

    @param {Object} extractedData - Extracted data object
    @returns {boolean} Success status
    """
    if not extractedData:
      return False;

    # Check if file already exists
    filePath = extractedData['metadata']['filePath'];
    existingIndex = None;
    for idx, record in enumerate(self.extractedData):
      if record['metadata']['filePath'] == filePath:
        existingIndex = idx;
        break;

    if existingIndex is not None:
      # Update existing record
      self.extractedData[existingIndex] = extractedData;
      print(f'Updated existing record for: {filePath}');
    else:
      # Add new record
      self.extractedData.append(extractedData);
      print(f'Added new record for: {filePath}');

    return self.saveData();

  def processDirectory(self, directoryPath):
    """
    Process all PDF files in a directory.

    @param {string|Path} directoryPath - Path to directory
    @returns {number} Number of files processed
    """
    directoryPath = Path(directoryPath);
    pdfFiles = list(directoryPath.rglob('*.pdf'));
    processedCount = 0;

    for pdfFile in pdfFiles:
      try:
        extractedData = self.processPDF(pdfFile);
        if extractedData:
          self.addToDatabase(extractedData);
          processedCount += 1;
      except Exception as e:
        print(f'Error processing {pdfFile.name}: {e}');

    return processedCount;

  def getDataDataFrame(self):
    """
    Convert extracted data to pandas DataFrame.

    @returns {DataFrame} DataFrame with extracted data
    """
    if not self.extractedData:
      return pd.DataFrame();

    records = [];
    for record in self.extractedData:
      metadata = record['metadata'];
      records.append({
        'fileName': metadata.get('fileName', ''),
        'rigNumber': metadata.get('rigNumber', ''),
        'fileSize': metadata.get('fileSize', 0),
        'pageCount': metadata.get('pageCount', 0),
        'uploadDate': metadata.get('uploadDate', ''),
        'extractionDate': record.get('extractionDate', ''),
        'filePath': metadata.get('filePath', '')
      });

    return pd.DataFrame(records);

  def exportToExcel(self, outputPath='billing_data.xlsx'):
    """
    Export extracted data to Excel file.

    @param {string} outputPath - Output Excel file path
    @returns {boolean} Success status
    """
    try:
      df = self.getDataDataFrame();
      if df.empty:
        print('No data to export');
        return False;

      with pd.ExcelWriter(outputPath, engine='openpyxl') as writer:
        df.to_excel(writer, sheet_name='Summary', index=False);

        # Export detailed data for each rig
        for record in self.extractedData:
          rigNum = record['metadata'].get('rigNumber', 'Unknown');
          sheetName = f'Rig_{rigNum}'[:31];  # Excel sheet name limit

          detailData = {
            'Field': ['File Name', 'File Path', 'Upload Date', 'Page Count', 'File Size'],
            'Value': [
              record['metadata'].get('fileName', ''),
              record['metadata'].get('filePath', ''),
              record['metadata'].get('uploadDate', ''),
              record['metadata'].get('pageCount', 0),
              record['metadata'].get('fileSize', 0)
            ]
          };
          detailDf = pd.DataFrame(detailData);
          detailDf.to_excel(writer, sheet_name=sheetName, index=False);

      print(f'Data exported to: {outputPath}');
      return True;
    except Exception as e:
      print(f'Error exporting to Excel: {e}');
      return False;

