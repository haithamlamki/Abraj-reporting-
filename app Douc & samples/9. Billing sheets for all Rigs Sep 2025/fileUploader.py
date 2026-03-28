"""
File Upload Handler Module
Handles PDF file uploads and processing.
"""

import os;
import shutil;
from pathlib import Path;
from datetime import datetime;
from werkzeug.utils import secure_filename;

class FileUploader:
  """Handles PDF file uploads.""";

  def __init__(self, uploadDir='uploads'):
    """
    Initialize file uploader.

    @param {string} uploadDir - Directory for uploaded files
    """
    self.uploadDir = Path(uploadDir);
    self.uploadDir.mkdir(exist_ok=True);
    self.allowedExtensions = {'.pdf'};

  def isAllowedFile(self, filename):
    """
    Check if file extension is allowed.

    @param {string} filename - File name
    @returns {boolean} True if allowed
    """
    return Path(filename).suffix.lower() in self.allowedExtensions;

  def saveUploadedFile(self, file, rigNumber=None):
    """
    Save uploaded file to upload directory.

    @param {File} file - Uploaded file object
    @param {string|null} rigNumber - Optional rig number
    @returns {Object|null} File info or None on error
    """
    if not file or not file.filename:
      return None;

    if not self.isAllowedFile(file.filename):
      return None;

    # Secure filename
    filename = secure_filename(file.filename);
    
    # Create rig-specific subdirectory if rig number provided
    if rigNumber:
      rigDir = self.uploadDir / f'Rig_{rigNumber}';
      rigDir.mkdir(exist_ok=True);
      filePath = rigDir / filename;
    else:
      filePath = self.uploadDir / filename;

    # Handle filename conflicts
    if filePath.exists():
      timestamp = datetime.now().strftime('%Y%m%d_%H%M%S');
      name = filePath.stem;
      extension = filePath.suffix;
      filePath = filePath.parent / f'{name}_{timestamp}{extension}';

    try:
      file.save(str(filePath));
      return {
        'originalName': file.filename,
        'savedName': filePath.name,
        'filePath': str(filePath),
        'fileSize': os.path.getsize(filePath),
        'uploadDate': datetime.now().isoformat(),
        'rigNumber': rigNumber
      };
    except Exception as e:
      print(f'Error saving file: {e}');
      return None;

  def uploadFromPath(self, sourcePath, rigNumber=None):
    """
    Upload file from local path.

    @param {string|Path} sourcePath - Source file path
    @param {string|null} rigNumber - Optional rig number
    @returns {Object|null} File info or None on error
    """
    sourcePath = Path(sourcePath);
    if not sourcePath.exists():
      return None;

    if not self.isAllowedFile(sourcePath.name):
      return None;

    filename = sourcePath.name;

    # Create rig-specific subdirectory if rig number provided
    if rigNumber:
      rigDir = self.uploadDir / f'Rig_{rigNumber}';
      rigDir.mkdir(exist_ok=True);
      destPath = rigDir / filename;
    else:
      destPath = self.uploadDir / filename;

    # Handle filename conflicts
    if destPath.exists():
      timestamp = datetime.now().strftime('%Y%m%d_%H%M%S');
      name = destPath.stem;
      extension = destPath.suffix;
      destPath = destPath.parent / f'{name}_{timestamp}{extension}';

    try:
      shutil.copy2(sourcePath, destPath);
      return {
        'originalName': sourcePath.name,
        'savedName': destPath.name,
        'filePath': str(destPath),
        'fileSize': os.path.getsize(destPath),
        'uploadDate': datetime.now().isoformat(),
        'rigNumber': rigNumber
      };
    except Exception as e:
      print(f'Error copying file: {e}');
      return None;

  def listUploadedFiles(self):
    """
    List all uploaded files.

    @returns {Array} List of file info objects
    """
    files = [];
    if not self.uploadDir.exists():
      return files;

    for filePath in self.uploadDir.rglob('*.pdf'):
      files.append({
        'name': filePath.name,
        'path': str(filePath),
        'size': os.path.getsize(filePath),
        'modifiedDate': datetime.fromtimestamp(filePath.stat().st_mtime).isoformat()
      });

    return files;

