"""
Script to find ALL YouTube channels accessible with your credentials
"""
import pickle
import os
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from google.auth.transport.requests import Request

SCOPES = [
    'https://www.googleapis.com/auth/youtube.upload',
    'https://www.googleapis.com/auth/youtube.force-ssl',
    'https://www.googleapis.com/auth/youtube.readonly'
]

def authenticate():
    """Authenticate with YouTube API"""
    creds = None
    
    # Remove old token to force fresh authentication
    if os.path.exists('youtube_token.pickle'):
        os.remove('youtube_token.pickle')
        print("🔄 Cleared old authentication\n")
    
    if os.path.exists('credentials.json'):
        flow = InstalledAppFlow.from_client_secrets_file(
            'credentials.json', SCOPES)
        creds = flow.run_local_server(port=0)
        
        with open('youtube_token.pickle', 'wb') as token:
            pickle.dump(creds, token)
    else:
        print("❌ credentials.json not found!")
        return None
    
    return build('youtube', 'v3', credentials=creds)

def find_all_channels():
    """Find ALL channels accessible to this account"""
    print("="*70)
    print("🔍 FINDING ALL YOUR YOUTUBE CHANNELS")
    print("="*70)
    print("\n⏳ Authenticating with YouTube...")
    print("👉 IMPORTANT: Log in with the Google account that owns your channel\n")
    
    youtube = authenticate()
    if not youtube:
        return
    
    print("\n" + "="*70)
    print("📺 CHECKING ALL ACCESSIBLE CHANNELS")
    print("="*70)
    
    # Method 1: My channels
    print("\n📋 Method 1: Channels owned by authenticated account")
    print("-"*70)
    try:
        request = youtube.channels().list(
            part='snippet,contentDetails,statistics,brandingSettings',
            mine=True,
            maxResults=50
        )
        response = request.execute()
        
        if response.get('items'):
            for idx, item in enumerate(response.get('items', []), 1):
                snippet = item['snippet']
                stats = item.get('statistics', {})
                branding = item.get('brandingSettings', {}).get('channel', {})
                
                print(f"\n✅ CHANNEL #{idx}")
                print(f"   📝 Name: {snippet['title']}")
                print(f"   🆔 Channel ID: {item['id']}")
                print(f"   🔗 Handle: {snippet.get('customUrl', 'Not set')}")
                print(f"   📊 Subscribers: {stats.get('subscriberCount', '0')}")
                print(f"   🎬 Videos: {stats.get('videoCount', '0')}")
                print(f"   📅 Created: {snippet.get('publishedAt', 'Unknown')[:10]}")
                if snippet.get('description'):
                    print(f"   📖 Description: {snippet['description'][:80]}...")
        else:
            print("   ⚠️ No channels found with 'mine' parameter")
    except Exception as e:
        print(f"   ❌ Error: {e}")
    
    # Method 2: Try to list brand accounts (if available)
    print("\n\n📋 Method 2: Checking for managed channels (brand accounts)")
    print("-"*70)
    try:
        # Try to get channel via different method
        request = youtube.channels().list(
            part='snippet,contentDetails,statistics',
            managedByMe=True,
            maxResults=50
        )
        response = request.execute()
        
        if response.get('items'):
            for idx, item in enumerate(response.get('items', []), 1):
                snippet = item['snippet']
                print(f"\n✅ MANAGED CHANNEL #{idx}")
                print(f"   📝 Name: {snippet['title']}")
                print(f"   🆔 Channel ID: {item['id']}")
                print(f"   🔗 Handle: {snippet.get('customUrl', 'Not set')}")
        else:
            print("   ⚠️ No managed channels found")
    except Exception as e:
        print(f"   ℹ️ Managed channels not accessible: {str(e)[:100]}")
    
    # Method 3: Get email info
    print("\n\n📋 Method 3: Authenticated account information")
    print("-"*70)
    try:
        # Try to get account info
        import google.oauth2.credentials
        print("   ℹ️ You are authenticated with the Google account")
        print("   ℹ️ If you have multiple channels, only the DEFAULT channel is shown")
    except Exception as e:
        pass
    
    print("\n\n" + "="*70)
    print("💡 TROUBLESHOOTING GUIDE")
    print("="*70)
    print("""
If you can't see your target channel above:

1️⃣  VERIFY CHANNEL OWNERSHIP:
   • Go to: https://www.youtube.com/account_advanced
   • Check which Google account owns the channel
   • You might be using the wrong credentials.json

2️⃣  CHECK BRAND ACCOUNTS:
   • Go to: https://myaccount.google.com/brandaccounts
   • See all brand accounts linked to your email
   • The channel might be under a different brand account

3️⃣  SWITCH DEFAULT CHANNEL:
   • Go to: https://www.youtube.com/channel_switcher
   • Set your target channel as the DEFAULT channel
   • Re-run this script

4️⃣  USE CORRECT CREDENTIALS:
   • Your credentials.json must be from a Google Cloud project
   • That project must have the channel owner as a test user
   • Or the OAuth consent screen must be published

5️⃣  MANUAL CHANNEL ID:
   • Find your channel URL: youtube.com/@yourhandle
   • Click your channel name to see the full URL
   • Channel ID is in the URL: /channel/UC...
   • Or check: https://www.youtube.com/account_advanced
""")
    
    print("\n" + "="*70)
    print("📝 NEXT STEPS")
    print("="*70)
    print("""
After identifying your channel ID above:
1. Copy the Channel ID (starts with UC...)
2. Update accounts_config.json with the correct channel_id
3. Run the uploader again - it will use the saved channel ID
""")

if __name__ == "__main__":
    find_all_channels()
