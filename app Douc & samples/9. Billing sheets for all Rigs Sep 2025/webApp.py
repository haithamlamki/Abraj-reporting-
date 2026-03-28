"""
Web Application Interface for PDF Billing Sheets Processing
"""

from flask import Flask, render_template_string, request, redirect, url_for, flash, send_file, session, jsonify;
import os;
from pathlib import Path;
from pdfExtractor import PDFExtractor;
from fileUploader import FileUploader;
from reportGenerator import ReportGenerator;
from billingParser import BillingParser;
from qcValidator import QCValidator;
from billingExporter import BillingExporter;
import config;

app = Flask(__name__);
app.secret_key = os.urandom(24);

extractor = PDFExtractor();
uploader = FileUploader();
generator = ReportGenerator();

HTML_TEMPLATE = '''
<!DOCTYPE html>
<html dir="rtl" lang="ar">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>نظام معالجة فواتير PDF / PDF Billing Processing System</title>
  <style>
    * { margin: 0; padding: 0; box-sizing: border-box; }
    body {
      font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
      background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
      min-height: 100vh;
      padding: 20px;
    }
    .container {
      max-width: 1200px;
      margin: 0 auto;
      background: white;
      border-radius: 10px;
      box-shadow: 0 10px 40px rgba(0,0,0,0.2);
      padding: 30px;
    }
    h1 {
      color: #333;
      text-align: center;
      margin-bottom: 30px;
      border-bottom: 3px solid #667eea;
      padding-bottom: 15px;
    }
    .section {
      margin-bottom: 30px;
      padding: 20px;
      background: #f8f9fa;
      border-radius: 8px;
      border: 1px solid #e0e0e0;
    }
    .section h2 {
      color: #667eea;
      margin-bottom: 15px;
      font-size: 1.5em;
    }
    .form-group {
      margin-bottom: 15px;
    }
    label {
      display: block;
      margin-bottom: 5px;
      font-weight: bold;
      color: #555;
    }
    input[type="file"], input[type="text"], select {
      width: 100%;
      padding: 10px;
      border: 2px solid #ddd;
      border-radius: 5px;
      font-size: 14px;
    }
    input[type="file"]:focus, input[type="text"]:focus, select:focus {
      outline: none;
      border-color: #667eea;
    }
    button {
      background: #667eea;
      color: white;
      padding: 12px 30px;
      border: none;
      border-radius: 5px;
      cursor: pointer;
      font-size: 16px;
      font-weight: bold;
      transition: background 0.3s;
      width: 100%;
      margin-top: 10px;
    }
    button:hover {
      background: #5568d3;
    }
    .stats {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
      gap: 15px;
      margin-top: 20px;
    }
    .stat-card {
      background: white;
      padding: 20px;
      border-radius: 8px;
      text-align: center;
      box-shadow: 0 2px 10px rgba(0,0,0,0.1);
    }
    .stat-card h3 {
      color: #667eea;
      font-size: 2em;
      margin-bottom: 5px;
    }
    .stat-card p {
      color: #666;
      font-size: 14px;
    }
    .alert {
      padding: 15px;
      margin-bottom: 20px;
      border-radius: 5px;
      border-left: 4px solid;
    }
    .alert-success {
      background: #d4edda;
      border-color: #28a745;
      color: #155724;
    }
    .alert-error {
      background: #f8d7da;
      border-color: #dc3545;
      color: #721c24;
    }
    .action-buttons {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
      gap: 10px;
      margin-top: 20px;
    }
  </style>
</head>
<body>
  <div class="container">
    <h1>نظام معالجة فواتير PDF<br>PDF Billing Processing System</h1>

    {% with messages = get_flashed_messages(with_categories=true) %}
      {% if messages %}
        {% for category, message in messages %}
          <div class="alert alert-{{ category }}">
            {{ message }}
          </div>
        {% endfor %}
      {% endif %}
    {% endwith %}

    <div class="section">
      <h2>رفع ملف PDF / Upload PDF File</h2>
      <form method="POST" action="/upload" enctype="multipart/form-data">
        <div class="form-group">
          <label for="file">اختر ملف PDF / Select PDF File:</label>
          <input type="file" name="file" id="file" accept=".pdf" required>
        </div>
        <div class="form-group">
          <label for="rigNumber">رقم الـ Rig (اختياري) / Rig Number (Optional):</label>
          <input type="text" name="rigNumber" id="rigNumber" placeholder="103">
        </div>
        <button type="submit">رفع ومعالجة / Upload & Process</button>
      </form>
    </div>

    <div class="section">
      <h2>الإحصائيات / Statistics</h2>
      <div class="stats">
        <div class="stat-card">
          <h3>{{ total_files }}</h3>
          <p>إجمالي الملفات / Total Files</p>
        </div>
        <div class="stat-card">
          <h3>{{ total_rigs }}</h3>
          <p>عدد الـ Rigs / Number of Rigs</p>
        </div>
        <div class="stat-card">
          <h3>{{ total_pages }}</h3>
          <p>إجمالي الصفحات / Total Pages</p>
        </div>
      </div>
    </div>

    <div class="section">
      <h2>الإجراءات / Actions</h2>
      <div class="action-buttons">
        <form method="POST" action="/process_all">
          <button type="submit">معالجة جميع الملفات / Process All Files</button>
        </form>
        <form method="POST" action="/generate_reports">
          <button type="submit">إنشاء التقارير / Generate Reports</button>
        </form>
        <form method="GET" action="/download_summary">
          <button type="submit">تحميل التقرير / Download Summary</button>
        </form>
        <form method="GET" action="/billing">
          <button type="submit" style="background: #28a745;">📊 Billing Analysis System</button>
        </form>
      </div>
    </div>
  </div>
</body>
</html>
''';

