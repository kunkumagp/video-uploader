# Environment Variables Setup Guide

This project now uses a `.env` file to store sensitive credentials securely. This prevents accidentally committing API keys and secrets to version control.

## 🔐 Why Use .env Files?

- **Security**: Keeps sensitive data out of your code and git history
- **Flexibility**: Easy to switch between different credentials (dev/prod)
- **Best Practice**: Industry standard for managing secrets

## 📋 Setup Instructions

### 1. Install python-dotenv

First, install the required package:

```bash
pip install python-dotenv
```

Or if you have a requirements file:

```bash
pip install -r upload_requirements.txt
```

### 2. Create Your .env File

Copy the example file and fill in your credentials:

```bash
cp .env.example .env
```

### 3. Add Your Credentials

Edit the `.env` file and add your actual credentials:

```env
# YouTube API Credentials
YOUTUBE_CLIENT_ID=your_actual_client_id_here
YOUTUBE_CLIENT_SECRET=your_actual_client_secret_here
YOUTUBE_PROJECT_ID=your_project_id_here

# TikTok API Credentials
TIKTOK_CLIENT_KEY=your_tiktok_client_key_here
TIKTOK_CLIENT_SECRET=your_tiktok_client_secret_here
TIKTOK_REDIRECT_URI=http://localhost:8000/callback
```

### 4. Generate Credential Files

Run the credential manager to automatically generate the required JSON files:

```bash
python credentials_manager.py
```

This will create:
- `credentials.json` (for YouTube API)
- `tiktok_config.json` (for TikTok API)

## 🔍 Where to Get Credentials

### YouTube API Credentials
1. Go to [Google Cloud Console](https://console.cloud.google.com/apis/credentials)
2. Create a new OAuth 2.0 Client ID (or use existing)
3. Copy the `client_id`, `client_secret`, and `project_id`

### TikTok API Credentials
1. Go to [TikTok Developers](https://developers.tiktok.com/apps)
2. Create or select your app
3. Copy the `client_key` and `client_secret`

## ⚠️ Important Security Notes

### Files That Should NEVER Be Committed:

✅ **Safe to commit:**
- `.env.example` (template only)
- `tiktok_config_template.json` (template only)
- `credentials_manager.py` (code only)

❌ **NEVER commit these:**
- `.env` (contains real secrets)
- `credentials.json` (contains OAuth secrets)
- `tiktok_config.json` (contains API keys)
- `youtube_token.pickle` (contains access tokens)
- `accounts_config.json` (may contain sensitive data)

These files are already added to `.gitignore` to protect you.

## 🛠️ Using the Credential Manager

The `credentials_manager.py` module provides helper functions:

```python
from credentials_manager import ensure_credentials_exist, check_env_file

# Check if .env is configured
if check_env_file():
    # Generate credential files if needed
    ensure_credentials_exist()
```

## 🐛 Troubleshooting

### "python-dotenv not installed"
```bash
pip install python-dotenv
```

### "Missing YouTube credentials"
Make sure your `.env` file has:
- `YOUTUBE_CLIENT_ID`
- `YOUTUBE_CLIENT_SECRET`

### "credentials.json not found"
Run the credential manager:
```bash
python credentials_manager.py
```

### Starting Fresh
If you need to regenerate credential files:
```bash
# Delete old credential files
rm credentials.json tiktok_config.json youtube_token.pickle

# Regenerate from .env
python credentials_manager.py
```

## 🔄 Migration from Old Setup

If you were using `credentials.json` and `tiktok_config.json` directly:

1. **Extract credentials to .env**: Open your existing files and copy the values to `.env`
2. **Keep the JSON files temporarily**: They'll work alongside the .env setup
3. **Test everything works**: Run your uploader to verify
4. **Delete sensitive JSON files**: Once confirmed working, you can optionally remove them (they'll be regenerated from .env)

## 📝 Adding New Credentials

To add new API keys or secrets:

1. Add them to `.env`:
   ```env
   NEW_API_KEY=your_key_here
   ```

2. Add them to `.env.example` (with placeholder):
   ```env
   NEW_API_KEY=your_api_key_here
   ```

3. Update `credentials_manager.py` if needed to generate config files

## 🎯 Best Practices

1. **Never share your .env file** - Each developer should have their own
2. **Use different credentials for development and production**
3. **Rotate credentials regularly** - Just update .env and regenerate files
4. **Back up your .env securely** - Use password manager or secure vault
5. **Check .gitignore** - Ensure sensitive files are listed before committing

---

**Remember**: The `.env` file is like a password file. Treat it with the same security! 🔐
