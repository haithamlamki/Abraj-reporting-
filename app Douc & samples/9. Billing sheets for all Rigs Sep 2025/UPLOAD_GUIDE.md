# File Upload Guide / دليل رفع الملفات

## Browser Issues Fix / حل مشاكل المتصفح

If you see a blank page in the browser:

### Method 1: Clear Cache and Service Workers / الطريقة الأولى: مسح الـ Cache

1. **Open Developer Tools** (Press F12)
2. **Go to Application tab**
3. **Click "Clear storage"** in the left sidebar
4. **Check all boxes** and click "Clear site data"
5. **Refresh the page** (F5)

### Method 2: Use Incognito/Private Mode / الطريقة الثانية: استخدام الوضع الخاص

1. Press `Ctrl + Shift + N` (Chrome) or `Ctrl + Shift + P` (Firefox)
2. Navigate to `http://localhost:5000`
3. The page should load correctly

### Method 3: Use Command Line Upload / الطريقة الثالثة: استخدام سطر الأوامر

If the web interface doesn't work, you can upload files via command line:

```bash
# Install requests if needed
pip install requests

# Upload a file
python test_upload.py "path\to\your\file.pdf" [rig_number]

# Example:
python test_upload.py "Rig 103\BRNW 109 Sep.pdf" 103
```

## Web Interface Upload / رفع الملفات عبر الواجهة الويب

Once the page loads correctly:

1. **Click "Choose File"** under "رفع ملف PDF / Upload PDF File"
2. **Select your PDF file**
3. **(Optional) Enter Rig Number** if you want to organize by rig
4. **Click "رفع ومعالجة / Upload & Process"**
5. Wait for the success message

## Direct File Processing / معالجة الملفات مباشرة

You can also process files directly without uploading:

```bash
# Process a single file
python main.py upload "path\to\file.pdf" [rig_number]

# Process all PDFs in directory
python main.py process
```

## Troubleshooting / حل المشاكل

**If upload fails:**
- Check that the file is a valid PDF
- Ensure the file is not password-protected
- Check file size (very large files may timeout)
- Look at the terminal/server logs for error messages

**If page is blank:**
- Try Method 1 or Method 2 above
- Restart the web server: Stop it (Ctrl+C) and run `python webApp.py` again
- Try a different browser

## Upload Status / حالة الرفع

After uploading, check:
- **Terminal output**: Shows processing progress
- **Web page**: Shows success/error messages
- **Database**: Check `extracted_data/extracted_data.json`
- **Uploads folder**: Files saved in `uploads/` directory

