"""
Quick script to check all available YouTube channels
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
    if os.path.exists('youtube_token.pickle'):
        with open('youtube_token.pickle', 'rb') as token:
            creds = pickle.load(token)
    
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(
                'credentials.json', SCOPES)
            creds = flow.run_local_server(port=0)
        
        with open('youtube_token.pickle', 'wb') as token:
            pickle.dump(creds, token)
    
    return build('youtube', 'v3', credentials=creds)

def check_channels():
    """Check all available channels"""
    print("\n" + "="*60)
    print("🔍 CHECKING YOUTUBE CHANNELS")
    print("="*60)
    
    youtube = authenticate()
    
    # Try different methods to find channels
    print("\n📋 Method 1: channels().list() with 'mine'")
    try:
        request = youtube.channels().list(
            part='snippet,contentDetails,statistics,brandingSettings',
            mine=True,
            maxResults=50
        )
        response = request.execute()
        
        print(f"Found {len(response.get('items', []))} channel(s):")
        for item in response.get('items', []):
            snippet = item['snippet']
            branding = item.get('brandingSettings', {})
            channel = branding.get('channel', {})
            
            print(f"\n  📺 {snippet['title']}")
            print(f"     ID: {item['id']}")
            print(f"     Custom URL: {snippet.get('customUrl', 'N/A')}")
            print(f"     Handle: {channel.get('unsubscribedTrailer', 'N/A')}")
            print(f"     Description: {snippet['description'][:100] if snippet['description'] else 'N/A'}")
    except Exception as e:
        print(f"❌ Error: {e}")
    
    # Try managedByMe parameter
    print("\n📋 Method 2: channels().list() with 'managedByMe'")
    try:
        request = youtube.channels().list(
            part='snippet,contentDetails,statistics,brandingSettings',
            managedByMe=True,
            maxResults=50
        )
        response = request.execute()
        
        print(f"Found {len(response.get('items', []))} channel(s):")
        for item in response.get('items', []):
            snippet = item['snippet']
            print(f"\n  📺 {snippet['title']}")
            print(f"     ID: {item['id']}")
            print(f"     Custom URL: {snippet.get('customUrl', 'N/A')}")
    except Exception as e:
        print(f"❌ Error: {e}")
    
    # Check channel sections
    print("\n📋 Method 3: Check all accessible channels via channelSections")
    try:
        request = youtube.channelSections().list(
            part='snippet',
            mine=True
        )
        response = request.execute()
        
        if response.get('items'):
            print(f"Found {len(response.get('items', []))} channel section(s)")
            channel_ids = set()
            for item in response.get('items', []):
                channel_id = item['snippet'].get('channelId')
                if channel_id:
                    channel_ids.add(channel_id)
            
            print(f"Unique channel IDs: {channel_ids}")
        else:
            print("No channel sections found")
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    check_channels()
