import os
import pandas as pd
import json
from datetime import datetime, timedelta
import time
from pathlib import Path

# YouTube API imports
try:
    from googleapiclient.discovery import build
    from googleapiclient.http import MediaFileUpload
    from google_auth_oauthlib.flow import InstalledAppFlow
    from google.auth.transport.requests import Request
    import pickle
except ImportError:
    print("⚠️ YouTube API libraries not installed. Run: pip install google-api-python-client google-auth-oauthlib google-auth-httplib2")

# Configuration
EXCEL_FILE = "/Users/geethprasanna/Desktop/Projects/Videos/youtube_shorts_content_detailed.xlsx"
VIDEOS_FOLDER = "/Users/geethprasanna/Desktop/Projects/Videos/files"
UPLOAD_LOG_FILE = "/Users/geethprasanna/Desktop/Projects/Videos/upload_log.json"
CREDENTIALS_FILE = "/Users/geethprasanna/Desktop/Projects/Videos/credentials.json"
ACCOUNTS_CONFIG_FILE = "/Users/geethprasanna/Desktop/Projects/Videos/accounts_config.json"

# YouTube API scopes
YOUTUBE_SCOPES = ["https://www.googleapis.com/auth/youtube.upload",
                  "https://www.googleapis.com/auth/youtube.force-ssl"]

# Upload settings
VIDEOS_PER_DAY = 2
PRIVACY_STATUS = "private"  # Options: "public", "private", "unlisted"