@app.route('/')
def index():
  """Main page."""
  data = extractor.loadData();
  totalFiles = len(data);
  
  rigsSet = set();
  totalPages = 0;
  for record in data:
    rigNum = record['metadata'].get('rigNumber');
    if rigNum:
      rigsSet.add(rigNum);
    totalPages += record['metadata'].get('pageCount', 0);
  
  return render_template_string(HTML_TEMPLATE,
    total_files=totalFiles,
    total_rigs=len(rigsSet),
    total_pages=totalPages
  );

@app.route('/upload', methods=['POST'])
def upload_file():
  """Handle file upload."""
  try:
    if 'file' not in request.files:
      flash('No file selected. Please choose a PDF file.', 'error');
      return redirect(url_for('index'));
    
    file = request.files['file'];
    rigNumber = request.form.get('rigNumber') or None;
    
    if file.filename == '' or not file.filename:
      flash('No file selected. Please choose a PDF file.', 'error');
      return redirect(url_for('index'));
    
    if not uploader.isAllowedFile(file.filename):
      flash(f'Invalid file type: {file.filename}. Only PDF files are allowed.', 'error');
      return redirect(url_for('index'));
    
    print(f'Uploading file: {file.filename}');
    fileInfo = uploader.saveUploadedFile(file, rigNumber);
    
    if not fileInfo:
      flash('Error saving uploaded file. Please try again.', 'error');
      return redirect(url_for('index'));
    
    print(f'Processing PDF: {fileInfo["filePath"]}');
    extractedData = extractor.processPDF(fileInfo['filePath'], rigNumber);
    
    if not extractedData:
      flash(f'Error extracting data from PDF: {file.filename}. The file may be corrupted or password-protected.', 'error');
      return redirect(url_for('index'));
    
    success = extractor.addToDatabase(extractedData);
    
    if success:
      flash(f'✓ Success! File "{fileInfo["savedName"]}" processed and added to database.', 'success');
      print(f'Successfully processed: {fileInfo["savedName"]}');
    else:
      flash('Error saving data to database. Please try again.', 'error');
    
    return redirect(url_for('index'));
  except Exception as e:
    print(f'Upload error: {e}');
    flash(f'Error during upload: {str(e)}', 'error');
    return redirect(url_for('index'));

