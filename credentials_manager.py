"""
Credential Management Module
Handles loading sensitive credentials from .env file and creating necessary config files
"""
import os
import json
from pathlib import Path

# Try to import python-dotenv, provide helpful message if not installed
try:
    from dotenv import load_dotenv
    # Load environment variables from .env file
    load_dotenv()
except ImportError:
    print("⚠️  python-dotenv not installed. Run: pip install python-dotenv")
    print("⚠️  Falling back to system environment variables only")


def get_youtube_credentials():
    """
    Get YouTube credentials from environment variables
    Returns a dictionary in the format expected by Google OAuth
    """
    client_id = os.getenv('YOUTUBE_CLIENT_ID')
    client_secret = os.getenv('YOUTUBE_CLIENT_SECRET')
    project_id = os.getenv('YOUTUBE_PROJECT_ID', 'youtube-uploader')
    
    if not client_id or not client_secret:
        raise ValueError(
            "❌ Missing YouTube credentials!\n"
            "   Please set YOUTUBE_CLIENT_ID and YOUTUBE_CLIENT_SECRET in your .env file"
        )
    
    return {
        "installed": {
            "client_id": client_id,
            "project_id": project_id,
            "auth_uri": "https://accounts.google.com/o/oauth2/auth",
            "token_uri": "https://oauth2.googleapis.com/token",
            "auth_provider_x509_cert_url": "https://www.googleapis.com/oauth2/v1/certs",
            "client_secret": client_secret,
            "redirect_uris": ["http://localhost"]
        }
    }


def get_tiktok_credentials():
    """
    Get TikTok credentials from environment variables
    Returns a dictionary with TikTok API configuration
    """
    client_key = os.getenv('TIKTOK_CLIENT_KEY')
    client_secret = os.getenv('TIKTOK_CLIENT_SECRET')
    redirect_uri = os.getenv('TIKTOK_REDIRECT_URI', 'http://localhost:8000/callback')
    
    if not client_key or not client_secret:
        raise ValueError(
            "❌ Missing TikTok credentials!\n"
            "   Please set TIKTOK_CLIENT_KEY and TIKTOK_CLIENT_SECRET in your .env file"
        )
    
    return {
        "client_key": client_key,
        "client_secret": client_secret,
        "redirect_uri": redirect_uri,
        "notes": {
            "how_to_get": "Get these from https://developers.tiktok.com/apps after creating your app",
            "privacy_default": "private",
            "max_duration_seconds": 60,
            "supported_formats": ["mp4", "mov", "webm"]
        }
    }


def create_credentials_json(output_path='credentials.json'):
    """
    Create credentials.json file from environment variables
    This is for backward compatibility with existing YouTube API code
    """
    try:
        credentials = get_youtube_credentials()
        
        with open(output_path, 'w') as f:
            json.dump(credentials, f, indent=2)
        
        print(f"✅ Created {output_path} from .env file")
        return output_path
    except ValueError as e:
        print(f"❌ Failed to create credentials.json: {e}")
        return None


def create_tiktok_config_json(output_path='tiktok_config.json'):
    """
    Create tiktok_config.json file from environment variables
    """
    try:
        config = get_tiktok_credentials()
        
        with open(output_path, 'w') as f:
            json.dump(config, f, indent=2)
        
        print(f"✅ Created {output_path} from .env file")
        return output_path
    except ValueError as e:
        print(f"❌ Failed to create tiktok_config.json: {e}")
        return None


def ensure_credentials_exist():
    """
    Ensure all credential files exist, create them from .env if they don't
    Returns True if successful, False otherwise
    """
    success = True
    
    # Check and create credentials.json for YouTube
    if not os.path.exists('credentials.json'):
        print("📝 credentials.json not found, creating from .env...")
        if not create_credentials_json():
            success = False
    else:
        print("✅ credentials.json already exists")
    
    # Check and create tiktok_config.json
    if not os.path.exists('tiktok_config.json'):
        print("📝 tiktok_config.json not found, creating from .env...")
        if not create_tiktok_config_json():
            success = False
    else:
        print("✅ tiktok_config.json already exists")
    
    return success


def check_env_file():
    """
    Check if .env file exists and has required variables
    """
    if not os.path.exists('.env'):
        print("❌ .env file not found!")
        print("📖 Please create a .env file based on .env.example")
        return False
    
    # Check for required variables
    required_vars = ['YOUTUBE_CLIENT_ID', 'YOUTUBE_CLIENT_SECRET']
    missing = []
    
    for var in required_vars:
        if not os.getenv(var):
            missing.append(var)
    
    if missing:
        print(f"❌ Missing required environment variables: {', '.join(missing)}")
        print("📖 Please add them to your .env file")
        return False
    
    print("✅ .env file is configured correctly")
    return True


if __name__ == "__main__":
    """
    Run this script to generate credential files from .env
    """
    print("🔐 Credential Manager")
    print("=" * 50)
    
    if check_env_file():
        print("\n📝 Generating credential files from .env...")
        ensure_credentials_exist()
        print("\n✅ Done! Your credential files are ready to use.")
        print("\n⚠️  Remember: Never commit .env, credentials.json, or tiktok_config.json to git!")
    else:
        print("\n❌ Setup incomplete. Please configure your .env file first.")
