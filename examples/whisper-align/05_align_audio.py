#!/usr/bin/env python3
"""
TUTORIAL: Audio-Text Alignment with Whisper
===========================================
This tutorial demonstrates how to align audio files with their text transcripts,
creating time-synchronized subtitles and word-level timestamps.

LEARNING OBJECTIVES:
- Understand multipart/form-data requests for file uploads
- Work with audio files and text scripts
- Parse alignment results with timing information
- Generate different output formats (JSON, SRT, VTT)
- Handle word-level timestamps for precise synchronization

ENDPOINT: POST /api/v1/align
- Purpose: Force-align audio with provided text transcript
- Method: POST with multipart/form-data (for file upload)
- Accepts: Audio files (WAV, MP3, M4A, etc.) + text script
- Returns: Time-aligned segments with optional word timestamps

USE CASES:
1. Subtitle generation for videos
2. Karaoke-style lyric synchronization
3. Transcription verification and correction
4. Audio book chapter marking
5. Language learning materials with timed text

KEY CONCEPTS:
- Force Alignment: Matching known text to audio timestamps
- Segments: Sentence or phrase-level timing blocks
- Word Timestamps: Precise timing for each word
- Diarization: Speaker identification (optional)
"""

import requests      # For HTTP requests with file uploads
import json         # For parsing JSON responses
import os           # For file path operations
import wave         # For creating test audio files
import base64       # For base64 encoding (if using JSON endpoint)
from typing import Optional  # For type hints

# API CONFIGURATION
API_URL = "http://localhost:8765"      # Whisper Align API base URL
ALIGN_ENDPOINT = "/api/v1/align"       # Multipart endpoint for file upload

def create_test_audio(filename: str = "test_audio.wav", duration: int = 5):
    """Create a simple test WAV file with silence"""
    
    import struct
    
    # Audio parameters
    sample_rate = 16000
    num_channels = 1
    sample_width = 2  # 16-bit
    
    # Generate silence
    num_samples = sample_rate * duration
    samples = [0] * num_samples
    
    # Write WAV file
    with wave.open(filename, 'wb') as wav:
        wav.setnchannels(num_channels)
        wav.setsampwidth(sample_width)
        wav.setframerate(sample_rate)
        
        # Convert samples to bytes
        for sample in samples:
            wav.writeframes(struct.pack('<h', sample))
    
    print(f"📁 Created test audio: {filename} ({duration}s)")
    return filename

