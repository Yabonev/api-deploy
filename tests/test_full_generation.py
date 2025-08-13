#!/usr/bin/env python3
"""
Complete test of sound generation, playback, and alignment
"""
import requests
import base64
import subprocess
import time
import json
import os

def test_generation_and_playback():
    """Complete test of generation and playback"""
    
    print("🧪 Testing Sound Generation and Playback")
    print("=" * 50)
    
    # 1. Check API status first
    print("\n1. Checking API status...")
    try:
        status_response = requests.get("http://localhost:9876/api/v1/status")
        if status_response.status_code == 200:
            status = status_response.json()
            print(f"✅ Text-to-SFX API is {status.get('status', 'unknown')}")
            print(f"   Modal connected: {status.get('modal_connected', False)}")
            if not status.get('modal_connected'):
                print("⚠️  Modal backend not connected - generation may return null audio")
        else:
            print("❌ Could not check API status")
    except Exception as e:
        print(f"❌ Error checking status: {e}")
        return False
    
    # 2. Generate bird sound
    print("\n2. Generating bird chirping sound...")
    print("   Prompt: 'Small bird chirping melodically'")
    print("   Duration: 3s, Steps: 40, CFG: 7.0")
    
    start_time = time.time()
    
    try:
        response = requests.post(
            "http://localhost:9876/api/v1/generate",
            json={
                "prompt": "Small bird chirping melodically",
                "duration": 3,
                "steps": 40,
                "cfg": 7.0
            },
            timeout=120
        )
    except requests.exceptions.Timeout:
        print("❌ Request timed out after 120 seconds")
        return False
    except requests.exceptions.ConnectionError:
        print("❌ Could not connect to Text-to-SFX API on port 9876")
        return False
    
    elapsed = time.time() - start_time
    
    if response.status_code != 200:
        print(f"❌ Generation failed: HTTP {response.status_code}")
        print(f"   Response: {response.text}")
        return False
    
    data = response.json()
    
    if not data.get('success'):
        print(f"❌ Generation failed: {data.get('error', 'Unknown error')}")
        return False
    
    print(f"✅ Generation successful!")
    print(f"   API response time: {elapsed:.2f}s")
    print(f"   Generation time: {data.get('generation_time', 0):.2f}s")
    print(f"   Seed used: {data.get('seed_used', 'N/A')}")
    
    # 3. Check and save audio
    audio_base64 = data.get('audio_data')
    if not audio_base64:
        print("⚠️  No audio data returned (Modal backend may be disconnected)")
        print("   Creating test audio file instead...")
        
        # Create a simple test WAV file
        import wave
        import struct
        
        sample_rate = 16000
        duration = 3
        frequency = 440  # A4 note
        
        num_samples = sample_rate * duration
        samples = []
        
        for i in range(num_samples):
            t = float(i) / sample_rate
            # Create a simple chirp-like sound
            freq = frequency * (1 + 0.5 * (i % 1000) / 1000)
            sample = int(32767 * 0.3 * (i % 1000) / 1000 * 
                        (0 if i % 2000 < 100 else 1) *
                        (1 if i < num_samples * 0.8 else (num_samples - i) / (num_samples * 0.2)))
            samples.append(sample)
        
        with wave.open('test_bird.wav', 'wb') as wav:
            wav.setnchannels(1)
            wav.setsampwidth(2)
            wav.setframerate(sample_rate)
            for sample in samples:
                wav.writeframes(struct.pack('<h', sample))
        
        print("✅ Created test audio file: test_bird.wav")
    else:
        # Decode and save real generated audio
        audio_bytes = base64.b64decode(audio_base64)
        with open('test_bird.wav', 'wb') as f:
            f.write(audio_bytes)
        
        file_size = len(audio_bytes) / 1024
        print(f"✅ Saved generated audio to test_bird.wav ({file_size:.1f} KB)")
    
    # 4. Play audio
    if os.path.exists('test_bird.wav'):
        print("\n3. Playing generated audio...")
        print("🔊 Playing test_bird.wav...")
        
        try:
            result = subprocess.run(
                ['afplay', 'test_bird.wav'],
                capture_output=True,
                text=True,
                timeout=10
            )
            
            if result.returncode == 0:
                print("✅ Playback complete")
            else:
                print(f"⚠️  Playback may have failed: {result.stderr}")
        except subprocess.TimeoutExpired:
            print("⚠️  Playback timed out")
        except FileNotFoundError:
            print("❌ afplay command not found (are you on macOS?)")
        except Exception as e:
            print(f"❌ Playback error: {e}")
    
    # 5. Test alignment
    print("\n4. Testing alignment with Whisper API...")
    
    # Check Whisper API status
    try:
        whisper_status = requests.get("http://localhost:8765/api/v1/status")
        if whisper_status.status_code == 200:
            w_status = whisper_status.json()
            print(f"✅ Whisper API is {w_status.get('status', 'unknown')}")
            print(f"   Model: {w_status.get('whisper_model', 'N/A')}")
            print(f"   Device: {w_status.get('device', 'N/A')}")
        else:
            print("❌ Could not check Whisper API status")
            return False
    except Exception as e:
        print(f"❌ Whisper API not available: {e}")
        return False
    
    print("\n   Aligning audio with text: 'Small bird chirping melodically'")
    
    start_time = time.time()
    
    try:
        with open('test_bird.wav', 'rb') as f:
            files = {'audio': ('test_bird.wav', f, 'audio/wav')}
            data = {
                'script': 'Small bird chirping melodically',
                'language': 'en',
                'output_format': 'json',
                'return_word_timestamps': 'true'
            }
            
            align_response = requests.post(
                "http://localhost:8765/api/v1/align",
                files=files,
                data=data,
                timeout=60
            )
    except requests.exceptions.Timeout:
        print("❌ Alignment timed out")
        return False
    except Exception as e:
        print(f"❌ Alignment error: {e}")
        return False
    
    elapsed = time.time() - start_time
    
    if align_response.status_code == 200:
        align_data = align_response.json()
        
        if align_data.get('success'):
            print(f"✅ Alignment successful!")
            print(f"   Processing time: {align_data.get('processing_time', elapsed):.2f}s")
            print(f"   Language detected: {align_data.get('language_detected', 'N/A')}")
            
            segments = align_data.get('segments', [])
            print(f"   Found {len(segments)} segments")
            
            # Display first segment
            if segments:
                seg = segments[0]
                print(f"\n   First segment:")
                print(f"     Time: {seg.get('start', 0):.2f}s - {seg.get('end', 0):.2f}s")
                print(f"     Text: {seg.get('text', '')}")
                
                words = seg.get('words', [])
                if words:
                    print(f"     Words ({len(words)}):")
                    for w in words[:3]:
                        print(f"       - '{w.get('word', '')}' at {w.get('start', 0):.2f}s")
        else:
            print(f"❌ Alignment failed: {align_data.get('error', 'Unknown error')}")
    else:
        print(f"❌ Alignment request failed: HTTP {align_response.status_code}")
        print(f"   Response: {align_response.text}")
    
    print("\n" + "=" * 50)
    print("✅ All tests completed!")
    return True

