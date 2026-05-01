# JARVIS Windows Setup Guide

## Current Status
✅ Repository cloned
✅ Python virtual environment created
✅ Core Python dependencies installed
✅ Environment configured for Ollama (local models)
✅ Data directories created
⏳ Ollama llama3.1:8b model downloading (in progress, ~1-2 hours)

## Windows Compatibility Notes

This project is designed for macOS. On Windows, these features will **NOT** work:
- ❌ Desktop overlay (macOS Swift app)
- ❌ AppleScript integrations (Calendar, Mail, Notes)
- ❌ Some macOS-specific system tools

These features **WILL** work on Windows:
- ✅ Python backend with FastAPI
- ✅ Text-based chat interface
- ✅ Ollama local AI models (free, no API key needed)
- ✅ Claude API integration (if you add your API key)
- ✅ Memory and learning system
- ✅ Web search and browsing
- ✅ Playwright browser automation
- ✅ File management
- ✅ Shell command execution

## Next Steps

### 1. Complete Ollama Model Download
The model download is currently running. Wait for it to complete, or if it was interrupted, run:
```bash
ollama pull llama3.1:8b
```

### 2. Start Ollama Server
Open a new terminal and run:
```bash
ollama serve
```
Keep this terminal open.

### 3. Test JARVIS (Text Mode)
In a new terminal, navigate to the Jarvis directory and activate the virtual environment:
```bash
cd C:\Users\USER\Jarvis
.venv\Scripts\activate
python -m jarvis.main text
```

### 4. (Optional) Add Claude API Key
For better intelligence, add your Anthropic API key to `.env`:
1. Get a key from: https://console.anthropic.com/settings/keys
2. Edit `.env` and set: `ANTHROPIC_API_KEY=sk-ant-your-key-here`
3. Set: `PREFER_CLAUDE=true` to use Claude instead of Ollama

### 5. (Optional) Install Voice Components
Voice features require additional dependencies that may be tricky on Windows:
```bash
.venv\Scripts\pip install faster-whisper edge-tts pyaudio openwakeword
```
Note: PyAudio often fails on Windows. You may need to install PortAudio first.

## Running JARVIS

### Text Mode (Recommended for Windows)
```bash
.venv\Scripts\activate
python -m jarvis.main text
```

### Server Mode (Web UI)
```bash
.venv\Scripts\activate
python -m jarvis.main server
```
Then open http://localhost:8741 in your browser

### Voice Mode (Requires audio setup)
```bash
.venv\Scripts\activate
python -m jarvis.main voice
```

### Full Mode (Voice + Server)
```bash
.venv\Scripts\activate
python -m jarvis.main full
```

## Configuration

Edit `.env` to customize:
- `ANTHROPIC_API_KEY`: Your Claude API key (optional)
- `PREFER_CLAUDE`: Set to `true` to use Claude instead of Ollama
- `OLLAMA_MODEL`: Default local model (llama3.1:8b)
- `API_PORT`: Server port (default 8741)
- `LOG_LEVEL`: DEBUG, INFO, WARNING, ERROR

## Troubleshooting

### Ollama Connection Error
Make sure Ollama is running:
```bash
ollama serve
```

### Import Errors
Activate the virtual environment before running:
```bash
.venv\Scripts\activate
```

### Audio Issues
Voice features may not work on Windows due to PyAudio compatibility issues. Use text mode instead.

### macOS-specific Tools
Ignore errors related to AppleScript, Calendar, Mail, Notes - these are macOS-only.

## Customization for Windows

To make JARVIS more Windows-compatible, you can:

1. **Replace macOS tools with Windows equivalents:**
   - Replace AppleScript with PowerShell commands
   - Use Windows APIs for system info
   - Integrate with Windows applications (Outlook, etc.)

2. **Add Windows-specific integrations:**
   - Windows Task Scheduler
   - Windows Notification API
   - Windows Clipboard
   - Windows file system monitoring

3. **Create a Windows desktop overlay:**
   - Use Electron or Python GUI frameworks
   - Replace the Swift overlay with a cross-platform solution

## Getting Help

- Check logs in: `C:\Users\USER\Jarvis\data\logs\jarvis.log`
- Original project: https://github.com/bertrandmbanwi/Jarvis
- Ollama docs: https://ollama.com/docs
- Anthropic docs: https://docs.anthropic.com

## Next Steps for Advanced Customization

Once basic functionality is working, we can:
1. Add Windows-specific system integrations
2. Create a Windows desktop overlay
3. Add voice alternatives that work on Windows
4. Integrate with Windows applications
5. Add custom tools and workflows
