# 🎯 Managing Multiple YouTube Channels & TikTok Accounts

## 📋 Your Setup

**Email:** kunkumagp@gmail.com

You have:
- ✅ Multiple YouTube channels under this account
- ✅ Two TikTok accounts

---

## 🔧 How It Works

### **YouTube - Multiple Channels:**

When you run the uploader for the first time:
1. 🔐 You'll authenticate with **kunkumagp@gmail.com**
2. 📺 The system will list **all your YouTube channels**
3. 👆 You **select which channel** to upload to
4. ✅ All subsequent uploads go to that channel
5. 🔄 To switch channels, delete `youtube_token.pickle` and re-authenticate

### **TikTok - Multiple Accounts:**

For TikTok with 2 accounts:
1. 🔐 Each account needs **separate authentication**
2. 📝 You'll need to specify which account in the config
3. 🔄 To switch accounts, update the config file

---

## 📝 Setup Your Accounts

### Step 1: Edit `accounts_config.json`

Open the file and fill in your actual channel/account names:

```json
{
  "email": "kunkumagp@gmail.com",
  "youtube_channels": [
    {
      "id": 1,
      "name": "My Main Channel",
      "description": "Kids toys and family content",
      "active": true
    },
    {
      "id": 2,
      "name": "My Second Channel",
      "description": "Makeup and beauty content",
      "active": false
    }
  ],
  "tiktok_accounts": [
    {
      "id": 1,
      "username": "@myaccount1",
      "description": "Main TikTok account",
      "active": true
    },
    {
      "id": 2,
      "username": "@myaccount2",
      "description": "Secondary TikTok account",
      "active": false
    }
  ],
  "upload_settings": {
    "videos_per_day": 2,
    "privacy_youtube": "private",
    "privacy_tiktok": "private"
  }
}
```

**What `"active": true` means:**
- For **documentation only** - marks which account you're currently using
- You'll still select the channel when authenticating

---

## 🎬 First Upload - Channel Selection

When you run the uploader:

```bash
./run_uploader.sh
```

You'll see:

```
📺 SELECT YOUTUBE CHANNEL
============================================================

📋 Available channels:

1. My Main Channel
   Kids toys and family content...

2. My Second Channel
   Makeup and beauty content...

3. Another Channel
   Description...

👉 Select channel (1-3): _
```

**Just enter the number** of the channel you want to use!

---

## 🔄 Switching Between Channels

### **To Upload to a Different YouTube Channel:**

1. **Delete the token:**
   ```bash
   rm youtube_token.pickle
   ```

2. **Run uploader again:**
   ```bash
   ./run_uploader.sh
   ```

3. **Select different channel** when prompted

### **To Upload to a Different TikTok Account:**

1. **Update `accounts_config.json`:**
   - Set current account `"active": false`
   - Set new account `"active": true`

2. **Delete TikTok token** (when implemented):
   ```bash
   rm tiktok_token.pickle
   ```

3. **Re-authenticate** with the other account

---

## 📊 Organizing Content by Channel

### **Strategy 1: Separate by Category**

Upload different video types to different channels:

**Channel 1: Kids & Family**
- Kids Toys videos (201-300)
- Family-friendly content
- Educational videos

**Channel 2: Beauty & Lifestyle**
- Makeup videos (1201-1300)
- Beauty tutorials
- Lifestyle content

**Channel 3: Satisfying & DIY**
- Satisfying videos (701-800)
- Wood Works videos (401-500)
- DIY content

### **Strategy 2: Use Upload Log**

The system tracks uploads per channel:

```json
{
  "youtube": [
    {
      "filename": "Kids Toys (201).mp4",
      "video_id": "abc123",
      "channel_id": "UC_channel1",
      "upload_date": "2025-12-29"
    }
  ]
}
```

You can see which videos went to which channel!

---

## 🎯 Recommended Workflow

### **Option A: One Channel at a Time**

1. **Week 1-2:** Upload to Channel 1
   - Authenticate with Channel 1
   - Upload 2 videos/day
   - Build up content on that channel

2. **Week 3-4:** Switch to Channel 2
   - Delete token, re-authenticate
   - Upload 2 videos/day
   - Build up content on second channel

3. **Alternate** as needed

### **Option B: Content-Based Distribution**

1. **Filter videos by category** in Excel
2. **Upload Kids Toys** → Channel 1
3. **Switch**, Upload Makeup → Channel 2
4. **Switch**, Upload Satisfying → Channel 3

### **Option C: Multiple Upload Scripts**

Create separate folders for each channel:
- `Videos_Channel1/`
- `Videos_Channel2/`
- Each with its own credentials and token

---

## 🔧 Advanced: Separate Upload Scripts

If you want to upload to multiple channels **simultaneously**, I can create:

1. **Separate scripts** for each channel
2. **Separate credentials** for each
3. **Different video folders** for each
4. **Automated scheduling** per channel

Would you like me to set this up?

---

## 📝 Tracking Uploads

The `upload_log.json` now includes channel information:

```json
{
  "youtube": [
    {
      "filename": "Video 001.mp4",
      "video_id": "abc123xyz",
      "title": "Amazing Video",
      "channel_id": "UCxxxxxxxxx",
      "upload_date": "2025-12-29T10:30:00"
    }
  ]
}
```

You can always see:
- ✅ Which video was uploaded
- ✅ To which channel
- ✅ When it was uploaded
- ✅ The video ID and title

---

## 💡 Best Practices

### **For YouTube:**
1. ✅ Use descriptive channel names in config
2. ✅ Track which videos go to which channel
3. ✅ Keep separate playlists per channel
4. ✅ Switch channels when you want to change target

### **For TikTok:**
1. ✅ Use different content themes per account
2. ✅ Maintain consistent posting schedule per account
3. ✅ Track engagement separately
4. ✅ Consider different hashtag strategies

### **For Both:**
1. ✅ Start with TEST MODE on each channel
2. ✅ Verify uploads before going LIVE
3. ✅ Keep backup of upload logs
4. ✅ Document your strategy in config file

---

## 🚀 Ready to Upload?

1. **Edit** `accounts_config.json` with your actual channel/account names
2. **Run** `./run_uploader.sh`
3. **Select** your channel when prompted
4. **Start uploading!**

The system will remember your selection for future uploads!

---

## ❓ FAQ

**Q: Can I upload to multiple channels at once?**
A: Not with one script. But I can create separate scripts for simultaneous uploads.

**Q: How do I know which channel I'm currently using?**
A: Check the config file, or the system shows it during upload.

**Q: Can I change channels mid-upload?**
A: Finish current uploads, then delete token and re-authenticate.

**Q: What about TikTok multiple accounts?**
A: Similar process - need separate OAuth tokens per account.

**Q: Will the same video go to all channels?**
A: No - each upload is tracked. Won't duplicate unless you switch and re-upload.

---

Need help setting up? Let me know which channels you want to configure!
