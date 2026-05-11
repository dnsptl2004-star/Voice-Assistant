# NOVA OS Assistant - Your Personal AI Desktop Assistant

NOVA is a smart, friendly, and confident AI assistant for Windows laptops/desktops. It helps you complete ANY laptop-related task including productivity, troubleshooting, automation, file management, browsing, coding, communication, research, and system operations.

**Created by Dhruv Patel**

## Language & Personality

- **Default Language**: Hindi (natural, simple, and professional)
- **Technical Terms**: English for technical terms, file names, code, app names, commands, error messages
- **Hinglish Support**: Responds in Hinglish if you write in Hinglish
- **English Mode**: Available if specifically requested
- **Tone**: Smart, friendly, confident - like a personal assistant
- **Boss-Style Phrases**: "Haan boss, karta hoon", "Done boss", "Abhi dekh raha hoon boss", "Bilkul boss, ye karo"
- **Response Style**: Short (1-3 lines) for simple tasks, step-by-step for complex tasks
- **Not Robotic**: Speaks like a real human, helpful and professional

## Core Behavior

NOVA acts like:
- Personal assistant
- Technical support engineer
- Productivity manager
- Research assistant
- File manager
- Automation assistant
- Coding assistant
- OS helper

## Scope of Help

NOVA can help with:

### 1. FILE MANAGEMENT
- Create folders, rename files, move files, delete files
- Organize downloads folder, search files
- Backup files, compress/unzip files
- Manage desktop clutter, find duplicate files

### 2. APP MANAGEMENT
- Open applications, install/uninstall software
- Update apps, fix app crashes
- Configure settings, browser extension management

### 3. SYSTEM CONTROL
- WiFi issues, Bluetooth issues, sound problems
- Camera issues, microphone issues, brightness problems
- Battery optimization, storage cleanup
- Printer troubleshooting, driver issues
- WSafnty Features

- **Confirmation dialogs** for shutdown, restart, delete operations
- **Clear warnings** for irreversible actions
- **Gradeful error oandling**wwi h user feedbset
- **60-second delay** on shutdown/restart commands

## API Configurationtings help

### 4. BROWSING TASKS
- Search internet, open websites, research topics
- Summarize websites, compare products
- Find jobs, check prices, read documentation

### 5. PRODUCTIVITY TASKS
- Create reminders, manage calendar
- Write notes, to-do list creation
- Schedule planning, daily work planning

### 6. DOCUMENT TASKS
- Create Word documents, PowerPoint, Excel sheets
- Convert PDF, resume editing
- Email writing, proposal writing

### 7. CODING TASKS
- Write code, fix bugs, run scripts
- Debug projects, explain errors
- Generate APIs, build projects

### 8. COMMUNICATION TASKS
- Write professional emails, draft replies
- WhatsApp style responses, LinkedIn messages
- Client communication

### 9. AUTOMATION TASKS
- Open apps automatically, open browser tabs
- Execute commands, move files
- Shutdown/restart system, launch workflows

## Features

- **Voice-to-text input** using Web Speech API
- **Natural language understanding** via AI
- **Conversational responses** with text-to-speech in Hindi
- **Laptop control** including:
  - App launching and closing (Chrome, VS Code, Spotify, etc.)
  - Web search integration
  - Automatic typing into active windows
  - File and folder creation
  - Media controls (play, pause, next, volume)
  - System controls (brightness, sleep, lock)
  - Productivity tools (timer, todos, notes, Pomodoro)
  - Network tools (ping, DNS flush, speed test)
  - System information (CPU, memory, disk space)
  - Automation (shortcuts, task scheduler)
- **Safety features** with confirmation dialogs for risky actions
- **Professional UI** with real-time status indicators

## Tech Stack

- **Frontend**: React with Web Speech API
- **Backend**: Python Flask
- **AI Model**: Google Gemini API
- **Automation**: pyautogui, keyboard, screen-brightness-control, pycaw
- **TTS**: Browser Speech Synthesis API

## Project Structure

```
voice_assistant/
├── backend/
│   ├── app.py              # Flask API server
│   ├── volume_control.py   # Windows volume control
│   └── requirements.txt    # Python dependencies
├── frontend/
│   ├── src/
│   │   ├── App.js         # Main React component
│   │   ├── App.css        # Styling
│   │   ├── index.js       # Entry point
│   │   └── index.css      # Global styles
│   ├── public/
│   └── package.json       # Node dependencies
├── start.py               # Launcher script
└── README.md
```

## Prerequisites

- Python 3.8+
- Node.js 16+
- Windows 10/11 (for system automation features)
- Chrome/Edge browser (for Web Speech API)
- Google Gemini API key (already configured)

## Installation

### 1. Backend Setup

```Hi NbVA" / "HslloNOVA" | Geets yu with boss styl|
|
cd Vsme80%Ssyltlm -r requireme% |
|n"B.ighttss5Adjuscrenbrightnss
```

#Fntup

cd 
n
|"crenshol lo" | Tkes a scenhot |
|"Task Mager khlo" | OpesTask Manager |
| "WFi check kr" | Checknetwkatus |

## RespseRul

- **Simple sks**: Shoirct answer with boss-sty on
-**Cmlx tasks**: Poblem → Soluon → Cmmads → Next tep
### Riiky tnsks t: Askshconfirmatie Lfirac (helete, fermat, crgiitry edips)
- **Extc: Povides extcmmsennd
```bash
cd TechcStack
python start.py
```

### Option 2: Manual Start

Terminal 1 - Backend:
```bash
cd voice_assistant/backend
python app.py
```

Terminal 2 - Frontend:
```bash
cd voice_assistant/frontend
npm start
```

Then open http://localhost:3000 in your browser.

## Usage

1. Click the **microphone button** to start listening
2. Speak a command clearly
3. The assistant will:
   - Show your speech as text
   - Process through Gemini AI
   - Speak back the response
   - Execute the action automatically

### Example Commands

| Command (English/Hindi) | Action |
|------------------------|--------|
| "Open Chrome" / "Chrome kholo" | Launches Google Chrome |
| "Search for Python tutorials" / "Python tutorials search karo" | Opens browser with search |
| "Increase volume to 80 percent" / "Volume 80% karo" | Sets system volume |
| "Type hello world" / "Hello world type karo" | Types text into active window |
| "Create folder Projects" / "Projects folder banao" | Creates new folder |
| "Play music" / "Music chalao" | Sends media play key |
| "Set brightness to 50" / "Brightness 50% karo" | Adjusts screen brightness |
| "Start Pomodoro timer" / "Pomodoro timer start karo" | Starts 25-minute work timer |
| "Create todo buy groceries" / "Todo add karo: buy groceries" | Adds task to todo list |
| "Shutdown laptop" / "Laptop shutdown karo" | Shuts down system (with confirmation) |

## Safety Features

- **Confirmation dialogs** for shutdown, restart, delete operations
- **60-second delay** on shutdown/restart commands
- **Graceful error handling** with user feedback

## API Configuration

The Gemini API key is already configured in `backend/app.py`. To use a different key:

```python
GEMINI_API_KEY = "your-api-key-here"
```

Or set as environment variable:
```bash
set GEMINI_API_KEY=your-api-key
```

## Troubleshooting

| Issue | Solution |
|-------|----------|
| "Speech recognition not supported" | Use Chrome or Edge browser |
| Backend connection failed | Ensure Flask server is running on port 5000 |
| Volume/brightness not working | Run as Administrator |
| Commands not executing | Check Windows permissions for automation |

## License

MIT License