class VideoUploadManager:
    def __init__(self):
        self.excel_data = None
        self.upload_log = self.load_upload_log()
        self.accounts_config = self.load_accounts_config()
        self.selected_youtube_channel = None
        self.selected_tiktok_account = None
        
    def load_accounts_config(self):
        """Load accounts configuration"""
        if os.path.exists(ACCOUNTS_CONFIG_FILE):
            with open(ACCOUNTS_CONFIG_FILE, 'r') as f:
                return json.load(f)
        return None
    
    def get_active_youtube_channel(self):
        """Get the active YouTube channel from config"""
        if self.accounts_config:
            for channel in self.accounts_config.get('youtube_channels', []):
                if channel.get('active', False):
                    return channel
        return None
    
    def get_active_tiktok_account(self):
        """Get the active TikTok account from config"""
        if self.accounts_config:
            for account in self.accounts_config.get('tiktok_accounts', []):
                if account.get('active', False):
                    return account
        return None
    
    def list_youtube_channels(self, youtube):
        """List all YouTube channels for the authenticated account"""
        try:
            # Get all channels including brand accounts
            request = youtube.channels().list(
                part="snippet,contentDetails,brandingSettings",
                mine=True,
                maxResults=50
            )
            response = request.execute()
            
            channels = []
            for item in response.get('items', []):
                channel_info = {
                    'id': item['id'],
                    'title': item['snippet']['title'],
                    'description': item['snippet']['description'][:100] if item['snippet']['description'] else '',
                    'custom_url': item['snippet'].get('customUrl', 'N/A')
                }
                channels.append(channel_info)
                print(f"  DEBUG: Found channel - {channel_info['title']} (Custom URL: {channel_info['custom_url']})")
            
            return channels
        except Exception as e:
            print(f"⚠️ Error listing channels: {e}")
            import traceback
            traceback.print_exc()
            return []
    
    def select_youtube_channel(self, youtube):
        """Let user select which YouTube channel to upload to"""
        print("\n" + "="*60)
        print("📺 SELECT YOUTUBE CHANNEL")
        print("="*60)
        
        # Check if we have a saved channel ID in config
        active_channel = self.get_active_youtube_channel()
        if active_channel and active_channel.get('channel_id'):
            saved_id = active_channel['channel_id']
            saved_name = active_channel.get('name', 'Unknown')
            saved_handle = active_channel.get('handle', 'N/A')
            
            print(f"\n✅ Found saved channel in config:")
            print(f"   Name: {saved_name}")
            print(f"   Handle: {saved_handle}")
            print(f"   ID: {saved_id}")
            
            use_saved = input(f"\n👉 Use this channel? (yes/no): ").strip().lower()
            if use_saved == 'yes':
                print(f"\n✅ Using saved channel: {saved_name}")
                return saved_id
        
        channels = self.list_youtube_channels(youtube)
        
        if not channels:
            print("⚠️ No YouTube channels found for this account")
            print("\n💡 You can manually enter a channel ID if you know it")
        
        if channels:
            print(f"\n📋 Found {len(channels)} channel(s):\n")
            for idx, channel in enumerate(channels, 1):
                print(f"{idx}. {channel['title']}")
                if channel['custom_url'] != 'N/A':
                    print(f"   Handle: {channel['custom_url']}")
                if channel['description']:
                    print(f"   {channel['description'][:80]}...")
                print()
        
        # Add option to manually enter channel ID
        print(f"\n{'='*60}")
        print("📝 OPTIONS:")
        if channels:
            print(f"   1-{len(channels)}: Select a channel from the list")
        print("   manual: Enter a channel ID manually")
        print("   cancel: Cancel upload")
        print(f"{'='*60}\n")
        
        while True:
            try:
                choice = input("👉 Your choice: ").strip().lower()
                
                if choice == 'cancel':
                    print("\n❌ Upload cancelled")
                    return None
                
                if choice == 'manual':
                    print("\n📝 Enter channel ID (or username/handle):")
                    print("   Examples:")
                    print("   - Channel ID: UCCVbAuVaCQC9aLC2LdIoMyA")
                    print("   - Username: @urban.legends85")
                    manual_id = input("\n👉 Channel ID/Username: ").strip()
                    
                    if not manual_id:
                        print("❌ No ID entered")
                        continue
                    
                    # If it's a username (starts with @), try to get the channel ID
                    if manual_id.startswith('@'):
                        print(f"\n🔍 Looking up channel for {manual_id}...")
                        try:
                            request = youtube.channels().list(
                                part='snippet',
                                forUsername=manual_id[1:]  # Remove @
                            )
                            response = request.execute()
                            if response.get('items'):
                                manual_id = response['items'][0]['id']
                                print(f"✅ Found channel ID: {manual_id}")
                            else:
                                print(f"⚠️ Channel not found, will try using handle as-is")
                        except Exception as e:
                            print(f"⚠️ Could not lookup channel: {e}")
                            print("Will try using the ID as-is")
                    
                    confirm = input(f"\n✅ Use channel ID '{manual_id}'? (yes/no): ").strip().lower()
                    if confirm == 'yes':
                        print(f"\n✅ Selected channel ID: {manual_id}")
                        return manual_id
                    else:
                        continue
                
                # Try to parse as channel number
                if channels:
                    try:
                        channel_idx = int(choice) - 1
                        if 0 <= channel_idx < len(channels):
                            selected = channels[channel_idx]
                            print(f"\n✅ Selected: {selected['title']}")
                            return selected['id']
                        else:
                            print(f"❌ Please enter a number between 1 and {len(channels)}")
                    except ValueError:
                        print("❌ Invalid choice. Enter a number, 'manual', or 'cancel'")
                else:
                    print("❌ Invalid choice. Enter 'manual' or 'cancel'")
                    
            except KeyboardInterrupt:
                print("\n\n❌ Selection cancelled")
                return None
        
    def load_upload_log(self):
        """Load or create upload log"""
        if os.path.exists(UPLOAD_LOG_FILE):
            with open(UPLOAD_LOG_FILE, 'r') as f:
                return json.load(f)
        return {
            'youtube': [],
            'tiktok': [],
            'last_upload_date': None,
            'uploads_today': 0
        }
    
    def save_upload_log(self):
        """Save upload log to file"""
        with open(UPLOAD_LOG_FILE, 'w') as f:
            json.dump(self.upload_log, f, indent=2)
    
    def load_excel_data(self):
        """Load video metadata from Excel"""
        print("📊 Loading video data from Excel...")
        self.excel_data = pd.read_excel(EXCEL_FILE)
        print(f"✅ Loaded {len(self.excel_data)} videos from Excel")
        return self.excel_data
    
    def get_video_details(self, video_filename):
        """Get video details from Excel by filename"""
        if self.excel_data is None:
            self.load_excel_data()
        
        # Find the video in Excel data
        video_row = self.excel_data[self.excel_data['Video File'] == video_filename]
        
        if video_row.empty:
            print(f"⚠️ Video '{video_filename}' not found in Excel")
            return None
        
        return video_row.iloc[0].to_dict()
    
    def is_video_uploaded(self, video_filename, platform):
        """Check if video is already uploaded"""
        return video_filename in self.upload_log.get(platform, [])
    
    def can_upload_today(self):
        """Check if we can upload more videos today"""
        today = datetime.now().strftime('%Y-%m-%d')
        
        if self.upload_log['last_upload_date'] != today:
            # New day, reset counter
            self.upload_log['last_upload_date'] = today
            self.upload_log['uploads_today'] = 0
            self.save_upload_log()
        
        return self.upload_log['uploads_today'] < VIDEOS_PER_DAY
    
    def get_pending_videos(self, limit=None):
        """Get list of videos not yet uploaded"""
        if self.excel_data is None:
            self.load_excel_data()
        
        pending = []
        for idx, row in self.excel_data.iterrows():
            video_file = row['Video File']
            if not self.is_video_uploaded(video_file, 'youtube') or not self.is_video_uploaded(video_file, 'tiktok'):
                pending.append(video_file)
                if limit and len(pending) >= limit:
                    break
        
        return pending
    
    def authenticate_youtube(self):
        """Authenticate with YouTube API"""
        creds = None
        token_file = 'youtube_token.pickle'
        
        # Load saved credentials
        if os.path.exists(token_file):
            with open(token_file, 'rb') as token:
                creds = pickle.load(token)
        
        # If no valid credentials, authenticate
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())
            else:
                if not os.path.exists(CREDENTIALS_FILE):
                    print("❌ YouTube credentials.json file not found!")
                    print("📖 Please follow the setup instructions to get credentials")
                    return None
                
                flow = InstalledAppFlow.from_client_secrets_file(
                    CREDENTIALS_FILE, YOUTUBE_SCOPES)
                creds = flow.run_local_server(port=0)
            
            # Save credentials
            with open(token_file, 'wb') as token:
                pickle.dump(creds, token)
        
        return build('youtube', 'v3', credentials=creds)
    
    def upload_to_youtube(self, video_file, test_mode=True):
        """Upload video to YouTube"""
        print(f"\n{'='*60}")
        print(f"📤 Uploading to YouTube: {video_file}")
        print(f"{'='*60}")
        
        # Get video details from Excel
        details = self.get_video_details(video_file)
        if not details:
            print("❌ Cannot upload - video details not found")
            return False
        
        video_path = os.path.join(VIDEOS_FOLDER, video_file)
        if not os.path.exists(video_path):
            print(f"❌ Video file not found: {video_path}")
            return False
        
        try:
            # Authenticate
            youtube = self.authenticate_youtube()
            if not youtube:
                return False
            
            # Select channel (first time or if not already selected)
            if not self.selected_youtube_channel:
                self.selected_youtube_channel = self.select_youtube_channel(youtube)
                if not self.selected_youtube_channel:
                    print("❌ No channel selected, upload cancelled")
                    return False
            
            # Show active channel info
            active_channel = self.get_active_youtube_channel()
            if active_channel:
                print(f"📺 Target channel: {active_channel.get('name', 'Selected Channel')}")
            
            # Prepare video metadata
            title = details['Title'][:100]  # YouTube title max 100 chars
            description = details['Description'][:5000]  # YouTube description max 5000 chars
            tags = details['Hashtags'].replace('#', '').split()[:500]  # Max 500 tags
            
            # Video upload body
            body = {
                'snippet': {
                    'title': title,
                    'description': description,
                    'tags': tags,
                    'categoryId': '22'  # People & Blogs category
                },
                'status': {
                    'privacyStatus': PRIVACY_STATUS,
                    'madeForKids': False,
                    'selfDeclaredMadeForKids': False
                }
            }
            
            print(f"📝 Title: {title}")
            print(f"🔒 Privacy: {PRIVACY_STATUS}")
            print(f"📊 Tags: {len(tags)} tags")
            
            if test_mode:
                print("\n⚠️ TEST MODE - Not actually uploading")
                print("✅ Would upload with these details:")
                print(f"   Video: {video_file}")
                print(f"   Title: {title[:80]}...")
                print(f"   Privacy: {PRIVACY_STATUS}")
                return True
            
            # Upload video
            print("⏳ Uploading video... (this may take a while)")
            media = MediaFileUpload(video_path, chunksize=-1, resumable=True)
            
            request = youtube.videos().insert(
                part=','.join(body.keys()),
                body=body,
                media_body=media
            )
            
            response = None
            while response is None:
                status, response = request.next_chunk()
                if status:
                    print(f"⏳ Upload progress: {int(status.progress() * 100)}%")
            
            video_id = response['id']
            print(f"✅ Video uploaded successfully!")
            print(f"🔗 Video ID: {video_id}")
            print(f"🔗 URL: https://www.youtube.com/watch?v={video_id}")
            
            # Log the upload
            if video_file not in self.upload_log['youtube']:
                self.upload_log['youtube'].append({
                    'filename': video_file,
                    'video_id': video_id,
                    'upload_date': datetime.now().isoformat(),
                    'title': title,
                    'channel_id': self.selected_youtube_channel
                })
                self.upload_log['uploads_today'] += 1
                self.save_upload_log()
            
            return True
            
        except Exception as e:
            print(f"❌ Error uploading to YouTube: {e}")
            return False
    
    def upload_to_tiktok(self, video_file, test_mode=True):
        """Upload video to TikTok"""
        print(f"\n{'='*60}")
        print(f"📤 Uploading to TikTok: {video_file}")
        print(f"{'='*60}")
        
        # Get video details from Excel
        details = self.get_video_details(video_file)
        if not details:
            print("❌ Cannot upload - video details not found")
            return False
        
        video_path = os.path.join(VIDEOS_FOLDER, video_file)
        if not os.path.exists(video_path):
            print(f"❌ Video file not found: {video_path}")
            return False
        
        # Extract relevant info for TikTok
        title = details['Title'][:150]  # TikTok caption max ~150 chars
        hashtags = details['Hashtags']
        
        print(f"📝 Caption: {title}")
        print(f"#️⃣ Hashtags: {hashtags}")
        
        if test_mode:
            print("\n⚠️ TEST MODE - Not actually uploading")
            print("✅ Would upload with these details:")
            print(f"   Video: {video_file}")
            print(f"   Caption: {title}")
            print(f"   Privacy: Draft (not published)")
            return True
        
        # TODO: Implement TikTok API upload
        # TikTok API requires OAuth and specific setup
        print("⚠️ TikTok upload not yet implemented")
        print("📖 TikTok API integration coming soon")
        
        return False
    
    def upload_daily_videos(self, test_mode=True):
        """Upload videos for today (2 videos)"""
        print("\n" + "="*60)
        print("🚀 DAILY VIDEO UPLOAD PROCESS")
        print("="*60)
        print(f"📅 Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"🎯 Target: {VIDEOS_PER_DAY} videos per day")
        print(f"🔒 Privacy: {PRIVACY_STATUS}")
        print(f"🧪 Test Mode: {'ON' if test_mode else 'OFF'}")
        print("="*60)
        
        # Check if we can upload today
        if not self.can_upload_today():
            print(f"\n⚠️ Already uploaded {VIDEOS_PER_DAY} videos today!")
            print(f"📅 Next upload available: tomorrow")
            return
        
        # Get pending videos
        remaining = VIDEOS_PER_DAY - self.upload_log['uploads_today']
        pending_videos = self.get_pending_videos(limit=remaining)
        
        if not pending_videos:
            print("\n✅ All videos have been uploaded!")
            return
        
        print(f"\n📊 Status:")
        print(f"   Total videos: {len(self.excel_data)}")
        print(f"   Already uploaded: {len(self.upload_log['youtube'])}")
        print(f"   Remaining: {len(self.get_pending_videos())}")
        print(f"   Uploading today: {len(pending_videos)}")
        
        # Upload videos
        success_count = 0
        for video_file in pending_videos[:remaining]:
            print(f"\n{'='*60}")
            print(f"📹 Processing: {video_file}")
            print(f"{'='*60}")
            
            # Upload to YouTube
            if not self.is_video_uploaded(video_file, 'youtube'):
                if self.upload_to_youtube(video_file, test_mode):
                    success_count += 1
                    time.sleep(2)  # Small delay between uploads
            
            # Upload to TikTok
            if not self.is_video_uploaded(video_file, 'tiktok'):
                if self.upload_to_tiktok(video_file, test_mode):
                    time.sleep(2)
        
        print(f"\n{'='*60}")
        print("✅ UPLOAD SESSION COMPLETE")
        print(f"{'='*60}")
        print(f"✅ Successfully processed: {success_count} videos")
        print(f"📊 Uploads today: {self.upload_log['uploads_today']}/{VIDEOS_PER_DAY}")
        print(f"📊 Total uploaded: {len(self.upload_log['youtube'])} videos")
        print(f"📊 Remaining: {len(self.get_pending_videos())} videos")


def main():
    print("\n" + "="*60)
    print("🎬 VIDEO UPLOAD MANAGER")
    print("="*60)
    
    manager = VideoUploadManager()
    
    # Menu
    print("\n📋 Options:")
    print("1. Upload today's videos (TEST MODE)")
    print("2. Upload today's videos (LIVE MODE)")
    print("3. View upload statistics")
    print("4. Check YouTube authentication")
    print("5. Exit")
    
    choice = input("\n👉 Enter your choice (1-5): ").strip()
    
    if choice == '1':
        manager.upload_daily_videos(test_mode=True)
    elif choice == '2':
        confirm = input("\n⚠️ This will upload videos to YouTube/TikTok. Continue? (yes/no): ")
        if confirm.lower() == 'yes':
            manager.upload_daily_videos(test_mode=False)
        else:
            print("❌ Upload cancelled")
    elif choice == '3':
        manager.load_excel_data()
        print(f"\n📊 Upload Statistics:")
        print(f"   Total videos: {len(manager.excel_data)}")
        print(f"   Uploaded to YouTube: {len(manager.upload_log['youtube'])}")
        print(f"   Uploaded to TikTok: {len(manager.upload_log['tiktok'])}")
        print(f"   Remaining: {len(manager.get_pending_videos())}")
        print(f"   Uploads today: {manager.upload_log['uploads_today']}/{VIDEOS_PER_DAY}")
        print(f"   Last upload: {manager.upload_log['last_upload_date']}")
    elif choice == '4':
        print("\n🔐 Testing YouTube authentication...")
        youtube = manager.authenticate_youtube()
        if youtube:
            print("✅ YouTube authentication successful!")
        else:
            print("❌ YouTube authentication failed")
    elif choice == '5':
        print("\n👋 Goodbye!")
    else:
        print("\n❌ Invalid choice")


if __name__ == "__main__":
    main()
