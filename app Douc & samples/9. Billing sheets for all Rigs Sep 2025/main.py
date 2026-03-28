"""
Main Application - PDF Billing Sheets Processing System
"""

import os;
import sys;
from pathlib import Path;
from pdfExtractor import PDFExtractor;
from fileUploader import FileUploader;
from reportGenerator import ReportGenerator;

def processExistingPDFs(baseDir):
  """
  Process all existing PDF files in the directory structure.

  @param {string|Path} baseDir - Base directory path
  """
  baseDir = Path(baseDir);
  extractor = PDFExtractor();
  
  print('Starting PDF processing...');
  print(f'Scanning directory: {baseDir}');
  
  processedCount = extractor.processDirectory(baseDir);
  
  print(f'\nProcessing complete!');
  print(f'Total files processed: {processedCount}');
  print(f'Data saved to: {extractor.dataFile}');
  
  return processedCount;

def generateAllReports():
  """Generate all available reports."""
  generator = ReportGenerator();
  
  print('\nGenerating reports...');
  
  # Summary report
  summaryPath = generator.generateSummaryReport();
  if summaryPath:
    print(f'✓ Summary report: {summaryPath}');
  
  # All rigs report
  allRigsPath = generator.generateAllRigsReport();
  if allRigsPath:
    print(f'✓ All rigs report: {allRigsPath}');
  
  print('\nReport generation complete!');

def uploadAndProcessPDF(pdfPath, rigNumber=None):
  """
  Upload and process a single PDF file.

  @param {string|Path} pdfPath - Path to PDF file
  @param {string|null} rigNumber - Optional rig number
  """
  uploader = FileUploader();
  extractor = PDFExtractor();
  
  print(f'Uploading file: {pdfPath}');
  fileInfo = uploader.uploadFromPath(pdfPath, rigNumber);
  
  if not fileInfo:
    print('Error uploading file');
    return False;
  
  print(f'Processing PDF: {fileInfo["savedName"]}');
  extractedData = extractor.processPDF(fileInfo['filePath'], rigNumber);
  
  if not extractedData:
    print('Error extracting data from PDF');
    return False;
  
  success = extractor.addToDatabase(extractedData);
  
  if success:
    print('✓ File processed and added to database');
  else:
    print('Error adding data to database');
  
  return success;

def main():
  """Main application entry point."""
  if len(sys.argv) > 1:
    command = sys.argv[1];
    
    if command == 'process':
      # Process all existing PDFs
      baseDir = Path(__file__).parent;
      processExistingPDFs(baseDir);
      generateAllReports();
    
    elif command == 'upload':
      # Upload and process a specific file
      if len(sys.argv) < 3:
        print('Usage: python main.py upload <pdf_path> [rig_number]');
        return;
      
      pdfPath = sys.argv[2];
      rigNumber = sys.argv[3] if len(sys.argv) > 3 else None;
      uploadAndProcessPDF(pdfPath, rigNumber);
    
    elif command == 'reports':
      # Generate reports
      generateAllReports();
    
    elif command == 'rig':
      # Generate report for specific rig
      if len(sys.argv) < 3:
        print('Usage: python main.py rig <rig_number>');
        return;
      
      rigNumber = sys.argv[2];
      generator = ReportGenerator();
      generator.generateRigReport(rigNumber);
    
    else:
      print('Unknown command. Available commands:');
      print('  process - Process all existing PDFs');
      print('  upload <pdf_path> [rig_number] - Upload and process a PDF');
      print('  reports - Generate all reports');
      print('  rig <rig_number> - Generate report for specific rig');
  else:
    # Default: process all existing PDFs
    baseDir = Path(__file__).parent;
    processExistingPDFs(baseDir);
    generateAllReports();

if __name__ == '__main__':
  main();

