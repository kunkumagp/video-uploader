# 🎵 TikTok Setup Quick Reference

## 📋 Quick Steps

1. **Create Developer Account**
   - Go to: https://developers.tiktok.com/
   - Login with your TikTok account
   - Complete registration

2. **Create App**
   - Go to: https://developers.tiktok.com/apps
   - Click "Create App"
   - Fill in details (see below)

3. **Request Content Posting API**
   - Add "Content Posting API" product
   - Submit application with use case
   - Wait for approval (1-7 days)

4. **Get Credentials**
   - Copy Client Key
   - Copy Client Secret
   - Create `tiktok_config.json`

5. **Test Upload**
   - Run uploader script
   - Authenticate via browser
   - Start uploading!

---

## 🔑 App Details Template

Use these when creating your TikTok app:

**Basic Information:**
```
App Name: YouTube Shorts Auto Uploader
Company/Individual: [Your Name]
Category: Content & Publishing
Description: Automated video content management system for 
             uploading pre-created short-form videos to TikTok
```

**URLs (for testing):**
```
App Website: http://localhost
Redirect URI: http://localhost:8000/callback
Terms of Service: http://localhost
Privacy Policy: http://localhost
```

**Use Case Description (for API request):**
```
I am creating an automated content management system to upload 
short-form video content to TikTok. The system manages a library 
of 600+ pre-created videos across different categories (Kids Toys, 
Makeup, Satisfying content, Wood Works, etc.).

The automation will:
- Upload 2 videos per day on a scheduled basis
- Use pre-generated titles, descriptions, and hashtags
- Post as private/draft initially for review before publishing
- Help maintain consistent posting schedule
- Track which videos have been uploaded

Target audience: Personal use for managing social media content
Expected users: 1 (personal account)
Integration: OAuth 2.0 authentication with Content Posting API
```

---

## 📝 Configuration File

After getting your credentials, create `tiktok_config.json`:

```json
{
  "client_key": "awxxxxxxxxxxxxxxxxxx",
  "client_secret": "xxxxxxxxxxxxxxxxxxxxxxxxxxxx",
  "redirect_uri": "http://localhost:8000/callback"
}
```

**Security Note:** Never commit this file to git or share it publicly!

---

## 🎬 Video Requirements for TikTok

Your videos must meet these criteria:

✅ **Duration:** 3-60 seconds (most of your videos qualify!)
✅ **Format:** MP4, MOV, WEBM
✅ **Size:** Under 4GB
✅ **Aspect Ratio:** 9:16 (vertical) is best, but 16:9 works
✅ **Resolution:** 720p minimum, 1080p recommended

**Your current videos:**
- Most are 10-30 seconds ✅
- All are MP4 format ✅
- Mix of resolutions (some may need adjustment)

---

## 📊 API Quotas & Limits

**TikTok API Limitations:**

- **Daily uploads:** Limited (usually 5-10 per day for new apps)
- **Rate limiting:** Enforced (spaces out requests)
- **Approval required:** Content Posting API needs approval
- **Account type matters:** Business accounts may have higher limits

**Recommendation:** Start with 2 videos/day to stay safe

---

## 🔐 Privacy Options

When uploading, you can set privacy to:

1. **SELF_ONLY** (Private) - Recommended for testing
   - Only you can see the video
   - Perfect for reviewing before publishing
   
2. **PUBLIC_TO_EVERYONE** (Public)
   - Everyone can see
   - Appears on For You page
   
3. **MUTUAL_FOLLOW_FRIENDS** (Friends)
   - Only your TikTok friends see it

**Default in script:** SELF_ONLY (private)

---

## 🚀 Approval Timeline

**What to expect:**

- **Submission:** Instant
- **Review:** 1-7 business days (typically 2-3 days)
- **Notification:** Email when approved/rejected
- **Status check:** Check your app dashboard

**Tips for faster approval:**
- Clear, detailed use case description
- Legitimate business/personal purpose
- Complete app information
- Professional presentation

---

## ⚠️ Common Issues

### "Application Rejected"
**Reasons:**
- Unclear use case
- Suspicious activity patterns
- Incomplete information
- Non-compliance with TikTok policies

**Solution:**
- Rewrite use case more clearly
- Emphasize personal/legitimate business use
- Add more details about your content
- Reapply after improvements

### "API Not Available in Your Region"
**Solution:**
- Check TikTok API availability by country
- May need VPN or business account
- Consider alternative methods

### "Rate Limit Exceeded"
**Solution:**
- Reduce upload frequency
- Add delays between uploads
- Check your quota in developer dashboard

---

## 🔄 Alternative Options

If TikTok API approval is difficult:

### Option 1: TikTok Business Suite
- Official TikTok business tools
- Bulk upload features
- Scheduling capabilities
- Free for business accounts

### Option 2: Third-Party Tools
- Hootsuite
- Buffer
- Later
- Sprout Social

**Note:** These may have subscription fees

### Option 3: Manual Upload (with prep)
- Use our generated titles/descriptions
- Copy from Excel file
- Manual upload but with prepared content
- Still saves time on content creation

---

## 📱 Links & Resources

**Official Resources:**
- TikTok Developers: https://developers.tiktok.com/
- API Documentation: https://developers.tiktok.com/doc/
- Content Posting API: https://developers.tiktok.com/doc/content-posting-api-get-started/
- App Dashboard: https://developers.tiktok.com/apps

**Support:**
- Developer Forum: https://developers.tiktok.com/community
- Email: developersupport@tiktok.com

---

## ✅ Checklist

Before submitting TikTok app:
- [ ] TikTok account created and active
- [ ] Developer account registered
- [ ] App created with all required info
- [ ] Use case clearly written
- [ ] URLs configured correctly
- [ ] Content Posting API selected
- [ ] Application submitted

After approval:
- [ ] Client Key copied
- [ ] Client Secret copied
- [ ] `tiktok_config.json` created
- [ ] File placed in Videos folder
- [ ] OAuth authentication completed
- [ ] Test upload successful

---

## 💡 Pro Tips

1. **Use a Business Account:** Better chance of API approval
2. **Start Small:** Request low quota initially, scale later
3. **Be Patient:** Approval takes time, don't rush
4. **Stay Compliant:** Follow TikTok's community guidelines
5. **Monitor Quota:** Check your usage regularly
6. **Backup Plan:** Have alternative upload method ready

---

## 🎯 Ready to Apply?

1. Read the full setup guide in `UPLOAD_SETUP_GUIDE.md`
2. Prepare your use case description
3. Create your TikTok developer app
4. Submit for Content Posting API access
5. While waiting, set up YouTube uploads first!

**YouTube works immediately** - you can start there while waiting for TikTok approval! 🚀
