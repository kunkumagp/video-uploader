import os
import cv2
import pandas as pd
from datetime import datetime
import subprocess
import json
import tempfile
import speech_recognition as sr
from moviepy import VideoFileClip
import numpy as np

def extract_audio_from_video(video_path):
    """Extract audio from video file"""
    try:
        print(f"  → Extracting audio...")
        video = VideoFileClip(video_path)
        
        # Check if video has audio
        if video.audio is None:
            print(f"  ⚠ Video has no audio track")
            video.close()
            return None, None
        
        # Create temporary audio file
        temp_audio = tempfile.NamedTemporaryFile(suffix='.wav', delete=False)
        audio_path = temp_audio.name
        temp_audio.close()
        
        # Extract audio (updated for newer moviepy version)
        video.audio.write_audiofile(audio_path, logger=None)
        
        # Get audio duration and check if it has sound
        audio_duration = video.audio.duration
        video.close()
        
        return audio_path, audio_duration
    except Exception as e:
        print(f"  ✗ Error extracting audio: {e}")
        return None, None

def analyze_audio_characteristics(audio_path):
    """Analyze audio for music, sound effects, or ambient sound"""
    try:
        print(f"  → Analyzing audio characteristics...")
        recognizer = sr.Recognizer()
        
        with sr.AudioFile(audio_path) as source:
            audio_data = recognizer.record(source)
            
            # Check if there's any audio energy
            if hasattr(audio_data, 'frame_data'):
                # Analyze audio energy
                audio_array = np.frombuffer(audio_data.frame_data, dtype=np.int16)
                energy = np.abs(audio_array).mean()
                
                audio_type = "silent"
                if energy > 1000:
                    audio_type = "music/sound effects"
                elif energy > 100:
                    audio_type = "ambient sound"
                
                print(f"  ✓ Audio type: {audio_type}")
                return audio_type
        
        return "background audio"
    except Exception as e:
        print(f"  ✗ Error analyzing audio: {e}")
        return "unknown"

def transcribe_audio(audio_path):
    """Transcribe audio to text using speech recognition"""
    try:
        print(f"  → Transcribing audio...")
        recognizer = sr.Recognizer()
        
        with sr.AudioFile(audio_path) as source:
            audio_data = recognizer.record(source)
            
        # Try to recognize speech
        try:
            text = recognizer.recognize_google(audio_data)
            print(f"  ✓ Transcription: {text[:100]}..." if len(text) > 100 else f"  ✓ Transcription: {text}")
            return text
        except sr.UnknownValueError:
            print("  ⚠ No clear speech detected")
            return ""
        except sr.RequestError as e:
            print(f"  ✗ Could not request results: {e}")
            return ""
    except Exception as e:
        print(f"  ✗ Error transcribing audio: {e}")
        return ""

