#!/usr/bin/env python3
"""
Example: Get supported languages
Endpoint: GET /api/v1/languages
"""

import requests
import json

# API configuration
API_URL = "http://localhost:8765"
LANGUAGES_ENDPOINT = "/api/v1/languages"

# Language names mapping
LANGUAGE_NAMES = {
    'en': 'English',
    'zh': 'Chinese',
    'de': 'German',
    'es': 'Spanish',
    'ru': 'Russian',
    'ko': 'Korean',
    'fr': 'French',
    'ja': 'Japanese',
    'pt': 'Portuguese',
    'tr': 'Turkish',
    'pl': 'Polish',
    'ca': 'Catalan',
    'nl': 'Dutch',
    'ar': 'Arabic',
    'sv': 'Swedish',
    'it': 'Italian',
    'id': 'Indonesian',
    'hi': 'Hindi',
    'fi': 'Finnish',
    'vi': 'Vietnamese',
    'he': 'Hebrew',
    'uk': 'Ukrainian',
    'el': 'Greek',
    'ms': 'Malay',
    'cs': 'Czech',
    'ro': 'Romanian',
    'da': 'Danish',
    'hu': 'Hungarian',
    'ta': 'Tamil',
    'no': 'Norwegian',
    'th': 'Thai',
    'ur': 'Urdu',
    'hr': 'Croatian',
    'bg': 'Bulgarian',
    'lt': 'Lithuanian',
    'la': 'Latin',
    'mi': 'Maori',
    'ml': 'Malayalam',
    'cy': 'Welsh',
    'sk': 'Slovak',
    'te': 'Telugu',
    'fa': 'Persian',
    'lv': 'Latvian',
    'bn': 'Bengali',
    'sr': 'Serbian',
    'az': 'Azerbaijani',
    'sl': 'Slovenian',
    'kn': 'Kannada',
    'et': 'Estonian',
    'mk': 'Macedonian',
    'br': 'Breton',
    'eu': 'Basque',
    'is': 'Icelandic',
    'hy': 'Armenian',
    'ne': 'Nepali',
    'mn': 'Mongolian',
    'bs': 'Bosnian',
    'kk': 'Kazakh',
    'sq': 'Albanian',
    'sw': 'Swahili',
    'gl': 'Galician',
    'mr': 'Marathi',
    'pa': 'Punjabi',
    'si': 'Sinhala',
    'km': 'Khmer',
    'sn': 'Shona',
    'yo': 'Yoruba',
    'so': 'Somali',
    'af': 'Afrikaans',
    'oc': 'Occitan',
    'ka': 'Georgian',
    'be': 'Belarusian',
    'tg': 'Tajik',
    'sd': 'Sindhi',
    'gu': 'Gujarati',
    'am': 'Amharic',
    'yi': 'Yiddish',
    'lo': 'Lao',
    'uz': 'Uzbek',
    'fo': 'Faroese',
    'ht': 'Haitian Creole',
    'ps': 'Pashto',
    'tk': 'Turkmen',
    'nn': 'Norwegian Nynorsk',
    'mt': 'Maltese',
    'sa': 'Sanskrit',
    'lb': 'Luxembourgish',
    'my': 'Myanmar',
    'bo': 'Tibetan',
    'tl': 'Tagalog',
    'mg': 'Malagasy',
    'as': 'Assamese',
    'tt': 'Tatar',
    'haw': 'Hawaiian',
    'ln': 'Lingala',
    'ha': 'Hausa',
    'ba': 'Bashkir',
    'jw': 'Javanese',
    'su': 'Sundanese'
}

def get_languages():
    """Get list of supported languages"""
    
    try:
        # Send GET request to languages endpoint
        response = requests.get(f"{API_URL}{LANGUAGES_ENDPOINT}")
        
        # Check if request was successful
        if response.status_code == 200:
            data = response.json()
            languages = data.get('languages', [])
            
            print("✅ Supported Languages Retrieved")
            print("=" * 50)
            print(f"Total languages supported: {len(languages)}")
            print("\nLanguage Codes and Names:")
            print("-" * 50)
            
            # Group languages by region/family for better display
            regions = {
                'European': ['en', 'de', 'fr', 'es', 'it', 'pt', 'nl', 'pl', 'ru', 'uk', 
                            'cs', 'da', 'fi', 'el', 'hu', 'no', 'nn', 'sv', 'ro', 'bg',
                            'hr', 'sr', 'sk', 'sl', 'et', 'lv', 'lt', 'mk', 'sq', 'is'],
                'Asian': ['zh', 'ja', 'ko', 'hi', 'ur', 'bn', 'ta', 'te', 'ml', 'th',
                         'vi', 'id', 'ms', 'tl', 'my', 'km', 'lo', 'ne', 'si', 'mn',
                         'kn', 'gu', 'pa', 'as'],
                'Middle Eastern': ['ar', 'he', 'fa', 'tr', 'az', 'ka', 'hy', 'ps', 'sd'],
                'African': ['sw', 'yo', 'ha', 'am', 'so', 'sn', 'af', 'mg', 'ln'],
                'Other': []
            }
            
            # Categorize languages
            categorized = set()
            for region, codes in regions.items():
                region_langs = [code for code in codes if code in languages]
                if region_langs:
                    print(f"\n{region} Languages:")
                    for code in region_langs:
                        name = LANGUAGE_NAMES.get(code, code.upper())
                        print(f"  {code:3} - {name}")
                        categorized.add(code)
            
            # Any uncategorized languages
            uncategorized = [code for code in languages if code not in categorized]
            if uncategorized:
                print(f"\nOther Languages:")
                for code in uncategorized:
                    name = LANGUAGE_NAMES.get(code, code.upper())
                    print(f"  {code:3} - {name}")
            
            return languages
        else:
            print(f"❌ Failed to get languages: Status {response.status_code}")
            print(f"Response: {response.text}")
            return None
            
    except requests.exceptions.ConnectionError:
        print("❌ Could not connect to API. Make sure it's running on port 8765")
        return None
    except Exception as e:
        print(f"❌ Error: {e}")
        return None

def check_language_support(language_code: str):
    """Check if a specific language is supported"""
    
    print(f"\n🔍 Checking support for language: {language_code}")
    print("-" * 50)
    
    try:
        response = requests.get(f"{API_URL}{LANGUAGES_ENDPOINT}")
        if response.status_code == 200:
            data = response.json()
            languages = data.get('languages', [])
            
            if language_code in languages:
                name = LANGUAGE_NAMES.get(language_code, 'Unknown')
                print(f"✅ '{language_code}' ({name}) is supported!")
                
                # Provide usage example
                print(f"\nUsage example:")
                print(f"  language='{language_code}' in your alignment request")
                
                return True
            else:
                print(f"❌ '{language_code}' is not supported")
                
                # Suggest similar languages if possible
                suggestions = []
                for lang in languages:
                    if lang.startswith(language_code[0]):
                        suggestions.append(lang)
                
                if suggestions:
                    print(f"\nDid you mean one of these?")
                    for code in suggestions[:5]:
                        name = LANGUAGE_NAMES.get(code, code.upper())
                        print(f"  {code} - {name}")
                
                return False
        else:
            print("❌ Could not check language support")
            return False
            
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

if __name__ == "__main__":
    print("Whisper Align API - Languages Example")
    print("=" * 50)
    
    # Get all supported languages
    languages = get_languages()
    
    # Check specific language support
    check_language_support('en')  # Should be supported
    check_language_support('xyz')  # Should not be supported