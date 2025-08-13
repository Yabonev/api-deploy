# Generation Endpoints Test Cases

## Test Case 1: Text-to-SFX Sound Generation
**Purpose:** Verify sound effect generation from text prompt

### Arrange
- Text-to-SFX API running on port 9876
- Modal backend connected (check with status endpoint)

### Act
```bash
# Step 1: Check API is ready
curl http://localhost:9876/api/v1/status | jq .modal_connected

# Step 2: Generate bird chirping sound
curl -X POST http://localhost:9876/api/v1/generate \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "Bird chirping happily in the morning",
    "duration": 3,
    "steps": 50,
    "cfg": 7.0
  }' > bird_response.json

# Step 3: Extract audio data
cat bird_response.json | jq -r .audio_data > bird_audio_base64.txt

# Step 4: Decode base64 to WAV
base64 -d < bird_audio_base64.txt > bird_chirping.wav

# Step 5: Play the generated sound
afplay bird_chirping.wav
```

### Assert
- API returns success: true
- audio_data field contains base64 encoded data
- generation_time is reported (expect 10-30 seconds)
- seed_used is returned for reproducibility
- WAV file plays bird chirping sounds

---

## Test Case 2: Batch Sound Generation
**Purpose:** Test generating multiple sounds at once

### Arrange
- Text-to-SFX API running
- Prepare multiple sound prompts

### Act
```bash
# Generate batch of nature sounds
curl -X POST http://localhost:9876/api/v1/generate/batch \
  -H "Content-Type: application/json" \
  -d '{
    "prompts": [
      "Small bird chirping",
      "Rain drops falling",
      "Wind blowing gently"
    ],
    "duration": 2,
    "steps": 30,
    "cfg_scale": 7.0
  }' > batch_response.json

# Process each result
cat batch_response.json | jq -r '.results[0].audio_data' | base64 -d > sound1.wav
cat batch_response.json | jq -r '.results[1].audio_data' | base64 -d > sound2.wav
cat batch_response.json | jq -r '.results[2].audio_data' | base64 -d > sound3.wav

# Play each sound
afplay sound1.wav
afplay sound2.wav
afplay sound3.wav
```

### Assert
- All 3 sounds generated successfully
- Each has unique audio_data
- Total generation time is reported
- Each sound plays correctly

---

## Test Case 3: Whisper Alignment with Real Audio
**Purpose:** Test aligning generated audio with its prompt text

### Arrange
- Whisper Align API running on port 8765
- Use previously generated bird_chirping.wav

### Act
```bash
# Step 1: Create a test script
echo "A bird is chirping happily in the morning sunshine." > test_script.txt

# Step 2: Align the audio with script
curl -X POST http://localhost:8765/api/v1/align \
  -F "audio=@bird_chirping.wav" \
  -F "script=A bird is chirping happily in the morning sunshine." \
  -F "language=en" \
  -F "output_format=json" \
  -F "return_word_timestamps=true" > alignment_result.json

# Step 3: View alignment segments
cat alignment_result.json | jq '.segments'

# Step 4: Generate SRT subtitles
curl -X POST http://localhost:8765/api/v1/align \
  -F "audio=@bird_chirping.wav" \
  -F "script=A bird is chirping happily in the morning sunshine." \
  -F "output_format=srt" > subtitles.srt

cat subtitles.srt
```

### Assert
- Alignment returns success: true
- Segments array contains timing information
- Word timestamps are included
- SRT file has proper subtitle format
- Processing time is under 10 seconds

---

## Test Case 4: End-to-End Generation and Alignment
**Purpose:** Generate sound, then align it with its prompt

### Arrange
- Both APIs running

### Act
```bash
# Step 1: Generate a sound with specific prompt
PROMPT="Dog barking loudly three times"

curl -X POST http://localhost:9876/api/v1/generate \
  -H "Content-Type: application/json" \
  -d "{
    \"prompt\": \"$PROMPT\",
    \"duration\": 4,
    \"steps\": 50,
    \"cfg\": 7.0
  }" > dog_response.json

# Step 2: Extract and save audio
cat dog_response.json | jq -r .audio_data | base64 -d > dog_barking.wav

# Step 3: Play to verify
afplay dog_barking.wav

# Step 4: Align with original prompt
curl -X POST http://localhost:8765/api/v1/align \
  -F "audio=@dog_barking.wav" \
  -F "script=$PROMPT" \
  -F "output_format=json" > dog_alignment.json

# Step 5: Check alignment quality
cat dog_alignment.json | jq '.segments[0]'
```