def align_audio(
    audio_file: str,
    script: str,
    language: Optional[str] = None,
    output_format: str = "json",
    return_word_timestamps: bool = True,
    diarize: bool = False
):
    """
    Align audio file with its text transcript.
    
    This function demonstrates the complete alignment workflow:
    1. Preparing audio file for upload
    2. Constructing multipart form data
    3. Sending the alignment request
    4. Processing alignment results
    
    PARAMETERS EXPLAINED:
    
    audio_file (str):
        - Path to the audio file to align
        - Supported formats: WAV, MP3, M4A, FLAC, OGG, MP4, WEBM
        - Should contain speech matching the script
        - Quality affects alignment accuracy
        
    script (str):
        - The exact text spoken in the audio
        - Should match the audio content closely
        - Punctuation helps segment detection
        - Can include speaker labels like "Speaker 1:"
        
    language (str, optional):
        - ISO 639-1 language code (e.g., 'en', 'es', 'fr')
        - None = auto-detect from audio
        - Specifying improves accuracy and speed
        - See /api/v1/languages endpoint for full list
        
    output_format (str, default='json'):
        - 'json': Structured data with segments and words
        - 'srt': SubRip subtitle format
        - 'vtt': WebVTT format for HTML5 video
        - 'tsv': Tab-separated values for spreadsheets
        
    return_word_timestamps (bool, default=True):
        - True: Include start/end time for each word
        - False: Only segment-level timestamps
        - Word timestamps enable karaoke-style display
        
    diarize (bool, default=False):
        - True: Identify different speakers
        - False: No speaker separation
        - Requires HF_TOKEN environment variable
        - Adds processing time but useful for conversations
    """
    
    # STEP 1: Validate the audio file exists
    if not os.path.exists(audio_file):
        print(f"❌ Audio file not found: {audio_file}")
        print("   Make sure the file path is correct")
        return None
    
    # Get file size for logging
    file_size_mb = os.path.getsize(audio_file) / (1024 * 1024)
    
    # STEP 2: Display what we're about to process
    print(f"🎵 Aligning audio: {audio_file}")
    print(f"   File size: {file_size_mb:.2f} MB")
    print(f"📝 Script: {script[:100]}..." if len(script) > 100 else f"📝 Script: {script}")
    print(f"🌍 Language: {language or 'auto-detect'}")
    print(f"📄 Output format: {output_format}")
    print(f"🔤 Word timestamps: {'Yes' if return_word_timestamps else 'No'}")
    print(f"👥 Speaker diarization: {'Yes' if diarize else 'No'}")
    print("-" * 50)
    
    try:
        # STEP 3: Prepare multipart/form-data request
        # This is different from JSON requests - we're uploading a file
        
        # Open the audio file in binary read mode
        with open(audio_file, 'rb') as f:
            # IMPORTANT: Multipart form data structure
            # 'files' parameter handles binary file uploads
            files = {
                'audio': (  # Field name expected by the API
                    os.path.basename(audio_file),  # Filename to send
                    f,                              # File object
                    'audio/wav'                     # MIME type (API accepts various formats)
                )
            }
            
            # Form fields (like HTML form inputs)
            # These are sent as form data, not JSON
            data = {
                'script': script,                                          # The text to align
                'output_format': output_format,                           # Desired output format
                'return_word_timestamps': str(return_word_timestamps).lower(),  # Must be string 'true'/'false'
                'diarize': str(diarize).lower()                          # Boolean as string
            }
            
            # Optional parameters - only add if provided
            if language:
                data['language'] = language
            
            # STEP 4: Send the POST request with file upload
            # Note: Different from JSON requests - uses 'files' and 'data' parameters
            print("📤 Uploading audio and requesting alignment...")
            response = requests.post(
                url=f"{API_URL}{ALIGN_ENDPOINT}",
                files=files,  # Binary file data
                data=data,    # Form fields
                timeout=120   # Alignment can take time for long audio
            )
            # The requests library automatically:
            # 1. Sets Content-Type to multipart/form-data
            # 2. Handles the complex multipart encoding
            # 3. Streams the file upload
        
        # Check if request was successful
        if response.status_code == 200:
            result = response.json()
            
            if result.get('success'):
                print("✅ Alignment successful!")
                print(f"   Processing time: {result.get('processing_time', 0):.2f}s")
                print(f"   Language detected: {result.get('language_detected', 'N/A')}")
                
                # Display alignment results
                display_alignment_results(result, output_format)
                
                # Save output if requested
                if output_format != 'json':
                    save_alignment_output(result, output_format)
                
                return result
            else:
                print(f"❌ Alignment failed: {result.get('error', 'Unknown error')}")
                return None
        else:
            print(f"❌ Request failed: Status {response.status_code}")
            print(f"Response: {response.text}")
            return None
            
    except requests.exceptions.Timeout:
        print("❌ Request timed out")
        return None
    except requests.exceptions.ConnectionError:
        print("❌ Could not connect to API. Make sure it's running on port 8765")
        return None
    except Exception as e:
        print(f"❌ Error: {e}")
        return None