def analyze_video_frames(video_path, num_samples=10):
    """Analyze video frames to detect content"""
    try:
        print(f"  → Analyzing video frames...")
        cap = cv2.VideoCapture(video_path)
        frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        
        # Sample frames evenly throughout the video
        frame_indices = np.linspace(0, frame_count - 1, num_samples, dtype=int)
        
        brightness_values = []
        color_analysis = {'dark': 0, 'bright': 0, 'colorful': 0}
        edge_density = []
        dominant_colors = []
        
        for idx in frame_indices:
            cap.set(cv2.CAP_PROP_POS_FRAMES, idx)
            ret, frame = cap.read()
            
            if ret:
                # Calculate brightness
                gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                brightness = np.mean(gray)
                brightness_values.append(brightness)
                
                # Analyze colors
                hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
                saturation = np.mean(hsv[:, :, 1])
                
                # Detect edges (indicates detail/action)
                edges = cv2.Canny(gray, 50, 150)
                edge_ratio = np.count_nonzero(edges) / edges.size
                edge_density.append(edge_ratio)
                
                # Analyze dominant colors
                avg_color = frame.mean(axis=(0, 1))
                dominant_colors.append(avg_color)
                
                if brightness < 85:
                    color_analysis['dark'] += 1
                elif brightness > 170:
                    color_analysis['bright'] += 1
                
                if saturation > 50:
                    color_analysis['colorful'] += 1
        
        cap.release()
        
        avg_brightness = np.mean(brightness_values)
        avg_edge_density = np.mean(edge_density)
        
        # Determine visual characteristics
        visual_mood = 'bright and vibrant' if avg_brightness > 140 else 'dramatic' if avg_brightness < 85 else 'balanced'
        is_colorful = color_analysis['colorful'] > num_samples / 2
        
        # Determine action level
        action_level = 'high action' if avg_edge_density > 0.15 else 'moderate action' if avg_edge_density > 0.08 else 'calm/smooth'
        
        # Analyze dominant color scheme
        avg_colors = np.mean(dominant_colors, axis=0)
        b, g, r = avg_colors
        
        color_scheme = "neutral"
        if r > g + 30 and r > b + 30:
            color_scheme = "warm/red tones"
        elif b > r + 30 and b > g + 30:
            color_scheme = "cool/blue tones"
        elif g > r + 20 and g > b + 20:
            color_scheme = "green/natural tones"
        elif min(r, g, b) > 150:
            color_scheme = "bright/pastel"
        elif max(r, g, b) < 100:
            color_scheme = "dark/moody"
        
        print(f"  ✓ Visual: {visual_mood}, {action_level}, {color_scheme}, colorful={is_colorful}")
        
        return {
            'brightness': avg_brightness,
            'mood': visual_mood,
            'colorful': is_colorful,
            'action_level': action_level,
            'color_scheme': color_scheme,
            'edge_density': avg_edge_density
        }
    except Exception as e:
        print(f"  ✗ Error analyzing frames: {e}")
        return None

def get_video_info(video_path):
    """Extract basic video information"""
    try:
        # Get video properties using OpenCV
        cap = cv2.VideoCapture(video_path)
        fps = int(cap.get(cv2.CAP_PROP_FPS))
        frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        duration = frame_count / fps if fps > 0 else 0
        cap.release()
        
        return {
            'fps': fps,
            'duration': duration,
            'width': width,
            'height': height,
            'resolution': f"{width}x{height}"
        }
    except Exception as e:
        print(f"  ✗ Error processing {video_path}: {e}")
        return None

