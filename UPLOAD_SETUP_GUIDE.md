# 🎬 Video Upload System Setup Guide

## 📋 Overview
This system automatically uploads 2 videos per day to YouTube and TikTok using the metadata from your Excel file.

## 🚀 Features
- ✅ Uploads 2 videos per day (configurable)
- ✅ Reads title, description, hashtags from Excel
- ✅ Uploads as PRIVATE (not published) for testing
- ✅ Tracks which videos are uploaded
- ✅ Prevents duplicate uploads
- ✅ Test mode to verify before actual upload

---

## 🔧 Setup Instructions

### Step 1: Install Required Packages

```bash
cd /Users/geethprasanna/Desktop/Projects/Videos
source venv/bin/activate
pip install -r upload_requirements.txt
```

---

## 🔐 YouTube API Setup

### Step 1: Create Google Cloud Project

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Click "Select a project" → "NEW PROJECT"
3. Name it: "YouTube Video Uploader"
4. Click "CREATE"

### Step 2: Enable YouTube Data API

1. In the Cloud Console, go to "APIs & Services" → "Library"
2. Search for "YouTube Data API v3"
3. Click on it and click "ENABLE"

### Step 3: Create OAuth 2.0 Credentials

1. Go to "APIs & Services" → "Credentials"
2. Click "CREATE CREDENTIALS" → "OAuth client ID"
3. If prompted, configure OAuth consent screen:
   - User Type: **External**
   - App name: "YouTube Video Uploader"
   - User support email: Your email
   - Developer contact: Your email
   - Click "SAVE AND CONTINUE"
   - Scopes: Skip this (click "SAVE AND CONTINUE")
   - Test users: Add your Gmail address
   - Click "SAVE AND CONTINUE"
4. Back to Credentials → "CREATE CREDENTIALS" → "OAuth client ID"
5. Application type: **Desktop app**
6. Name: "Video Uploader Desktop"
7. Click "CREATE"
8. Click "DOWNLOAD JSON"
9. **Rename the downloaded file to `credentials.json`**
10. **Move it to:** `/Users/geethprasanna/Desktop/Projects/Videos/credentials.json`

### Step 4: Add Your Email as Test User

1. Go to "OAuth consent screen"
2. Under "Test users", click "ADD USERS"
3. Add your Gmail address
4. Click "SAVE"

---

## 🎵 TikTok API Setup

### Overview
TikTok's Content Posting API allows you to upload videos programmatically. However, it requires approval and has some restrictions.

### Step 1: Create TikTok Developer Account

