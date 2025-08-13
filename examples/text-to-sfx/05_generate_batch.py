#!/usr/bin/env python3
"""
Example: Generate multiple sound effects in batch
Endpoint: POST /api/v1/generate/batch
"""

import requests
import json
import base64
import time
from typing import List, Optional

# API configuration
API_URL = "http://localhost:9876"
BATCH_ENDPOINT = "/api/v1/generate/batch"

def generate_batch(
    prompts: List[str],
    duration: float = 5.0,
    steps: int = 100,
    cfg_scale: float = 7.0
):
    """
    Generate multiple sound effects in a single batch request
    
    Args:
        prompts: List of text descriptions
        duration: Audio length in seconds (same for all)
        steps: Number of inference steps (same for all)
        cfg_scale: Guidance scale (same for all)
    """
    
    # Prepare request payload
    payload = {
        "prompts": prompts,
        "duration": duration,
        "steps": steps,
        "cfg_scale": cfg_scale
    }
    
    print(f"🎵 Generating batch of {len(prompts)} sounds")
    print(f"   Duration: {duration}s, Steps: {steps}, CFG: {cfg_scale}")
    print("-" * 50)
    
    for i, prompt in enumerate(prompts, 1):
        print(f"   {i}. {prompt}")
    print("-" * 50)
    
    try:
        # Send POST request
        start_time = time.time()
        response = requests.post(
            f"{API_URL}{BATCH_ENDPOINT}",
            json=payload,
            timeout=300  # 5 minute timeout for batch
        )
        elapsed = time.time() - start_time
        
        # Check if request was successful
        if response.status_code == 200:
            data = response.json()
            
            print(f"\n✅ Batch processing completed in {elapsed:.2f}s")
            print("=" * 50)
            
            # Process results
            results = data.get('results', [])
            successful = 0
            failed = 0
            
            for i, result in enumerate(results):
                prompt = prompts[i] if i < len(prompts) else "Unknown"
                
                if result.get('success'):
                    successful += 1
                    print(f"✅ [{i+1}] '{prompt[:40]}...'")
                    print(f"     Generation time: {result.get('generation_time', 0):.2f}s")
                    print(f"     Seed: {result.get('seed_used', 'N/A')}")
                    
                    # Save audio if present
                    audio_data = result.get('audio_data')
                    if audio_data:
                        save_batch_audio(audio_data, prompt, i+1)
                else:
                    failed += 1
                    error = result.get('error', 'Unknown error')
                    print(f"❌ [{i+1}] '{prompt[:40]}...' - {error}")
            
            # Summary
            print("\n" + "=" * 50)
            print(f"Batch Summary:")
            print(f"  Successful: {successful}/{len(prompts)}")
            print(f"  Failed: {failed}/{len(prompts)}")
            print(f"  Total time: {data.get('total_time', elapsed):.2f}s")
            print(f"  Avg time per sound: {data.get('total_time', elapsed) / len(prompts):.2f}s")
            
            return data
        else:
            print(f"❌ Request failed: Status {response.status_code}")
            print(f"Response: {response.text}")
            return None
            
    except requests.exceptions.Timeout:
        print("❌ Request timed out (batch generation took too long)")
        return None
    except requests.exceptions.ConnectionError:
        print("❌ Could not connect to API. Make sure it's running on port 9876")
        return None
    except Exception as e:
        print(f"❌ Error: {e}")
        return None

def save_batch_audio(audio_base64: str, prompt: str, index: int):
    """Save audio from batch generation"""
    
    try:
        # Decode base64 audio
        audio_bytes = base64.b64decode(audio_base64)
        
        # Create filename
        safe_prompt = "".join(c for c in prompt[:20] if c.isalnum() or c == ' ').replace(' ', '_')
        filename = f"batch_{index:02d}_{safe_prompt}.wav"
        
        # Save to file
        with open(filename, 'wb') as f:
            f.write(audio_bytes)
        
        print(f"     💾 Saved: {filename}")
        
    except Exception as e:
        print(f"     ❌ Error saving audio: {e}")

def example_themed_batch():
    """Generate a themed collection of sounds"""
    
    print("\n" + "=" * 50)
    print("Example: Generating Nature Sounds Collection")
    print("=" * 50)
    
    nature_sounds = [
        "Gentle stream flowing over rocks",
        "Wind rustling through trees",
        "Birds singing at dawn",
        "Rain falling on leaves",
        "Thunder in the distance"
    ]
    
    generate_batch(
        prompts=nature_sounds,
        duration=6.0,
        steps=75,
        cfg_scale=7.5
    )

def example_quick_batch():
    """Generate quick sound effects with lower quality"""
    
    print("\n" + "=" * 50)
    print("Example: Quick Generation (Lower Quality)")
    print("=" * 50)
    
    quick_sounds = [
        "Door knock",
        "Phone ring",
        "Bell ding"
    ]
    
    generate_batch(
        prompts=quick_sounds,
        duration=2.0,
        steps=20,  # Fewer steps for faster generation
        cfg_scale=5.0
    )

def compare_quality_settings():
    """Compare different quality settings for the same prompt"""
    
    print("\n" + "=" * 50)
    print("Example: Quality Comparison")
    print("=" * 50)
    
    test_prompt = "Clock ticking"
    
    # Test different quality levels
    quality_tests = [
        {"prompts": [f"{test_prompt} (draft)"], "steps": 20, "cfg_scale": 5.0},
        {"prompts": [f"{test_prompt} (normal)"], "steps": 50, "cfg_scale": 7.0},
        {"prompts": [f"{test_prompt} (high)"], "steps": 100, "cfg_scale": 8.0},
        {"prompts": [f"{test_prompt} (max)"], "steps": 200, "cfg_scale": 10.0}
    ]
    
    for settings in quality_tests:
        print(f"\nTesting: Steps={settings['steps']}, CFG={settings['cfg_scale']}")
        generate_batch(
            prompts=settings["prompts"],
            duration=3.0,
            steps=settings["steps"],
            cfg_scale=settings["cfg_scale"]
        )
        time.sleep(2)  # Delay between tests

if __name__ == "__main__":
    print("Text-to-SFX API - Batch Generation Example")
    print("=" * 50)
    
    # Example 1: Simple batch
    generate_batch(
        prompts=[
            "Cat meowing",
            "Dog barking",
            "Horse neighing"
        ],
        duration=3.0,
        steps=50,
        cfg_scale=7.0
    )
    
    # Uncomment to run other examples:
    # example_themed_batch()
    # example_quick_batch()
    # compare_quality_settings()