def generate_youtube_shorts_content(filename, video_info, transcription, visual_analysis, audio_type=None):
    """Generate title, description, and hashtags based on actual video content"""
    
    # Analyze transcription for keywords
    keywords = []
    content_type = "Amazing Content"
    detailed_description = ""
    
    if transcription:
        text_lower = transcription.lower()
        
        # Detect content themes
        if any(word in text_lower for word in ['funny', 'laugh', 'joke', 'hilarious', 'comedy']):
            content_type = "Hilarious Moment"
            keywords.extend(['#Funny', '#Comedy', '#Hilarious', '#LOL'])
            detailed_description = "Get ready to laugh! 😂"
        elif any(word in text_lower for word in ['motivate', 'inspire', 'success', 'achieve', 'dream']):
            content_type = "Motivational"
            keywords.extend(['#Motivation', '#Inspiration', '#Success', '#Mindset'])
            detailed_description = "Get inspired! 💪"
        elif any(word in text_lower for word in ['cook', 'recipe', 'food', 'delicious', 'eat']):
            content_type = "Food & Cooking"
            keywords.extend(['#Food', '#Cooking', '#Recipe', '#Foodie'])
            detailed_description = "Delicious content! 🍳"
        elif any(word in text_lower for word in ['travel', 'adventure', 'explore', 'journey', 'destination']):
            content_type = "Travel & Adventure"
            keywords.extend(['#Travel', '#Adventure', '#Explore', '#Wanderlust'])
            detailed_description = "Explore amazing places! ✈️"
        elif any(word in text_lower for word in ['music', 'song', 'dance', 'beat', 'rhythm']):
            content_type = "Music & Entertainment"
            keywords.extend(['#Music', '#Dance', '#Entertainment', '#Vibes'])
            detailed_description = "Feel the rhythm! 🎵"
        elif any(word in text_lower for word in ['tip', 'hack', 'learn', 'tutorial', 'how to']):
            content_type = "Life Hack"
            keywords.extend(['#LifeHack', '#Tips', '#Tutorial', '#Learn'])
            detailed_description = "Learn something new! 💡"
        elif any(word in text_lower for word in ['workout', 'fitness', 'exercise', 'gym', 'health']):
            content_type = "Fitness"
            keywords.extend(['#Fitness', '#Workout', '#Health', '#Gym'])
            detailed_description = "Get fit! 💪"
        elif any(word in text_lower for word in ['nature', 'beautiful', 'scenic', 'landscape', 'view']):
            content_type = "Nature & Beauty"
            keywords.extend(['#Nature', '#Beautiful', '#Scenic', '#NatureLovers'])
            detailed_description = "Nature's beauty! 🌿"
        elif any(word in text_lower for word in ['tech', 'gadget', 'phone', 'app', 'device']):
            content_type = "Tech Review"
            keywords.extend(['#Tech', '#Technology', '#Gadgets', '#Review'])
            detailed_description = "Tech insights! 📱"
        elif any(word in text_lower for word in ['fashion', 'style', 'outfit', 'trend', 'wear']):
            content_type = "Fashion & Style"
            keywords.extend(['#Fashion', '#Style', '#OOTD', '#Trending'])
            detailed_description = "Style inspiration! 👗"
        else:
            content_type = "Trending Content"
            keywords.extend(['#Trending', '#Viral', '#MustWatch'])
            detailed_description = "Don't miss this! 🔥"
    else:
        # No speech - infer from visual and audio analysis
        if visual_analysis:
            if visual_analysis['action_level'] == 'high action':
                content_type = "Action-Packed Moment"
                keywords.extend(['#Action', '#Intense', '#Thrilling'])
                detailed_description = "Heart-pounding action! ⚡"
            elif visual_analysis['mood'] == 'dramatic':
                content_type = "Cinematic Experience"
                keywords.extend(['#Cinematic', '#Dramatic', '#Epic'])
                detailed_description = "Experience the drama! 🎬"
            elif visual_analysis['mood'] == 'bright and vibrant':
                content_type = "Vibrant Visual Journey"
                keywords.extend(['#Vibrant', '#Colorful', '#Stunning'])
                detailed_description = "Eye-catching visuals! 🌈"
            elif visual_analysis['colorful']:
                content_type = "Colorful Spectacle"
                keywords.extend(['#Colorful', '#Amazing', '#Beautiful'])
                detailed_description = "A feast for the eyes! 🎨"
        
        if audio_type and audio_type == "music/sound effects":
            if not detailed_description:
                content_type = "Music Video"
                detailed_description = "Feel the beat! 🎵"
            keywords.extend(['#Music', '#Audio', '#Sound'])
    
    # Add visual-based hashtags
    if visual_analysis:
        if visual_analysis['colorful']:
            keywords.append('#Colorful')
        if visual_analysis['mood'] == 'bright and vibrant':
            keywords.append('#Vibrant')
        elif visual_analysis['mood'] == 'dramatic':
            keywords.append('#Dramatic')
        
        if visual_analysis['action_level'] == 'high action':
            keywords.extend(['#Action', '#Dynamic'])
        elif visual_analysis['action_level'] == 'calm/smooth':
            keywords.extend(['#Smooth', '#Calming'])
    
    # Generate title based on content
    duration = video_info['duration'] if video_info else 20
    
    if transcription and len(transcription) > 20:
        # Use first meaningful part of transcription for title
        title_text = transcription[:50].strip()
        if len(transcription) > 50:
            # Find last complete word
            last_space = title_text.rfind(' ')
            if last_space > 20:
                title_text = title_text[:last_space]
        title = f"{title_text}... | {content_type} 🔥"
    else:
        # Create engaging title based on visual characteristics
        if visual_analysis:
            visual_desc = f"{visual_analysis['mood'].title()}" if visual_analysis['mood'] != 'balanced' else "Stunning"
            action_desc = " Action" if visual_analysis['action_level'] == 'high action' else ""
            title = f"{visual_desc}{action_desc} {content_type} | YouTube Shorts ⚡"
        else:
            title = f"{content_type} You Can't Miss! | YouTube Shorts ⚡"
    
    # Ensure title isn't too long (YouTube recommends under 100 chars)
    if len(title) > 100:
        title = title[:97] + "..."
    
    # Generate detailed description
    description_parts = []
    
    if transcription:
        description_parts.append(f"🎬 {transcription}\n")
    elif detailed_description:
        description_parts.append(f"🎬 {detailed_description}\n")
    
    description_parts.append(f"⏱️ Quick {int(duration)}-second {content_type.lower()}!")
    
    if visual_analysis:
        visual_details = f"{visual_analysis['mood']} visuals"
        if visual_analysis['colorful']:
            visual_details += " with vibrant colors"
        if visual_analysis['action_level'] != 'moderate action':
            visual_details += f", {visual_analysis['action_level']}"
        description_parts.append(f"🎨 Featuring {visual_details}")
        description_parts.append(f"🖼️ Color scheme: {visual_analysis['color_scheme']}")
    
    if audio_type and audio_type != "silent" and audio_type != "unknown":
        description_parts.append(f"🎧 Audio: {audio_type}")
    
    description = "\n".join(description_parts)
    
    # Add call-to-action
    description += """

👍 LIKE if you enjoyed this!
🔔 SUBSCRIBE for more amazing shorts!
💬 COMMENT what you think!
📤 SHARE with your friends!

"""
    
    # Add hashtags to description
    base_hashtags = ['#Shorts', '#YouTubeShorts', '#Viral', '#Trending']
    all_hashtags = base_hashtags + keywords
    # Remove duplicates while preserving order
    seen = set()
    unique_hashtags = []
    for tag in all_hashtags:
        if tag.lower() not in seen:
            seen.add(tag.lower())
            unique_hashtags.append(tag)
    
    hashtags_str = " ".join(unique_hashtags[:15])  # Limit to 15 hashtags
    description += hashtags_str
    
    return title, description, hashtags_str

