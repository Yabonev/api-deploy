#!/usr/bin/env python3
"""
TUTORIAL: Generating Sound Effects from Text Prompts
====================================================
This is the core functionality of the Text-to-SFX API - converting text descriptions
into actual audio files using AI models.

LEARNING OBJECTIVES:
- Understand POST request structure with JSON payloads
- Learn about generation parameters and their effects
- Handle base64 encoded audio data
- Save generated audio to WAV files
- Implement proper timeout handling for long-running operations

ENDPOINT: POST /api/v1/generate
- Purpose: Generate a single sound effect from text
- Method: POST (because we're creating a resource)
- Content-Type: application/json
- Timeout: 120 seconds recommended (generation can take 30-60 seconds)

KEY CONCEPTS:
1. Prompt Engineering: How you describe the sound affects quality
2. Generation Parameters: Balance between quality and speed
3. Base64 Encoding: How binary audio data is transmitted over JSON
4. Reproducibility: Using seeds for consistent results
"""

import requests      # For making HTTP requests
import json         # For JSON serialization (though requests handles this)
import base64       # For decoding base64 encoded audio data
import wave         # For reading/writing WAV files
import io           # For working with byte streams
import os           # For file system operations
from typing import Optional  # For type hints

# API CONFIGURATION
# The base URL and specific endpoint for sound generation
API_URL = "http://localhost:9876"
GENERATE_ENDPOINT = "/api/v1/generate"  # This is the path for single generation

def generate_sound(
    prompt: str,
    duration: float = 5.0,
    steps: int = 100,
    cfg: float = 7.0,
    seed: Optional[int] = None
):
    """
    Generate a single sound effect from text description.
    
    This is the main function that demonstrates how to:
    1. Structure a generation request
    2. Send it to the API
    3. Handle the response
    4. Save the generated audio
    
    PARAMETERS EXPLAINED:
    
    prompt (str): 
        - The text description of the sound you want
        - Be specific and descriptive for better results
        - Examples: "rain on window", "dog barking happily", "thunder rumbling"
        
    duration (float, default=5.0):
        - How long the generated sound should be in seconds
        - Range: 0.5 to 47 seconds
        - Longer durations take more time to generate
        - Sweet spot: 3-10 seconds for most sounds
        
    steps (int, default=100):
        - Number of denoising/inference steps in the diffusion process
        - Range: 10 to 500
        - More steps = better quality but slower generation
        - Recommended: 50 for draft, 100 for normal, 200 for high quality
        
    cfg (float, default=7.0):
        - Classifier-Free Guidance scale
        - Range: 1.0 to 20.0
        - Controls how closely the model follows your prompt
        - Lower (1-5): More creative/random
        - Medium (5-10): Balanced
        - Higher (10-20): Strict adherence to prompt
        
    seed (int, optional):
        - Random seed for reproducible results
        - Same seed + same parameters = same output
        - None = random seed (different each time)
        - Useful for A/B testing or consistency
    """
    
    # STEP 1: Prepare the request payload
    # This is the JSON data we'll send to the API
    # Note the exact field names - they must match what the API expects
    payload = {
        "prompt": prompt,           # Required: the sound description
        "duration": duration,       # Audio length in seconds
        "steps": steps,            # Quality/speed tradeoff
        "cfg": cfg                 # Note: some APIs use 'cfg_scale' instead
    }
    
    # Optional: Add seed only if provided
    # This demonstrates conditional payload construction
    if seed is not None:
        payload["seed"] = seed
    
    # STEP 2: Log what we're about to do
    # Good practice for debugging and user feedback
    print(f"🎵 Generating sound: '{prompt}'")
    print(f"   Duration: {duration}s, Steps: {steps}, CFG: {cfg}")
    if seed:
        print(f"   Seed: {seed} (reproducible generation)")
    print("-" * 50)
    
    try:
        # STEP 3: Send the POST request
        # POST is used because we're creating a new resource (sound)
        # Unlike GET, POST can send data in the request body
        response = requests.post(
            url=f"{API_URL}{GENERATE_ENDPOINT}",  # Full URL to the endpoint
            json=payload,  # Automatically serializes dict to JSON and sets Content-Type
            timeout=120    # IMPORTANT: Generation can take 30-60 seconds, so we need a long timeout
        )
        # Note: 'json=' parameter does three things:
        # 1. Converts Python dict to JSON string
        # 2. Sets Content-Type header to 'application/json'
        # 3. Sends data in request body
        
        # STEP 4: Check if the HTTP request was successful
        # Status code 200 means the request was processed successfully
        if response.status_code == 200:
            # STEP 5: Parse the JSON response
            data = response.json()
            
            # STEP 6: Check if generation was successful
            # The API returns a 'success' field to indicate if generation worked
            if data.get('success'):
                print("✅ Sound generated successfully!")
                
                # Extract and display metadata about the generation
                # This helps you understand what happened and how long it took
                print(f"   Generation time: {data.get('generation_time', 0):.2f}s")
                print(f"   Seed used: {data.get('seed_used', 'N/A')}")
                
                # STEP 7: Handle the audio data
                # The audio comes back as a base64-encoded string
                audio_data = data.get('audio_data')
                if audio_data:
                    # We have audio! Let's save it to a file
                    save_audio(audio_data, prompt)
                else:
                    # No audio data - this might happen if the backend is misconfigured
                    print("⚠️  No audio data returned (Modal backend may be disconnected)")
                    print("   The API processed your request but couldn't generate audio")
                
                # Return the full response for further processing
                return data
            else:
                # Generation failed at the API level
                # Extract and display the error message
                error_msg = data.get('error', 'Unknown error')
                print(f"❌ Generation failed: {error_msg}")
                return None
        else:
            print(f"❌ Request failed: Status {response.status_code}")
            print(f"Response: {response.text}")
            return None
            
    except requests.exceptions.Timeout:
        print("❌ Request timed out (generation took too long)")
        return None
    except requests.exceptions.ConnectionError:
        print("❌ Could not connect to API. Make sure it's running on port 9876")
        return None
    except Exception as e:
        print(f"❌ Error: {e}")
        return None

