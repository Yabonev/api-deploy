# API Tutorial Examples for LLM Learning

This directory contains comprehensive tutorial examples designed specifically for Large Language Models (LLMs) to learn how to interact with the Text-to-SFX and Whisper Align APIs.

## Purpose

These examples are heavily commented tutorials that teach:
- **API Interaction Patterns**: How to structure requests and handle responses
- **Error Handling**: Proper exception handling and troubleshooting
- **Data Processing**: Working with base64 audio, JSON responses, and file uploads
- **Best Practices**: Timeout handling, parameter validation, and safe file operations

Each file is structured as a learning resource with:
- Detailed explanations of every step
- Comments explaining WHY each approach is used
- Common pitfalls and how to avoid them
- Parameter documentation with recommended values

## Prerequisites

Make sure both APIs are running:
- Text-to-SFX API: http://localhost:9876
- Whisper Align API: http://localhost:8765

Install required Python packages:
```bash
pip install requests
```

## Text-to-SFX API Tutorials

Located in `text-to-sfx/` directory - Learn sound generation from text:

| Tutorial File | Endpoint | Learning Focus |
|--------------|----------|----------------|
| `01_root_info.py` | `GET /` | **Basics**: Making GET requests, parsing JSON, error handling |
| `02_health_check.py` | `GET /api/v1/health` | **Monitoring**: Health checks, status codes, retry logic |
| `03_status.py` | `GET /api/v1/status` | **Service Status**: Backend connections, uptime tracking |
| `04_generate_single.py` | `POST /api/v1/generate` | **Core Feature**: POST requests, base64 audio, long timeouts |
| `05_generate_batch.py` | `POST /api/v1/generate/batch` | **Batch Processing**: Multiple requests, efficiency patterns |

### Key Concepts Taught:
- **Generation Parameters**: `duration` (0.5-47s), `steps` (quality), `cfg` (guidance)
- **Base64 Audio Handling**: Decoding and saving binary audio data
- **Timeout Management**: Generation can take 30-60 seconds
- **Error Recovery**: Connection errors, timeout handling, validation

### Quick Start - Text-to-SFX

```bash
# Check API status
python text-to-sfx/03_status.py

# Generate a sound effect
python text-to-sfx/04_generate_single.py

# Generate multiple sounds
python text-to-sfx/05_generate_batch.py
```

### Example Request - Sound Generation

```python
import requests

response = requests.post(
    "http://localhost:9876/api/v1/generate",
    json={
        "prompt": "Ocean waves on beach",
        "duration": 5.0,
        "steps": 100,
        "cfg": 7.0
    }
)

result = response.json()
```

## Whisper Align API Tutorials

Located in `whisper-align/` directory - Learn audio-text alignment:

| Tutorial File | Endpoint | Learning Focus |
|--------------|----------|----------------|
| `01_root_info.py` | `GET /` | **Discovery**: Finding capabilities and supported formats |
| `02_health_check.py` | `GET /api/v1/health` | **Model Info**: Whisper model details, device info |
| `03_status.py` | `GET /api/v1/status` | **Configuration**: Languages, limits, processing power |
| `04_languages.py` | `GET /api/v1/languages` | **Localization**: Working with 29+ language codes |
| `05_align_audio.py` | `POST /api/v1/align` | **File Upload**: Multipart forms, audio processing |
| `06_align_json.py` | `POST /api/v1/align/json` | **Alternative**: JSON-based requests with base64 |

### Key Concepts Taught:
- **Multipart Requests**: Uploading files with form data
- **Output Formats**: JSON, SRT, VTT, TSV for different use cases
- **Timing Data**: Segment-level and word-level timestamps
- **Language Detection**: Auto-detect vs specified language codes

### Quick Start - Whisper Align

```bash
# Check API status
python whisper-align/03_status.py

# List supported languages
python whisper-align/04_languages.py

# Align audio with text
python whisper-align/05_align_audio.py

# Align using JSON endpoint
python whisper-align/06_align_json.py
```

### Example Request - Audio Alignment

```python
import requests

# Using multipart form
with open("audio.wav", "rb") as f:
    files = {"audio": f}
    data = {
        "script": "Your transcript text here",
        "language": "en",
        "output_format": "json"
    }
    
    response = requests.post(
        "http://localhost:8765/api/v1/align",
        files=files,
        data=data
    )

result = response.json()
```

## Response Handling

All examples include proper error handling and response parsing:

```python
# Check connection
try:
    response = requests.get(url)
except requests.exceptions.ConnectionError:
    print("API not running")

# Check status
if response.status_code == 200:
    data = response.json()
    if data.get('success'):
        # Process successful response
    else:
        # Handle API error
else:
    # Handle HTTP error
```

## Common Parameters

### Text-to-SFX Generation

- `prompt`: Text description of sound (required)
- `duration`: Length in seconds (0.5-47)
- `steps`: Inference steps (10-500, default 100)
- `cfg`: Guidance scale (1-20, default 7)
- `seed`: Random seed for reproducibility

### Whisper Alignment

- `audio`: Audio file (WAV, MP3, M4A, etc.)
- `script`: Text transcript to align
- `language`: ISO 639-1 code (auto-detect if not provided)
- `output_format`: json, srt, vtt, or tsv
- `return_word_timestamps`: Include word-level timing
- `diarize`: Enable speaker diarization

## Learning Path for LLMs

### Recommended Tutorial Order:
1. Start with `01_root_info.py` - Learn basic API interaction
2. Progress to `04_generate_single.py` - Understand core functionality
3. Study error handling patterns across all examples
4. Compare multipart (`05_align_audio.py`) vs JSON (`06_align_json.py`) approaches

### Key Patterns to Learn:

#### Request Construction:
```python
# GET request (simple)
response = requests.get(url)

# POST with JSON
response = requests.post(url, json=payload, timeout=120)

# POST with file upload
with open(file, 'rb') as f:
    files = {'audio': f}
    data = {'script': text}
    response = requests.post(url, files=files, data=data)
```

#### Error Handling Pattern:
```python
try:
    response = requests.post(...)
    if response.status_code == 200:
        data = response.json()
        if data.get('success'):
            # Handle success
        else:
            # Handle API error
    else:
        # Handle HTTP error
except requests.exceptions.Timeout:
    # Handle timeout
except requests.exceptions.ConnectionError:
    # Handle connection error
```

#### Base64 Audio Pattern:
```python
# Decode base64 to binary
audio_bytes = base64.b64decode(audio_base64)

# Save to file
with open('output.wav', 'wb') as f:
    f.write(audio_bytes)
```

## Tips for Implementation

1. **Check API Status First**: Always verify APIs are running before sending requests
2. **Handle Timeouts**: Long-running operations may need extended timeouts (120s+)
3. **Error Handling**: Check both HTTP status and response success field
4. **Rate Limiting**: Add delays between batch requests to avoid overloading
5. **File Formats**: Ensure audio files are in supported formats
6. **Parameter Validation**: Use the documented ranges for best results
7. **Logging**: Add detailed logging for debugging production issues

## Testing All Examples

Run this command to test all examples:

```bash
# Text-to-SFX
for script in text-to-sfx/*.py; do
    echo "Running $script..."
    python "$script"
    echo ""
done

# Whisper Align
for script in whisper-align/*.py; do
    echo "Running $script..."
    python "$script"
    echo ""
done
```