@app.route('/process_all', methods=['POST'])
def process_all():
  """Process all PDF files in directory."""
  baseDir = Path(__file__).parent;
  processedCount = extractor.processDirectory(baseDir);
  
  flash(f'Processed {processedCount} PDF files', 'success');
  return redirect(url_for('index'));

@app.route('/generate_reports', methods=['POST'])
def generate_reports():
  """Generate all reports."""
  summaryPath = generator.generateSummaryReport();
  allRigsPath = generator.generateAllRigsReport();
  
  if summaryPath and allRigsPath:
    flash('Reports generated successfully', 'success');
  else:
    flash('Error generating reports', 'error');
  
  return redirect(url_for('index'));

@app.route('/download_summary')
def download_summary():
  """Download summary report."""
  reportsDir = Path('reports');
  summaryFiles = sorted(reportsDir.glob('summary_report_*.xlsx'), reverse=True);
  
  if summaryFiles:
    return send_file(str(summaryFiles[0]), as_attachment=True);
  else:
    flash('No summary report available. Please generate reports first.', 'error');
    return redirect(url_for('index'));

# Billing Analysis Routes

BILLING_TEMPLATE = '''
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Billing PDF Analysis / تحليل فواتير PDF</title>
  <style>
    * { margin: 0; padding: 0; box-sizing: border-box; }
    body {
      font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
      background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
      min-height: 100vh;
      padding: 20px;
    }
    .container {
      max-width: 1400px;
      margin: 0 auto;
      background: white;
      border-radius: 10px;
      box-shadow: 0 10px 40px rgba(0,0,0,0.3);
      padding: 30px;
    }
    h1 {
      color: #333;
      text-align: center;
      margin-bottom: 10px;
      border-bottom: 3px solid #667eea;
      padding-bottom: 15px;
    }
    .nav-links {
      text-align: center;
      margin-bottom: 20px;
    }
    .nav-links a {
      color: #667eea;
      text-decoration: none;
      margin: 0 15px;
      font-weight: 500;
    }
    .nav-links a:hover {
      text-decoration: underline;
    }
    .section {
      margin-bottom: 30px;
      padding: 20px;
      background: #f8f9fa;
      border-radius: 8px;
      border: 1px solid #e0e0e0;
    }
    .section h2 {
      color: #667eea;
      margin-bottom: 15px;
      font-size: 1.3em;
    }
    .upload-area {
      border: 2px dashed #667eea;
      border-radius: 8px;
      padding: 40px 20px;
      text-align: center;
      background: white;
      cursor: pointer;
      transition: all 0.3s;
    }
    .upload-area:hover {
      background: #f0f4ff;
      border-color: #5568d3;
    }
    .upload-area.dragover {
      background: #e6edff;
      border-color: #4558c9;
    }
    .form-group {
      margin-bottom: 15px;
    }
    label {
      display: block;
      margin-bottom: 5px;
      font-weight: 600;
      color: #555;
    }
    input[type="file"], input[type="number"] {
      width: 100%;
      padding: 10px;
      border: 2px solid #ddd;
      border-radius: 5px;
      font-size: 14px;
    }
    input:focus {
      outline: none;
      border-color: #667eea;
    }
    button {
      background: #667eea;
      color: white;
      padding: 12px 30px;
      border: none;
      border-radius: 5px;
      cursor: pointer;
      font-size: 16px;
      font-weight: bold;
      transition: background 0.3s;
      width: 100%;
      margin-top: 10px;
    }
    button:hover {
      background: #5568d3;
    }
    button:disabled {
      background: #ccc;
      cursor: not-allowed;
    }
    .file-list {
      margin-top: 15px;
      max-height: 200px;
      overflow-y: auto;
    }
    .file-item {
      padding: 8px 12px;
      background: white;
      margin-bottom: 5px;
      border-radius: 4px;
      display: flex;
      justify-content: space-between;
      align-items: center;
      border-left: 3px solid #667eea;
    }
    .file-item .status {
      font-size: 12px;
      padding: 2px 8px;
      border-radius: 3px;
    }
    .status.success {
      background: #d4edda;
      color: #155724;
    }
    .status.error {
      background: #f8d7da;
      color: #721c24;
    }
    .status.processing {
      background: #fff3cd;
      color: #856404;
    }
    table {
      width: 100%;
      border-collapse: collapse;
      margin-top: 15px;
      background: white;
      font-size: 13px;
    }
    th, td {
      padding: 10px;
      text-align: left;
      border-bottom: 1px solid #ddd;
    }
    th {
      background: #667eea;
      color: white;
      font-weight: 600;
      position: sticky;
      top: 0;
    }
    tr:hover {
      background: #f5f5f5;
    }
    .table-container {
      max-height: 400px;
      overflow-y: auto;
      border: 1px solid #ddd;
      border-radius: 5px;
    }
    .tab-buttons {
      display: flex;
      gap: 10px;
      margin-bottom: 15px;
    }
    .tab-btn {
      flex: 1;
      padding: 10px;
      border: 2px solid #667eea;
      background: white;
      color: #667eea;
      border-radius: 5px;
      cursor: pointer;
      font-weight: 600;
    }
    .tab-btn.active {
      background: #667eea;
      color: white;
    }
    .tab-content {
      display: none;
    }
    .tab-content.active {
      display: block;
    }
    .alert {
      padding: 15px;
      margin-bottom: 20px;
      border-radius: 5px;
      border-left: 4px solid;
    }
    .alert-success {
      background: #d4edda;
      border-color: #28a745;
      color: #155724;
    }
    .alert-error {
      background: #f8d7da;
      border-color: #dc3545;
      color: #721c24;
    }
    .alert-warning {
      background: #fff3cd;
      border-color: #ffc107;
      color: #856404;
    }
    .qc-badge {
      display: inline-block;
      padding: 4px 12px;
      border-radius: 12px;
      font-size: 12px;
      font-weight: 600;
      margin-left: 10px;
    }
    .qc-pass {
      background: #d4edda;
      color: #155724;
    }
    .qc-warning {
      background: #fff3cd;
      color: #856404;
    }
    .qc-error {
      background: #f8d7da;
      color: #721c24;
    }
    .download-buttons {
      display: flex;
      gap: 10px;
      margin-top: 20px;
    }
    .download-buttons button {
      flex: 1;
    }
    .loading {
      display: none;
      text-align: center;
      padding: 20px;
    }
    .loading.active {
      display: block;
    }
    .spinner {
      border: 3px solid #f3f3f3;
      border-top: 3px solid #667eea;
      border-radius: 50%;
      width: 40px;
      height: 40px;
      animation: spin 1s linear infinite;
      margin: 0 auto;
    }
    @keyframes spin {
      0% { transform: rotate(0deg); }
      100% { transform: rotate(360deg); }
    }
  </style>
</head>
<body>
  <div class="container">
    <h1>Billing PDF Analysis System<br>نظام تحليل فواتير PDF</h1>
    
    <div class="nav-links">
      <a href="/">← Back to Main Dashboard</a>
    </div>

    {% with messages = get_flashed_messages(with_categories=true) %}
      {% if messages %}
        {% for category, message in messages %}
          <div class="alert alert-{{ category }}">
            {{ message }}
          </div>
        {% endfor %}
      {% endif %}
    {% endwith %}

    <div class="section">
      <h2>1. Upload Billing PDFs</h2>
      <form method="POST" action="/billing/upload" enctype="multipart/form-data" id="uploadForm">
        <div class="upload-area" id="uploadArea">
          <p style="font-size: 18px; color: #667eea; margin-bottom: 10px;">📄 Drag & Drop PDF Files Here</p>
          <p style="color: #666;">or click to select files</p>
          <input type="file" name="files" id="fileInput" accept=".pdf" multiple style="display: none;">
        </div>
        
        <div id="fileList" class="file-list"></div>
        
        <div class="form-group">
          <label for="fxRate">FX Rate (OMR to USD):</label>
          <input type="number" name="fxRate" id="fxRate" step="0.0001" value="{{ fx_rate }}" placeholder="2.6008">
        </div>
        
        <button type="submit" id="processBtn">Process PDFs</button>
      </form>
      
      <div class="loading" id="loading">
        <div class="spinner"></div>
        <p style="margin-top: 15px;">Processing PDFs...</p>
      </div>
    </div>

    {% if results %}
    <div class="section">
      <h2>2. Processing Results
        {% if qc_summary.total_errors > 0 %}
          <span class="qc-badge qc-error">{{ qc_summary.total_errors }} Errors</span>
        {% endif %}
        {% if qc_summary.total_warnings > 0 %}
          <span class="qc-badge qc-warning">{{ qc_summary.total_warnings }} Warnings</span>
        {% endif %}
        {% if qc_summary.total_errors == 0 and qc_summary.total_warnings == 0 %}
          <span class="qc-badge qc-pass">✓ All Clear</span>
        {% endif %}
      </h2>
      
      <div class="file-list">
        {% for result in results %}
        <div class="file-item">
          <span>{{ result.filename }}</span>
          {% if result.error %}
            <span class="status error">Error: {{ result.error }}</span>
          {% elif result.qc_results.has_hard_errors %}
            <span class="status error">{{ result.qc_results.hard_errors|length }} Error(s)</span>
          {% elif result.qc_results.has_warnings %}
            <span class="status warning">{{ result.qc_results.warnings|length }} Warning(s)</span>
          {% else %}
            <span class="status success">✓ Success</span>
          {% endif %}
        </div>
        {% endfor %}
      </div>
    </div>

    <div class="section">
      <h2>3. Data Tables</h2>
      
      <div class="tab-buttons">
        <button class="tab-btn active" onclick="switchTab('allDetails')">All Details</button>
        <button class="tab-btn" onclick="switchTab('perRate')">Per-Rate Summary</button>
        <button class="tab-btn" onclick="switchTab('nptMatrix')">NPT Matrix</button>
      </div>

      <div id="allDetails" class="tab-content active">
        <h3>All Details</h3>
        <div class="table-container">
          <table>
            <thead>
              <tr>
                <th>Ticket #</th>
                <th>Rig</th>
                <th>Well</th>
                <th>Date</th>
                <th>Rate Type</th>
                <th>Hours</th>
                <th>Amount</th>
                <th>Currency</th>
              </tr>
            </thead>
            <tbody>
              {% for row in tables.all_details %}
              <tr>
                <td>{{ row['Ticket #'] }}</td>
                <td>{{ row['Rig'] }}</td>
                <td>{{ row['Well'] }}</td>
                <td>{{ row['Date'] }}</td>
                <td>{{ row['Rate Type'] }}</td>
                <td>{{ row['Hours'] }}</td>
                <td>{{ row['Amount'] }}</td>
                <td>{{ row['Currency'] }}</td>
              </tr>
              {% endfor %}
            </tbody>
          </table>
        </div>
      </div>

      <div id="perRate" class="tab-content">
        <h3>Per-Rate Summary</h3>
        <div class="table-container">
          <table>
            <thead>
              <tr>
                <th>Rate Type</th>
                <th>Total Hours</th>
                <th>Total Amount</th>
                <th>Occurrences</th>
              </tr>
            </thead>
            <tbody>
              {% for row in tables.per_rate %}
              <tr>
                <td>{{ row['Rate Type'] }}</td>
                <td>{{ row['Total Hours'] }}</td>
                <td>{{ row['Total Amount'] }}</td>
                <td>{{ row['Occurrences'] }}</td>
              </tr>
              {% endfor %}
            </tbody>
          </table>
        </div>
      </div>

      <div id="nptMatrix" class="tab-content">
        <h3>NPT Analysis Matrix</h3>
        <div class="table-container">
          <table>
            <thead>
              <tr>
                <th>Category</th>
                <th>Hours</th>
                <th>Percentage</th>
              </tr>
            </thead>
            <tbody>
              {% for row in tables.matrix %}
              <tr>
                <td><strong>{{ row['Category'] }}</strong></td>
                <td>{{ row['Hours'] }}</td>
                <td>{{ row['Percentage'] }}%</td>
              </tr>
              {% endfor %}
            </tbody>
          </table>
        </div>
      </div>

      <div class="download-buttons">
        <form method="GET" action="/billing/export/excel">
          <button type="submit">⬇ Download Excel</button>
        </form>
        <form method="GET" action="/billing/export/json">
          <button type="submit">⬇ Download JSON</button>
        </form>
      </div>
    </div>
    {% endif %}
  </div>

  <script>
    const uploadArea = document.getElementById('uploadArea');
    const fileInput = document.getElementById('fileInput');
    const fileList = document.getElementById('fileList');
    const uploadForm = document.getElementById('uploadForm');
    const processBtn = document.getElementById('processBtn');
    const loading = document.getElementById('loading');

    uploadArea.addEventListener('click', () => fileInput.click());

    uploadArea.addEventListener('dragover', (e) => {
      e.preventDefault();
      uploadArea.classList.add('dragover');
    });

    uploadArea.addEventListener('dragleave', () => {
      uploadArea.classList.remove('dragover');
    });

    uploadArea.addEventListener('drop', (e) => {
      e.preventDefault();
      uploadArea.classList.remove('dragover');
      fileInput.files = e.dataTransfer.files;
      updateFileList();
    });

    fileInput.addEventListener('change', updateFileList);

    function updateFileList() {
      fileList.innerHTML = '';
      const files = fileInput.files;
      if (files.length > 0) {
        for (let i = 0; i < files.length; i++) {
          const div = document.createElement('div');
          div.className = 'file-item';
          div.innerHTML = `
            <span>${files[i].name}</span>
            <span class="status processing">Ready to process</span>
          `;
          fileList.appendChild(div);
        }
        processBtn.disabled = false;
      } else {
        processBtn.disabled = true;
      }
    }

    uploadForm.addEventListener('submit', (e) => {
      if (fileInput.files.length === 0) {
        e.preventDefault();
        alert('Please select at least one PDF file');
        return;
      }
      processBtn.disabled = true;
      loading.classList.add('active');
    });

    function switchTab(tabName) {
      document.querySelectorAll('.tab-content').forEach(tab => {
        tab.classList.remove('active');
      });
      document.querySelectorAll('.tab-btn').forEach(btn => {
        btn.classList.remove('active');
      });
      document.getElementById(tabName).classList.add('active');
      event.target.classList.add('active');
    }
  </script>
</body>
</html>
''';