1. Go to [TikTok for Developers](https://developers.tiktok.com/)
2. Click **"Login"** in the top right
3. Log in with your TikTok account (the one you want to upload to)
4. Complete the developer registration:
   - Accept Terms of Service
   - Verify your email
   - Complete your profile

### Step 2: Create an App

1. Go to [TikTok Developer Portal](https://developers.tiktok.com/apps)
2. Click **"+ Create App"**
3. Fill in the app details:
   - **App Name:** "YouTube Shorts Uploader" (or your choice)
   - **Company/Individual Name:** Your name
   - **App Category:** Content & Publishing
   - **App Description:** "Automated video content uploader for managing social media posts"
   - **App Website:** Your website (or use `http://localhost` for testing)
   - **Redirect URI:** `http://localhost:8000/callback`
   - **Terms of Service URL:** Your URL (or use `http://localhost` for testing)
   - **Privacy Policy URL:** Your URL (or use `http://localhost` for testing)
4. Click **"Submit"**

### Step 3: Request API Access

1. After creating your app, go to your app details
2. Click on **"Add Products"**
3. Select **"Content Posting API"**
4. You'll need to submit an application:
   - **Use Case:** Explain that you want to upload video content to TikTok
   - **Target Audience:** Who will use your app
   - **Expected Daily Active Users:** Start with a small number (100-1000)
   - **Integration Plan:** Describe your automated upload system
5. Submit and wait for approval (can take 1-7 days)

### Step 4: Get API Credentials

Once approved:

1. Go to your app in the developer portal
2. Navigate to **"Basic Information"**
3. You'll find:
   - **Client Key** (like an API key)
   - **Client Secret** (keep this private!)
4. Copy these values

### Step 5: Configure the Upload Script

Create a file called `tiktok_config.json` in your Videos folder:

```json
{
  "client_key": "YOUR_CLIENT_KEY_HERE",
  "client_secret": "YOUR_CLIENT_SECRET_HERE",
  "redirect_uri": "http://localhost:8000/callback"
}
```

**Replace:**
- `YOUR_CLIENT_KEY_HERE` with your actual Client Key
- `YOUR_CLIENT_SECRET_HERE` with your actual Client Secret

### Step 6: Understand TikTok Limitations

**Important Restrictions:**

1. **Video Requirements:**
   - Minimum duration: 3 seconds
   - Maximum duration: 60 seconds (for most accounts)
   - Maximum file size: 4GB
   - Supported formats: MP4, MOV, WEBM
   - Aspect ratio: 9:16 (vertical) recommended

2. **API Quotas:**
   - Limited number of posts per day (varies by account)
   - Rate limiting applies
   - Business accounts may have higher limits

3. **Privacy:**
   - Videos can be posted as:
     - **Public:** Everyone can see
     - **Private:** Only you can see (testing mode)
     - **Friends:** Only your TikTok friends

### Step 7: Authentication Flow

TikTok uses OAuth 2.0, which requires:

1. **First time:** User logs in through browser
2. **Grants permissions** to your app
3. **Gets access token** (valid for limited time)
4. **Refresh token** to get new access tokens

The script will handle this automatically once configured.

---

## 🔧 TikTok Implementation Notes

### Current Status
The TikTok upload functionality is prepared but requires:
1. ✅ Account approval from TikTok
2. ✅ API credentials (Client Key & Secret)
3. ✅ OAuth implementation (ready in code)

### Why TikTok API Access May Be Challenging

**TikTok is selective about API access:**
- Business accounts have better chances
- Need to demonstrate legitimate use case
- May require business documentation
- Approval not guaranteed

### Alternative: TikTok Business Account

If you have trouble with API access, consider:

1. **TikTok Business Account:**
   - More features and analytics
   - Better API access chances
   - Professional tools included

2. **TikTok Creative Tools:**
   - Official bulk upload tools
   - Scheduling features
   - Analytics dashboard

### When Your TikTok App is Approved

1. Update `tiktok_config.json` with your credentials
2. Run the uploader script
3. First time: Complete OAuth authentication
4. The script will then upload to both YouTube and TikTok

---

## 📖 How to Use

### First Time Setup

1. Make sure you completed YouTube API setup above
2. Install requirements:
   ```bash
   cd /Users/geethprasanna/Desktop/Projects/Videos
   source venv/bin/activate
   pip install -r upload_requirements.txt
   ```

### Test Mode (Recommended First)

```bash
cd /Users/geethprasanna/Desktop/Projects/Videos
source venv/bin/activate
python video_uploader.py
```

Choose option **1** to test without actually uploading.

### First Actual Upload

1. Run the uploader:
   ```bash
   python video_uploader.py
   ```
2. Choose option **4** to test authentication
3. A browser will open - sign in with your YouTube account
4. Grant permissions
5. Once authenticated, choose option **1** for TEST MODE first
6. Review the output
7. If everything looks good, run again and choose option **2** for LIVE MODE

---

## ⚙️ Configuration

Edit `video_uploader.py` to change settings:

```python
# Upload settings
VIDEOS_PER_DAY = 2  # Change this to upload more/less per day
PRIVACY_STATUS = "private"  # Options: "public", "private", "unlisted"
```

---

## 📊 Upload Schedule

The system will upload:
- **2 videos per day** (configurable)
- Videos are uploaded as **PRIVATE** (not published)
- You can manually publish them later from YouTube Studio

### To Run Daily

**Option 1: Manual**
Run the script each day:
```bash
python video_uploader.py
```

**Option 2: Automated (Mac)**
Create a cron job to run daily at 9 AM:
```bash
crontab -e
```

Add this line:
```
0 9 * * * cd /Users/geethprasanna/Desktop/Projects/Videos && source venv/bin/activate && python video_uploader.py --auto
```

---

## 📋 Upload Log

The system tracks uploads in `upload_log.json`:
- Which videos have been uploaded
- Upload dates
- Video IDs
- Daily upload count

---

## 🛠️ Troubleshooting

### "credentials.json not found"
- Download OAuth credentials from Google Cloud Console
- Rename to `credentials.json`
- Place in `/Users/geethprasanna/Desktop/Projects/Videos/`

### "Authentication failed"
- Delete `youtube_token.pickle`
- Run the uploader again
- Complete the authentication flow

### "Quota exceeded"
- YouTube has daily upload quotas
- Wait 24 hours and try again
- Or request quota increase from Google

### "Video not found in Excel"
- Make sure video analysis completed successfully
- Check that Excel file exists and has all videos

---

## 🔒 Privacy & Security

- Videos are uploaded as **PRIVATE** by default
- Only you can see them until you publish
- OAuth tokens are stored securely locally
- Never share your `credentials.json` or `youtube_token.pickle` files

---

## 📞 Support

If you encounter issues:
1. Check the error message
2. Verify your credentials.json is in the right location
3. Make sure YouTube Data API is enabled
4. Confirm your email is added as a test user

---

## 🎯 Next Steps

1. ✅ Complete YouTube API setup
2. ✅ Test with TEST MODE
3. ✅ Upload first batch with LIVE MODE
4. ✅ Review uploaded videos in YouTube Studio
5. ✅ Publish videos manually when satisfied
6. ✅ Set up daily automation if desired
7. ⏳ TikTok integration (coming soon)
