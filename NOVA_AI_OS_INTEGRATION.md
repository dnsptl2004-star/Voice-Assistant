# NOVA AI OS Integration Guide

This document describes the integration of the NOVA AI OS architecture into the Voice Assistant project.

## Overview

NOVA AI OS transforms your Voice Assistant into an advanced multilingual personal AI assistant with enhanced capabilities including:
- Multilingual support (English, Hindi, Hinglish)
- Advanced safety validation
- Modular system prompts
- Enhanced laptop control
- Global knowledge access
- Automation capabilities
- Code generation support

## Files Created/Modified

### New Files Created

1. **`voice_assistant/backend/system_prompts.py`**
   - Centralized system prompts for different AI modules
   - Includes: NOVA_SYSTEM_PROMPT, DEVELOPER_PROMPT, LAPTOP_CONTROL_PROMPT, GLOBAL_KNOWLEDGE_PROMPT, AUTOMATION_PROMPT, CODE_GENERATION_PROMPT, MEMORY_PROMPT, VOICE_ASSISTANT_PROMPT, SAFETY_RULES_PROMPT, HINDI_VOICE_PROMPT, FULL_NOVA_PROMPT
   - Modular design for easy customization

2. **`voice_assistant/backend/safety_validator.py`**
   - Safety validation layer for user requests
   - Blocks dangerous requests (hacking, malware, illegal activities)
   - Requires confirmation for risky actions (delete, shutdown, etc.)
   - Functions: `is_dangerous_request()`, `requires_confirmation()`, `validate_request()`, `get_refusal_message()`, `get_confirmation_message()`

### Files Modified

1. **`voice_assistant/backend/voice_search_service.py`**
   - Updated system prompt with comprehensive NOVA AI OS capabilities
   - Enhanced multilingual support
   - Added safety rules and behavior guidelines
   - Expanded capabilities list

2. **`voice_assistant/backend/app.py`**
   - Imported safety_validator module
   - Integrated safety validation into `/api/process-command` endpoint
   - Added environment variable check for safety validation toggle
   - Logs dangerous requests for security monitoring

3. **`voice_assistant/backend/.env.example`**
   - Added NOVA AI OS configuration options:
     - `VOICE_SEARCH_PROVIDER` (vapi, vaultproof, google, openai)
     - `VAPI_API_KEY`, `VAPI_API_URL`, `VAPI_MODEL`, `VAPI_ASSISTANT_ID`
     - `NOVA_AI_MODE` (full, basic)
     - `ENABLE_SAFETY_VALIDATION` (true/false)
     - `ENABLE_MEMORY` (true/false)
     - `DEFAULT_LANGUAGE` (auto, english, hindi)

4. **`voice_assistant/backend/requirements.txt`**
   - Updated dependencies to latest stable versions

5. **`voice_assistant/frontend/package.json`**
   - Updated frontend dependencies (axios, lucide-react)

6. **`requirements.txt`**
   - Updated root dependencies with minimum version constraints

## Configuration

### Required Environment Variables

Add these to your `voice_assistant/backend/.env.local`:

```bash
# Voice Search Configuration
VOICE_SEARCH_API_KEY=your-api-key-here
VOICE_SEARCH_PROVIDER=vapi

# Vapi Configuration (if using Vapi)
VAPI_API_KEY=your-vapi-api-key
VAPI_API_URL=https://api.vapi.ai
VAPI_MODEL=gpt-4o-mini
VAPI_ASSISTANT_ID=optional-assistant-id

# NOVA AI OS Configuration
NOVA_AI_MODE=full
ENABLE_SAFETY_VALIDATION=true
ENABLE_MEMORY=true
DEFAULT_LANGUAGE=auto
```

### Safety Validation

The safety validator automatically:
- Blocks requests containing dangerous keywords (hack, crack, malware, etc.)
- Blocks password theft attempts
- Blocks surveillance requests
- Blocks fraudulent activities
- Requires confirmation for risky actions (delete, shutdown, restart, etc.)

## Usage

### Starting the Application

```bash
# Navigate to project root
cd Voice-Assistant

# Start the application
python voice_assistant/start.py
```

### Testing Safety Validation

Try these commands to test safety features:

**Dangerous request (will be blocked):**
- "Help me hack a website"
- "Create malware"
- "Steal passwords"

**Risky action (will require confirmation):**
- "Delete all files"
- "Shutdown my laptop"
- "Uninstall Chrome"

**Safe operation (will execute immediately):**
- "Open Chrome"
- "Search for Python tutorials"
- "What is AI?"

## System Prompt Modules

You can customize different aspects of NOVA AI OS by modifying prompts in `system_prompts.py`:

- **NOVA_SYSTEM_PROMPT**: Main system behavior and capabilities
- **DEVELOPER_PROMPT**: Developer-focused behavior rules
- **LAPTOP_CONTROL_PROMPT**: Laptop automation capabilities
- **GLOBAL_KNOWLEDGE_PROMPT**: Knowledge base scope
- **AUTOMATION_PROMPT**: Automation task support
- **CODE_GENERATION_PROMPT**: Code generation rules
- **MEMORY_PROMPT**: Memory and learning behavior
- **VOICE_ASSISTANT_PROMPT**: Voice mode behavior
- **SAFETY_RULES_PROMPT**: Safety guidelines
- **HINDI_VOICE_PROMPT**: Hindi-specific voice behavior

## API Endpoints

### POST `/api/process-command`
Processes user commands with safety validation.

**Request:**
```json
{
  "text": "Open Chrome"
}
```

**Response:**
```json
{
  "response": "Opening Chrome...",
  "intent": "open_app",
  "parameters": {"app": "chrome"},
  "requires_confirmation": false
}
```

**Safety Rejection Response:**
```json
{
  "response": "I cannot help with this request. This request contains harmful content: 'hack'...",
  "intent": "safety_rejection",
  "parameters": {},
  "requires_confirmation": false
}
```

**Confirmation Required Response:**
```json
{
  "response": "Are you sure you want to delete? This action may have important consequences...",
  "intent": "confirmation_required",
  "parameters": {"action_type": "delete"},
  "requires_confirmation": true
}
```

## Multilingual Support

NOVA AI OS automatically detects and responds in:
- **English**: Standard English responses
- **Hindi**: Hindi responses (Roman script supported)
- **Hinglish**: Natural mix of Hindi and English

Example responses:
- English: "Sure, I'll help you with that."
- Hindi: "Yes boss, main aapki madad karunga."
- Hinglish: "Yes boss, main aapki help kar deta hoon."

## Future Enhancements

Potential additions to expand NOVA AI OS:
- Voice cloning capabilities
- Screen reading and OCR
- Remote PC control
- Smart scheduling
- AI file assistant
- Personal finance assistant
- Memory persistence with database
- Advanced automation workflows

## Troubleshooting

### Safety Validation Too Strict
If safety validation is blocking legitimate requests, set:
```bash
ENABLE_SAFETY_VALIDATION=false
```

### Language Detection Issues
Force a specific language:
```bash
DEFAULT_LANGUAGE=english
# or
DEFAULT_LANGUAGE=hindi
```

### Custom System Prompt
To use a custom system prompt, modify `voice_search_service.py` and update the `system_prompt` variable.

## Security Notes

- All dangerous requests are logged for security monitoring
- Safety validation runs before any command execution
- Confirmation is required for irreversible actions
- Sensitive data is never stored in memory

## Credits

Created by Dhruv Patel
NOVA AI OS Architecture Integration