@app.route('/billing')
def billing():
  """Billing analysis main page."""
  return render_template_string(BILLING_TEMPLATE, fx_rate=config.DEFAULT_FX_RATE);

@app.route('/billing/upload', methods=['POST'])
def billing_upload():
  """Handle billing PDF upload and processing."""
  try:
    if 'files' not in request.files:
      flash('No files selected', 'error');
      return redirect(url_for('billing'));

    files = request.files.getlist('files');
    if not files or all(f.filename == '' for f in files):
      flash('No files selected', 'error');
      return redirect(url_for('billing'));

    # Get FX rate
    fxRate = float(request.form.get('fxRate', config.DEFAULT_FX_RATE));

    # Store results in session
    parsedDataList = [];
    qcResultsList = [];
    results = [];

    billingExporter = BillingExporter();
    validator = QCValidator();

    # Process each file
    for file in files:
      if file and file.filename and file.filename.endswith('.pdf'):
        try:
          # Save file temporarily
          tempPath = Path('uploads') / f'billing_{file.filename}';
          file.save(str(tempPath));

          # Parse PDF
          parser = BillingParser(fxRate);
          parsedData = parser.parseBillingPDF(tempPath);
          
          # Validate
          qcResults = validator.validate(parsedData);

          parsedDataList.append(parsedData);
          qcResultsList.append(qcResults);

          results.append({
            'filename': file.filename,
            'success': True,
            'qc_results': qcResults
          });

        except Exception as e:
          print(f'Error processing {file.filename}: {e}');
          results.append({
            'filename': file.filename,
            'success': False,
            'error': str(e)
          });

    # Store in session
    session['parsed_data'] = parsedDataList;
    session['qc_results'] = qcResultsList;

    # Generate tables for display
    allTables = {
      'all_details': [],
      'per_rate': [],
      'matrix': []
    };

    for parsedData in parsedDataList:
      parser = BillingParser(fxRate);
      tables = parser.generateOutputTables(parsedData);
      allTables['all_details'].extend(tables['all_details']);
      allTables['per_rate'].extend(tables['per_rate']);
      allTables['matrix'].extend(tables['matrix']);

    # Calculate QC summary
    qcSummary = {
      'total_errors': sum(len(qc.get('hard_errors', [])) for qc in qcResultsList),
      'total_warnings': sum(len(qc.get('warnings', [])) for qc in qcResultsList)
    };

    flash(f'Processed {len(parsedDataList)} PDF file(s) successfully', 'success');

    return render_template_string(BILLING_TEMPLATE,
      fx_rate=fxRate,
      results=results,
      tables=allTables,
      qc_summary=qcSummary
    );

  except Exception as e:
    print(f'Upload error: {e}');
    flash(f'Error during upload: {str(e)}', 'error');
    return redirect(url_for('billing'));

