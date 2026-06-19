# Google Drive File Uploader

A robust, user-friendly Python script to upload files to Google Drive using the Google Drive API v3. The script automatically handles both **OAuth 2.0 Desktop Flows** (ideal for personal accounts and script usage) and **Service Account Keys** (ideal for server-to-server automated jobs).

---

## 🛠️ Prerequisites

Before running the script, make sure you have:
1. **Python 3.10+** installed on your system.
2. A **Google Cloud Project** with the **Google Drive API** enabled.
3. Access credentials (`credentials.json`) configured. (See the [Credentials Setup](#🔑-credentials-setup) section below).

---

## 🚀 Setup Instructions

1. **Activate the Virtual Environment**:
   If you are running the script manually, make sure to use the virtual environment created in the project folder:
   ```bash
   # On macOS/Linux:
   source .venv/bin/activate

   # On Windows:
   .venv\Scripts\activate
   ```

2. **Install Dependencies**:
   If the dependencies are not already installed, run:
   ```bash
   pip install -r requirements.txt
   ```

---

## 🔑 Credentials Setup

You need a `credentials.json` file in the same directory as the script. You can authenticate in one of two ways:

### Option A: OAuth 2.0 Desktop Application (Recommended for personal Drive)
1. Go to the [Google Cloud Console](https://console.cloud.google.com/).
2. Select or create a project.
3. Go to **APIs & Services** > **Library** and search for **Google Drive API**, then click **Enable**.
4. Configure the **OAuth Consent Screen** (set User Type to **Internal** or **External** and add your email).
5. Go to **APIs & Services** > **Credentials**.
6. Click **Create Credentials** > **OAuth client ID**.
7. Choose **Desktop app** as the Application Type, name it, and click **Create**.
8. Download the JSON file, rename it to `credentials.json`, and place it in the project root.
9. *Note: The first time you run the script, a web browser tab will open asking you to authorize the app. Once authorized, a `token.json` file will be generated automatically so subsequent runs do not require browser interaction.*

### Option B: Service Account (Recommended for automated servers)
1. In the Google Cloud Console, go to **APIs & Services** > **Credentials**.
2. Click **Create Credentials** > **Service account**.
3. Fill in the details and click **Create and Continue**.
4. Once created, click on the service account email, go to the **Keys** tab, click **Add Key** > **Create new key**, select **JSON**, and download it.
5. Rename the downloaded key file to `credentials.json` (or any name you prefer) and place it in the project root.
6. **Important**: Since the service account has its own isolated Drive, you must share the target Drive Folder with the Service Account email address (e.g., `my-service-account@project-id.iam.gserviceaccount.com`) with "Editor" permission for uploads to succeed.

---

## 📖 Usage Examples

Always make sure your virtual environment is active before running the script.

### 1. Basic Upload
Uploads a file to the root of your Drive:
```bash
python upload.py /path/to/local/file.txt
```

### 2. Upload to a Specific Google Drive Folder
Uploads a file to a specific folder using its Folder ID (found in the folder's URL):
```bash
python upload.py /path/to/local/photo.jpg --folder-id "1abc123xyz_folder_id"
```

### 3. Upload with a Custom File Name
Rename the file in Google Drive during the upload:
```bash
python upload.py /path/to/local/document.pdf --name "Q3_Financials.pdf"
```

### 4. Specifying a Custom Credentials File Path
If you named your credentials key file something other than `credentials.json` (e.g., `service-key.json`):
```bash
python upload.py /path/to/local/data.csv --creds service-key.json
```

---

## 🔍 Script Arguments Reference

| Argument | Description | Default |
|---|---|---|
| `file_path` | **(Required)** Path to the local file to upload. | N/A |
| `--folder-id` | Optional ID of the destination folder on Google Drive. | Root of Drive |
| `--name` | Optional custom name for the uploaded file in Google Drive. | Local filename |
| `--creds` | Path to the credentials file. | `credentials.json` |