def main():
    # Set the path to the files folder
    files_folder = "/Users/geethprasanna/Desktop/Projects/Videos/files"
    
    # Get all video files
    video_extensions = ['.mp4', '.avi', '.mov', '.mkv', '.flv']
    video_files = [f for f in os.listdir(files_folder) 
                   if os.path.splitext(f)[1].lower() in video_extensions]
    
    print(f"🎬 Found {len(video_files)} video files")
    print("="*60)
    
    # Prepare data for Excel
    data = []
    
    for idx, video_file in enumerate(video_files, 1):
        print(f"\n[{idx}/{len(video_files)}] Processing: {video_file}")
        print("-" * 60)
        video_path = os.path.join(files_folder, video_file)
        
        # Get basic video information
        video_info = get_video_info(video_path)
        
        # Extract and transcribe audio
        audio_path, audio_duration = extract_audio_from_video(video_path)
        transcription = ""
        audio_type = "silent"
        
        if audio_path:
            transcription = transcribe_audio(audio_path)
            audio_type = analyze_audio_characteristics(audio_path)
            # Clean up temporary audio file
            try:
                os.unlink(audio_path)
            except:
                pass
        
        # Analyze video frames
        visual_analysis = analyze_video_frames(video_path)
        
        # Generate YouTube Shorts content based on actual content
        title, description, hashtags = generate_youtube_shorts_content(
            video_file, video_info, transcription, visual_analysis, audio_type
        )
        
        # Prepare row data
        row_data = {
            'Video File': video_file,
            'Title': title,
            'Description': description,
            'Hashtags': hashtags,
            'Transcription': transcription if transcription else 'No speech detected',
            'Audio Type': audio_type,
            'Visual Mood': visual_analysis['mood'] if visual_analysis else 'N/A',
            'Action Level': visual_analysis['action_level'] if visual_analysis else 'N/A',
            'Color Scheme': visual_analysis['color_scheme'] if visual_analysis else 'N/A',
            'Is Colorful': 'Yes' if visual_analysis and visual_analysis['colorful'] else 'No',
            'Duration (seconds)': round(video_info['duration'], 2) if video_info else 'N/A',
            'Resolution': video_info['resolution'] if video_info else 'N/A',
            'Date Processed': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }
        
        data.append(row_data)
        print(f"✅ Completed: {video_file}")
    
    # Create DataFrame
    df = pd.DataFrame(data)
    
    # Export to Excel with formatting
    output_file = "/Users/geethprasanna/Desktop/Projects/Videos/youtube_shorts_content_detailed.xlsx"
    
    # Use ExcelWriter for better formatting
    with pd.ExcelWriter(output_file, engine='openpyxl') as writer:
        df.to_excel(writer, index=False, sheet_name='YouTube Shorts Content')
        
        # Get the worksheet
        worksheet = writer.sheets['YouTube Shorts Content']
        
        # Adjust column widths
        worksheet.column_dimensions['A'].width = 20  # Video File
        worksheet.column_dimensions['B'].width = 70  # Title
        worksheet.column_dimensions['C'].width = 90  # Description
        worksheet.column_dimensions['D'].width = 60  # Hashtags
        worksheet.column_dimensions['E'].width = 60  # Transcription
        worksheet.column_dimensions['F'].width = 20  # Audio Type
        worksheet.column_dimensions['G'].width = 20  # Visual Mood
        worksheet.column_dimensions['H'].width = 20  # Action Level
        worksheet.column_dimensions['I'].width = 25  # Color Scheme
        worksheet.column_dimensions['J'].width = 15  # Is Colorful
        worksheet.column_dimensions['K'].width = 18  # Duration
        worksheet.column_dimensions['L'].width = 15  # Resolution
        worksheet.column_dimensions['M'].width = 20  # Date Processed
        
        # Enable text wrapping for better readability
        from openpyxl.styles import Alignment, Font
        
        # Format header row
        for cell in worksheet[1]:
            cell.font = Font(bold=True)
            cell.alignment = Alignment(wrap_text=True, vertical='top', horizontal='center')
        
        # Format data rows
        for row in worksheet.iter_rows(min_row=2, max_row=worksheet.max_row):
            for cell in row:
                cell.alignment = Alignment(wrap_text=True, vertical='top')
    
    print("\n" + "="*60)
    print("✅ EXCEL FILE CREATED SUCCESSFULLY")
    print("="*60)
    print(f"📁 Location: {output_file}")
    print(f"📊 Total videos processed: {len(data)}")
    
    # Display summary
    print("\n" + "="*60)
    print("📋 DETAILED SUMMARY")
    print("="*60)
    for idx, row in df.iterrows():
        print(f"\n{idx + 1}. {row['Video File']}")
        print(f"   📝 Title: {row['Title'][:80]}{'...' if len(row['Title']) > 80 else ''}")
        print(f"   ⏱️  Duration: {row['Duration (seconds)']} seconds")
        print(f"   🎨 Visual: {row['Visual Mood']} | {row['Action Level']} | {row['Color Scheme']}")
        print(f"   🎧 Audio: {row['Audio Type']}")
        print(f"   🌈 Colorful: {row['Is Colorful']}")
        if row['Transcription'] != 'No speech detected':
            print(f"   🎤 Speech: {row['Transcription'][:60]}{'...' if len(row['Transcription']) > 60 else ''}")

if __name__ == "__main__":
    main()