@app.route('/billing/export/excel')
def billing_export_excel():
  """Export billing data to Excel."""
  try:
    parsedDataList = session.get('parsed_data', []);
    qcResultsList = session.get('qc_results', []);

    if not parsedDataList:
      flash('No data to export. Please process PDFs first.', 'error');
      return redirect(url_for('billing'));

    exporter = BillingExporter();
    filePath = exporter.exportToExcel(parsedDataList, qcResultsList);

    return send_file(filePath, as_attachment=True);

  except Exception as e:
    print(f'Export error: {e}');
    flash(f'Error exporting to Excel: {str(e)}', 'error');
    return redirect(url_for('billing'));

@app.route('/billing/export/json')
def billing_export_json():
  """Export billing data to JSON."""
  try:
    parsedDataList = session.get('parsed_data', []);
    qcResultsList = session.get('qc_results', []);

    if not parsedDataList:
      flash('No data to export. Please process PDFs first.', 'error');
      return redirect(url_for('billing'));

    exporter = BillingExporter();
    filePath = exporter.exportToJSON(parsedDataList, qcResultsList);

    return send_file(filePath, as_attachment=True);

  except Exception as e:
    print(f'Export error: {e}');
    flash(f'Error exporting to JSON: {str(e)}', 'error');
    return redirect(url_for('billing'));

if __name__ == '__main__':
  # Create necessary directories
  Path('uploads').mkdir(exist_ok=True);
  Path('extracted_data').mkdir(exist_ok=True);
  Path('reports').mkdir(exist_ok=True);
  Path('billing_outputs').mkdir(exist_ok=True);
  
  print('Starting web server...');
  print('Access the application at: http://localhost:5000');
  print('Billing Analysis: http://localhost:5000/billing');
  app.run(debug=True, host='0.0.0.0', port=5000);

