#!/usr/bin/env python3
"""
Example: Align audio with JSON request
Endpoint: POST /api/v1/align/json
"""

import requests
import json
import base64
import os
import wave
from typing import Optional

# API configuration
API_URL = "http://localhost:8765"
ALIGN_JSON_ENDPOINT = "/api/v1/align/json"

def create_test_audio(filename: str = "test_audio.wav", duration: int = 5):
    """Create a simple test WAV file"""
    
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

def align_audio_json(
    audio_file: str,
    script: str,
    language: Optional[str] = None,
    output_format: str = "json",
    return_word_timestamps: bool = True
):
    """
    Align audio using JSON endpoint (base64 encoded audio)
    
    This endpoint is useful for:
    - API integrations that prefer JSON
    - When audio is already in memory
    - Programmatic workflows
    """
    
    if not os.path.exists(audio_file):
        print(f"❌ Audio file not found: {audio_file}")
        return None
    
    print(f"🎵 Aligning audio (JSON): {audio_file}")
    print(f"📝 Script: {script[:100]}...")
    print(f"🌍 Language: {language or 'auto-detect'}")
    print("-" * 50)
    
    try:
        # Read and encode audio file
        with open(audio_file, 'rb') as f:
            audio_bytes = f.read()
            audio_base64 = base64.b64encode(audio_bytes).decode('utf-8')
        
        # Get file info
        file_size_mb = len(audio_bytes) / (1024 * 1024)
        print(f"📊 Audio size: {file_size_mb:.2f} MB")
        
        # Prepare JSON payload
        payload = {
            "audio_base64": audio_base64,
            "audio_format": "wav",
            "script": script,
            "output_format": output_format,
            "return_word_timestamps": return_word_timestamps
        }
        
        if language:
            payload["language"] = language
        
        # Send POST request
        print("📤 Sending JSON request...")
        response = requests.post(
            f"{API_URL}{ALIGN_JSON_ENDPOINT}",
            json=payload,
            timeout=120  # 2 minute timeout
        )
        
        # Check if request was successful
        if response.status_code == 200:
            result = response.json()
            
            if result.get('success'):
                print("✅ Alignment successful!")
                print(f"   Processing time: {result.get('processing_time', 0):.2f}s")
                print(f"   Language detected: {result.get('language_detected', 'N/A')}")
                
                # Display results
                display_json_results(result)
                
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

def display_json_results(result: dict):
    """Display JSON alignment results"""
    
    print("\n" + "=" * 50)
    print("JSON Alignment Results")
    print("=" * 50)
    
    # Display segments
    segments = result.get('segments', [])
    if segments:
        print(f"\nFound {len(segments)} segments:")
        
        # Calculate statistics
        total_duration = 0
        total_words = 0
        
        for i, segment in enumerate(segments):
            start = segment.get('start', 0)
            end = segment.get('end', 0)
            text = segment.get('text', '')
            words = segment.get('words', [])
            
            total_duration += (end - start)
            total_words += len(words)
            
            # Show first few segments
            if i < 3:
                print(f"\n[Segment {i+1}]")
                print(f"  Time: {start:.2f}s - {end:.2f}s")
                print(f"  Text: {text}")
                
                if words and len(words) > 0:
                    print(f"  Words ({len(words)}):")
                    for j, word in enumerate(words[:5]):
                        w_text = word.get('word', '')
                        w_start = word.get('start', 0)
                        w_end = word.get('end', 0)
                        w_score = word.get('score', 0)
                        print(f"    {j+1}. '{w_text}' [{w_start:.2f}-{w_end:.2f}] (conf: {w_score:.2f})")
                    if len(words) > 5:
                        print(f"    ... and {len(words) - 5} more words")
        
        if len(segments) > 3:
            print(f"\n... and {len(segments) - 3} more segments")
        
        # Show statistics
        print("\n" + "-" * 30)
        print("Statistics:")
        print(f"  Total segments: {len(segments)}")
        print(f"  Total duration: {total_duration:.2f}s")
        print(f"  Total words: {total_words}")
        if len(segments) > 0:
            print(f"  Avg segment duration: {total_duration/len(segments):.2f}s")
        if total_words > 0:
            print(f"  Avg words per segment: {total_words/len(segments):.1f}")
    
    # Display metadata
    metadata = result.get('metadata', {})
    if metadata:
        print(f"\nMetadata:")
        for key, value in metadata.items():
            print(f"  {key}: {value}")

def compare_endpoints():
    """Compare multipart vs JSON endpoints"""
    
    print("\n" + "=" * 50)
    print("Comparing Multipart vs JSON Endpoints")
    print("=" * 50)
    
    audio_file = create_test_audio("compare_test.wav", duration=5)
    script = "This is a comparison test between different endpoints."
    
    # Test multipart endpoint
    print("\n1. Testing Multipart Endpoint (/api/v1/align)")
    print("-" * 30)
    
    import time
    start_time = time.time()
    
    with open(audio_file, 'rb') as f:
        files = {'audio': (os.path.basename(audio_file), f, 'audio/wav')}
        data = {
            'script': script,
            'output_format': 'json',
            'return_word_timestamps': 'true'
        }
        
        response1 = requests.post(
            f"{API_URL}/api/v1/align",
            files=files,
            data=data
        )
    
    multipart_time = time.time() - start_time
    
    if response1.status_code == 200:
        print(f"✅ Multipart request successful")
        print(f"   Time: {multipart_time:.2f}s")
    else:
        print(f"❌ Multipart request failed")
    
    # Test JSON endpoint
    print("\n2. Testing JSON Endpoint (/api/v1/align/json)")
    print("-" * 30)
    
    start_time = time.time()
    
    with open(audio_file, 'rb') as f:
        audio_bytes = f.read()
        audio_base64 = base64.b64encode(audio_bytes).decode('utf-8')
    
    payload = {
        "audio_base64": audio_base64,
        "audio_format": "wav",
        "script": script,
        "output_format": "json",
        "return_word_timestamps": True
    }
    
    response2 = requests.post(
        f"{API_URL}{ALIGN_JSON_ENDPOINT}",
        json=payload
    )
    
    json_time = time.time() - start_time
    
    if response2.status_code == 200:
        print(f"✅ JSON request successful")
        print(f"   Time: {json_time:.2f}s")
    else:
        print(f"❌ JSON request failed")
    
    # Compare results
    print("\n" + "=" * 30)
    print("Comparison Summary:")
    print(f"  Multipart: {multipart_time:.2f}s")
    print(f"  JSON: {json_time:.2f}s")
    
    if multipart_time < json_time:
        print(f"  → Multipart is {json_time/multipart_time:.1f}x faster")
    else:
        print(f"  → JSON is {multipart_time/json_time:.1f}x faster")
    
    print("\nNotes:")
    print("  - Multipart is generally faster for large files")
    print("  - JSON is convenient for API integrations")
    print("  - JSON has size limits due to base64 encoding overhead")

if __name__ == "__main__":
    print("Whisper Align API - JSON Alignment Example")
    print("=" * 50)
    
    # Simple example
    audio_file = create_test_audio()
    script = "Testing the JSON alignment endpoint with base64 encoded audio."
    
    align_audio_json(
        audio_file=audio_file,
        script=script,
        language="en",
        output_format="json",
        return_word_timestamps=True
    )
    
    # Uncomment to compare endpoints
    # compare_endpoints()