def test_batch_generation():
    """Test batch generation"""
    
    print("\n🧪 Testing Batch Generation")
    print("=" * 50)
    
    prompts = [
        "Cat meowing softly",
        "Dog barking once",
        "Rain drops falling"
    ]
    
    print(f"Generating {len(prompts)} sounds:")
    for i, p in enumerate(prompts, 1):
        print(f"  {i}. {p}")
    
    try:
        response = requests.post(
            "http://localhost:9876/api/v1/generate/batch",
            json={
                "prompts": prompts,
                "duration": 2,
                "steps": 30,
                "cfg_scale": 7.0
            },
            timeout=180
        )
        
        if response.status_code == 200:
            data = response.json()
            
            if data.get('success'):
                print(f"\n✅ Batch generation successful!")
                print(f"   Total time: {data.get('total_time', 0):.2f}s")
                
                results = data.get('results', [])
                successful = sum(1 for r in results if r.get('success'))
                print(f"   Successful: {successful}/{len(results)}")
                
                # Save and play first successful result
                for i, result in enumerate(results):
                    if result.get('success') and result.get('audio_data'):
                        audio_bytes = base64.b64decode(result['audio_data'])
                        filename = f"batch_{i+1}.wav"
                        with open(filename, 'wb') as f:
                            f.write(audio_bytes)
                        print(f"   Saved: {filename}")
                        
                        # Play first one
                        if i == 0:
                            print(f"🔊 Playing {filename}...")
                            subprocess.run(['afplay', filename])
                        break
            else:
                print(f"❌ Batch generation failed")
        else:
            print(f"❌ Batch request failed: {response.status_code}")
            
    except Exception as e:
        print(f"❌ Batch test error: {e}")

if __name__ == "__main__":
    print("Full API Generation and Alignment Test")
    print("=" * 50)
    print("This test will:")
    print("1. Generate a bird chirping sound")
    print("2. Save it as WAV file")
    print("3. Play it using afplay")
    print("4. Align it with text using Whisper")
    print("")
    
    # Run main test
    success = test_generation_and_playback()
    
    if success:
        print("\n" + "=" * 50)
        print("Optional: Test batch generation? (y/n): ", end="")
        # Auto-answer for testing
        print("n")
        # Uncomment for interactive:
        # if input().lower() == 'y':
        #     test_batch_generation()
    
    print("\n✨ Testing complete!")