def display_alignment_results(result: dict, output_format: str):
    """Display alignment results in readable format"""
    
    print("\n" + "=" * 50)
    print("Alignment Results")
    print("=" * 50)
    
    if output_format == 'json':
        # Display segments
        segments = result.get('segments', [])
        if segments:
            print(f"\nFound {len(segments)} segments:")
            for i, segment in enumerate(segments[:5]):  # Show first 5
                start = segment.get('start', 0)
                end = segment.get('end', 0)
                text = segment.get('text', '')
                print(f"\n[{i+1}] {start:.2f}s - {end:.2f}s")
                print(f"    {text}")
                
                # Show word timestamps if available
                words = segment.get('words', [])
                if words:
                    print("    Words:")
                    for word in words[:3]:  # Show first 3 words
                        w_start = word.get('start', 0)
                        w_end = word.get('end', 0)
                        w_text = word.get('word', '')
                        print(f"      {w_start:.2f}-{w_end:.2f}: {w_text}")
            
            if len(segments) > 5:
                print(f"\n... and {len(segments) - 5} more segments")
        
        # Display metadata
        metadata = result.get('metadata', {})
        if metadata:
            print(f"\nMetadata:")
            print(f"  Duration: {metadata.get('duration', 0):.2f}s")
            print(f"  Segments: {metadata.get('segment_count', 0)}")
            print(f"  Words: {metadata.get('word_count', 0)}")
    
    elif output_format in ['srt', 'vtt']:
        # Display subtitle format
        output = result.get('output', '')
        if output:
            lines = output.split('\n')
            print(f"\n{output_format.upper()} Output (first 20 lines):")
            print("-" * 30)
            for line in lines[:20]:
                print(line)
            if len(lines) > 20:
                print(f"... and {len(lines) - 20} more lines")
    
    elif output_format == 'tsv':
        # Display TSV format
        output = result.get('output', '')
        if output:
            lines = output.split('\n')
            print(f"\nTSV Output (first 10 rows):")
            print("-" * 30)
            for line in lines[:10]:
                print(line)
            if len(lines) > 10:
                print(f"... and {len(lines) - 10} more rows")

def save_alignment_output(result: dict, output_format: str):
    """Save alignment output to file"""
    
    output = result.get('output', '')
    if output:
        filename = f"alignment_output.{output_format}"
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(output)
        print(f"\n💾 Output saved to: {filename}")

def example_with_real_text():
    """Example with real text alignment"""
    
    print("\n" + "=" * 50)
    print("Example: Aligning with Real Text")
    print("=" * 50)
    
    # Create a test audio file (or use existing)
    audio_file = create_test_audio("speech_test.wav", duration=10)
    
    # Sample script
    script = """
    Hello and welcome to this demonstration.
    We are testing the audio alignment system.
    This system can align text with audio recordings.
    It works with multiple languages and formats.
    """
    
    # Perform alignment
    align_audio(
        audio_file=audio_file,
        script=script,
        language="en",
        output_format="json",
        return_word_timestamps=True
    )

def example_subtitle_generation():
    """Example generating subtitles"""
    
    print("\n" + "=" * 50)
    print("Example: Generating SRT Subtitles")
    print("=" * 50)
    
    audio_file = create_test_audio("video_audio.wav", duration=15)
    
    script = """
    Welcome to our tutorial.
    Today we'll learn about audio processing.
    First, we'll cover the basics.
    Then we'll move to advanced topics.
    Let's get started!
    """
    
    # Generate SRT subtitles
    result = align_audio(
        audio_file=audio_file,
        script=script,
        language="en",
        output_format="srt",
        return_word_timestamps=False
    )

def example_with_diarization():
    """Example with speaker diarization"""
    
    print("\n" + "=" * 50)
    print("Example: With Speaker Diarization")
    print("=" * 50)
    
    audio_file = create_test_audio("conversation.wav", duration=20)
    
    script = """
    Speaker 1: Hello, how are you today?
    Speaker 2: I'm doing great, thanks for asking!
    Speaker 1: That's wonderful to hear.
    Speaker 2: How about you?
    """
    
    # Note: Diarization requires HF_TOKEN environment variable
    align_audio(
        audio_file=audio_file,
        script=script,
        output_format="json",
        return_word_timestamps=True,
        diarize=True
    )

if __name__ == "__main__":
    print("Whisper Align API - Audio Alignment Example")
    print("=" * 50)
    
    # Simple example
    audio_file = create_test_audio()
    script = "This is a test of the audio alignment system."
    
    align_audio(
        audio_file=audio_file,
        script=script,
        language="en",
        output_format="json"
    )
    
    # Uncomment to run other examples:
    # example_with_real_text()
    # example_subtitle_generation()
    # example_with_diarization()