def save_audio(audio_base64: str, prompt: str):
    """
    Save base64-encoded audio data to a WAV file.
    
    This function demonstrates:
    1. Base64 decoding (converting string back to binary)
    2. Safe filename generation from user input
    3. Binary file writing
    4. WAV file metadata extraction
    
    UNDERSTANDING BASE64:
    - Binary audio data can't be directly included in JSON
    - Base64 encoding converts binary to ASCII text
    - It increases size by ~33% but ensures safe transmission
    - The process: Binary → Base64 (for transport) → Binary (for saving)
    """
    
    try:
        # STEP 1: Decode base64 string back to binary audio data
        # base64.b64decode() reverses the encoding done by the server
        # This gives us the raw WAV file bytes
        audio_bytes = base64.b64decode(audio_base64)
        print(f"   Decoded {len(audio_base64)} base64 chars to {len(audio_bytes)} bytes")
        
        # STEP 2: Create a safe filename from the prompt
        # We need to remove/replace characters that aren't filesystem-safe
        
        # Start with the prompt (limit to 30 chars to avoid super long filenames)
        base_name = prompt[:30]
        # Replace spaces with underscores
        base_name = base_name.replace(' ', '_')
        # Keep only alphanumeric characters, underscores, hyphens, and dots
        safe_name = "".join(c for c in base_name if c.isalnum() or c in ('_', '-'))
        # Add prefix and extension
        filename = f"generated_{safe_name}.wav"
        
        # STEP 3: Write the binary audio data to a file
        # 'wb' mode = write binary (not text)
        with open(filename, 'wb') as f:
            f.write(audio_bytes)
        
        print(f"💾 Audio saved to: {filename}")
        
        # STEP 4: Read back the WAV file to extract metadata
        # This helps verify the file was saved correctly
        with wave.open(filename, 'rb') as wav:
            # Extract audio properties
            channels = wav.getnchannels()     # Mono (1) or Stereo (2)
            sample_width = wav.getsampwidth() # Bytes per sample (2 = 16-bit)
            framerate = wav.getframerate()     # Sample rate (e.g., 44100 Hz)
            n_frames = wav.getnframes()        # Total number of frames
            duration = n_frames / float(framerate)  # Calculate duration
            
            print(f"   Audio properties:")
            print(f"   - Duration: {duration:.2f} seconds")
            print(f"   - Sample rate: {framerate} Hz")
            print(f"   - Channels: {channels} ({'mono' if channels == 1 else 'stereo'})")
            print(f"   - Bit depth: {sample_width * 8} bits")
            
    except base64.binascii.Error as e:
        print(f"❌ Error decoding base64: {e}")
        print("   The audio data might be corrupted")
    except wave.Error as e:
        print(f"❌ Error reading WAV file: {e}")
        print("   The audio might not be in WAV format")
    except Exception as e:
        print(f"❌ Unexpected error saving audio: {e}")
        print(f"   Error type: {type(e).__name__}")

def batch_examples():
    """Run multiple generation examples"""
    
    examples = [
        {
            "prompt": "Thunder rumbling in the distance",
            "duration": 5.0,
            "steps": 50
        },
        {
            "prompt": "Gentle rain on window",
            "duration": 10.0,
            "steps": 100
        },
        {
            "prompt": "Dog barking happily",
            "duration": 3.0,
            "steps": 50
        },
        {
            "prompt": "Car engine starting",
            "duration": 4.0,
            "steps": 75
        }
    ]
    
    print("\n" + "=" * 50)
    print("Running batch generation examples")
    print("=" * 50)
    
    results = []
    for i, example in enumerate(examples, 1):
        print(f"\nExample {i}/{len(examples)}")
        result = generate_sound(**example)
        results.append(result)
        
        # Small delay between requests
        if i < len(examples):
            import time
            time.sleep(2)
    
    # Summary
    successful = sum(1 for r in results if r and r.get('success'))
    print("\n" + "=" * 50)
    print(f"Summary: {successful}/{len(examples)} generations successful")

if __name__ == "__main__":
    print("Text-to-SFX API - Single Generation Example")
    print("=" * 50)
    
    # Example 1: Simple generation
    generate_sound(
        prompt="Ocean waves crashing on beach",
        duration=8.0,
        steps=100,
        cfg=7.0
    )
    
    # Example 2: With specific seed for reproducibility
    # generate_sound(
    #     prompt="Birds chirping in forest",
    #     duration=5.0,
    #     steps=100,
    #     cfg=7.0,
    #     seed=42
    # )
    
    # Uncomment to run batch examples
    # batch_examples()