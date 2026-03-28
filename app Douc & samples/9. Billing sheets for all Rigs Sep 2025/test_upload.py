"""
Test script for file upload functionality
"""

import requests;
import os;
from pathlib import Path;

def testUpload(pdfPath, rigNumber=None):
  """
  Test file upload to the web application.

  @param {string} pdfPath - Path to PDF file to upload
  @param {string|null} rigNumber - Optional rig number
  """
  url = 'http://localhost:5000/upload';
  
  if not os.path.exists(pdfPath):
    print(f'Error: File not found: {pdfPath}');
    return False;
  
  try:
    with open(pdfPath, 'rb') as f:
      files = {'file': (os.path.basename(pdfPath), f, 'application/pdf')};
      data = {};
      if rigNumber:
        data['rigNumber'] = rigNumber;
      
      print(f'Uploading {pdfPath}...');
      response = requests.post(url, files=files, data=data);
      
      if response.status_code == 200:
        print('✓ Upload successful!');
        print(f'Response: {response.url}');
        return True;
      else:
        print(f'✗ Upload failed with status code: {response.status_code}');
        return False;
  except Exception as e:
    print(f'Error during upload: {e}');
    return False;

if __name__ == '__main__':
  import sys;
  
  if len(sys.argv) < 2:
    print('Usage: python test_upload.py <pdf_file_path> [rig_number]');
    print('Example: python test_upload.py "Rig 103\file.pdf" 103');
    sys.exit(1);
  
  pdfPath = sys.argv[1];
  rigNumber = sys.argv[2] if len(sys.argv) > 2 else None;
  
  testUpload(pdfPath, rigNumber);

