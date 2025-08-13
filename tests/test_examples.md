# API Examples Test Documentation

## Test Case 1: Text-to-SFX Examples
**Arrange:**
- Text-to-SFX API running on port 9876
- Navigate to api-deploy directory

**Act:**
```bash
uv run python examples/text-to-sfx/01_root_info.py
uv run python examples/text-to-sfx/02_health_check.py
uv run python examples/text-to-sfx/03_status.py
```

**Assert:**
- Each script runs without errors
- API information is displayed correctly
- Health status shows "healthy"
- Status shows Modal connection status

## Test Case 2: Whisper Align Examples
**Arrange:**
- Whisper Align API running on port 8765
- Navigate to api-deploy directory

**Act:**
```bash
uv run python examples/whisper-align/01_root_info.py
uv run python examples/whisper-align/02_health_check.py
uv run python examples/whisper-align/03_status.py
uv run python examples/whisper-align/04_languages.py
```

**Assert:**
- Each script runs without errors
- API information displays supported formats
- Health check shows model and device info
- Languages list shows 29+ supported languages

## Test Case 3: Generation Examples
**Arrange:**
- Both APIs running
- Modal backend connected (for Text-to-SFX)

**Act:**
```bash
# Text-to-SFX generation
uv run python examples/text-to-sfx/04_generate_single.py

# Whisper alignment
uv run python examples/whisper-align/05_align_audio.py
```

**Assert:**
- Generation request is sent successfully
- Response includes generation time and status
- For alignment, test audio file is created
- Alignment results are displayed

## Manual Testing for Human

1. **Verify APIs are running:**
   ```bash
   curl http://localhost:9876/
   curl http://localhost:8765/
   ```

2. **Test all examples:**
   ```bash
   cd /Users/yabo/Documents/Code/api-deploy
   
   # Test Text-to-SFX examples
   for script in examples/text-to-sfx/*.py; do
       echo "Testing: $script"
       uv run python "$script"
       sleep 1
   done
   
   # Test Whisper Align examples
   for script in examples/whisper-align/*.py; do
       echo "Testing: $script"
       uv run python "$script"
       sleep 1
   done
   ```

3. **Verify response handling:**
   - Examples should handle connection errors gracefully
   - Timeouts should be caught and reported
   - Success/failure states should be clearly indicated

## Expected Outputs

### Successful API Info Request:
```
✅ API Information Retrieved Successfully
==================================================
Name: Sound Effects API
Version: 3.0.0
Service: sfx-api
```

### Successful Health Check:
```
✅ Health Check Successful
==================================================
Status: healthy
🟢 API is healthy and ready
```

### Failed Connection:
```
❌ Could not connect to API. Make sure it's running on port XXXX
```