### Assert
- Sound generation successful
- Audio plays dog barking sounds
- Alignment processes without error
- Segments match the prompt text

---

## Test Case 5: Error Handling
**Purpose:** Test error conditions

### Act & Assert

1. **Invalid duration:**
```bash
curl -X POST http://localhost:9876/api/v1/generate \
  -H "Content-Type: application/json" \
  -d '{"prompt": "test", "duration": 100}' 
# Should return error about duration limit (max 47)
```

2. **Missing prompt:**
```bash
curl -X POST http://localhost:9876/api/v1/generate \
  -H "Content-Type: application/json" \
  -d '{"duration": 5}'
# Should return error about missing prompt
```

3. **Unsupported audio format:**
```bash
echo "test" > test.txt
curl -X POST http://localhost:8765/api/v1/align \
  -F "audio=@test.txt" \
  -F "script=test"
# Should return error about invalid audio format
```

---

## Python Test Script

```python
#!/usr/bin/env python3
import requests
import base64
import subprocess
import time
import json

def test_generation_and_playback():
    """Complete test of generation and playback"""
    
    print("🧪 Testing Sound Generation and Playback")
    print("=" * 50)
    
    # 1. Generate bird sound
    print("1. Generating bird chirping sound...")
    response = requests.post(
        "http://localhost:9876/api/v1/generate",
        json={
            "prompt": "Small bird chirping melodically",
            "duration": 3,
            "steps": 40,
            "cfg": 7.0
        }
    )
    
    if response.status_code != 200:
        print(f"❌ Generation failed: {response.status_code}")
        return False
    
    data = response.json()
    if not data.get('success'):
        print(f"❌ Generation failed: {data.get('error')}")
        return False
    
    print(f"✅ Generated in {data.get('generation_time', 0):.2f}s")
    
    # 2. Save audio
    audio_base64 = data.get('audio_data')
    if not audio_base64:
        print("❌ No audio data returned")
        return False
    
    audio_bytes = base64.b64decode(audio_base64)
    with open('test_bird.wav', 'wb') as f:
        f.write(audio_bytes)
    print("✅ Saved to test_bird.wav")
    
    # 3. Play audio
    print("🔊 Playing audio...")
    subprocess.run(['afplay', 'test_bird.wav'])
    print("✅ Playback complete")
    
    # 4. Test alignment
    print("\n2. Testing alignment with generated audio...")
    with open('test_bird.wav', 'rb') as f:
        files = {'audio': f}
        data = {
            'script': 'Small bird chirping melodically',
            'language': 'en',
            'output_format': 'json'
        }
        
        align_response = requests.post(
            "http://localhost:8765/api/v1/align",
            files=files,
            data=data
        )
    
    if align_response.status_code == 200:
        align_data = align_response.json()
        if align_data.get('success'):
            print(f"✅ Alignment successful in {align_data.get('processing_time', 0):.2f}s")
            segments = align_data.get('segments', [])
            print(f"   Found {len(segments)} segments")
        else:
            print(f"❌ Alignment failed: {align_data.get('error')}")
    else:
        print(f"❌ Alignment request failed: {align_response.status_code}")
    
    return True

if __name__ == "__main__":
    test_generation_and_playback()
```

---

## Manual Test Steps for Human

1. **Start both APIs**
2. **Run the Python test script:**
   ```bash
   cd /Users/yabo/Documents/Code/api-deploy
   uv run python tests/test_full_generation.py
   ```
3. **Listen to the generated audio** - verify it sounds like the prompt
4. **Check alignment results** - verify timing makes sense
5. **Try different prompts:**
   - "Thunder rumbling in distance"
   - "Cat meowing softly"
   - "Car engine starting"
6. **Test edge cases** with invalid parameters