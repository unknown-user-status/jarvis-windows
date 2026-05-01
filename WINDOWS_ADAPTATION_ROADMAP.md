# JARVIS Windows Adaptation Roadmap

## Analysis Summary

### macOS-Specific Components Identified

1. **mac_control.py** - AppleScript-based system control
   - Application open/close
   - Volume/brightness control
   - System info (battery, CPU, disk)
   - Notification management
   - Clipboard operations

2. **calendar_email.py** - AppleScript for Calendar and Mail
   - Calendar event queries
   - Email unread count
   - Email search

3. **notes_access.py** - AppleScript for Apple Notes
   - Note creation/retrieval
   - Note search

4. **shell.py** - macOS shell commands
   - Safe command execution
   - Platform-specific checks

5. **screen.py** - macOS screenshot/OCR
   - Screenshot capture
   - Text extraction (OCR)

6. **voice/speaker.py** - macOS TTS
   - macOS `say` command fallback

7. **desktop-overlay/** - Swift native overlay
   - macOS-only desktop UI

## Windows Adaptation Plan

### Phase 1: Core System Tools (HIGH PRIORITY)
- [ ] Create `win_control.py` - Windows system control
  - Application management (PowerShell)
  - System info (WMI/CIM)
  - Volume control
  - Battery/Power status
  - Clipboard operations
  - Process management

- [ ] Update `shell.py` - Cross-platform shell
  - Windows command support
  - PowerShell integration
  - Safe command execution for Windows

- [ ] Update `screen.py` - Windows screenshots
  - Windows screenshot capture
  - OCR with Tesseract or Windows OCR API

### Phase 2: Application Integration (MEDIUM PRIORITY)
- [ ] Create `windows_apps.py` - Windows app management
  - Launch Windows applications
  - Close applications
  - List running processes
  - Window management

- [ ] Create `outlook_integration.py` - Outlook email
  - Email unread count
  - Email search
  - Calendar events

- [ ] Create `windows_notes.py` - Windows notes
  - Notepad/OneNote integration
  - Note creation/retrieval

### Phase 3: Voice & Audio (MEDIUM PRIORITY)
- [ ] Update `voice/speaker.py` - Windows TTS
  - Windows SAPI (Speech API)
  - Alternative: edge-tts (already installed)
  - Remove macOS `say` dependency

- [ ] Update `voice/listener.py` - Windows STT
  - Windows Speech Recognition API
  - Alternative: faster-whisper (already installed)
  - Fix PyAudio for Windows

### Phase 4: Desktop UI (LOW PRIORITY)
- [ ] Create Windows desktop overlay
  - Electron-based overlay (cross-platform)
  - Or Python GUI (Tkinter/PyQt)
  - Replace Swift overlay

### Phase 5: Tool Schema Updates (HIGH PRIORITY)
- [ ] Update `tools_schema.py`
  - Register Windows tools
  - Conditionally load platform-specific tools
  - Update tool descriptions for Windows

### Phase 6: Testing & Verification (HIGH PRIORITY)
- [ ] Test each Windows tool
- [ ] Test core functionality (chat, memory, web)
- [ ] Test system integration
- [ ] Performance testing
- [ ] Error handling verification

## Implementation Order

### 1. Critical Path (Must have for basic functionality)
1. `win_control.py` - Basic system info and app management
2. Update `shell.py` - Windows shell support
3. Update `tools_schema.py` - Register Windows tools
4. Test text mode functionality

### 2. Important Features
5. Update `screen.py` - Screenshots on Windows
6. Update `voice/speaker.py` - Windows TTS
7. Create `outlook_integration.py` - Email/Calendar
8. Test voice mode

### 3. Nice-to-Have
9. Create `windows_notes.py` - Notes integration
10. Windows desktop overlay
11. Advanced system controls

## Windows-Specific Dependencies

### Required
- `pywin32` - Windows API access
- `wmi` - Windows Management Instrumentation
- `pillow` - Image processing (screenshots)
- `pytesseract` - OCR (or use Windows OCR API)

### Optional
- `comtypes` - COM interface for Outlook
- `python-docx` - Word document handling
- `openpyxl` - Excel integration

## Testing Strategy

### Unit Tests
- Test each Windows tool independently
- Mock system calls where possible
- Verify error handling

### Integration Tests
- Test tool chains (e.g., open app → take screenshot)
- Test with real Windows applications
- Test error recovery

### Manual Tests
- Test text mode chat
- Test voice mode
- Test web browsing
- Test file operations
- Test system commands

## Risk Mitigation

### Platform Detection
- Add runtime platform checks
- Graceful fallback for missing features
- Clear error messages for unsupported operations

### Backward Compatibility
- Keep macOS tools intact
- Use platform detection to load appropriate tools
- Don't break existing macOS functionality

### Performance
- Windows API calls can be slow
- Implement caching where appropriate
- Use async operations consistently

## Success Criteria

✅ Text mode works on Windows
✅ System info tools work on Windows
✅ Application management works on Windows
✅ Web browsing works on Windows
✅ File operations work on Windows
✅ Voice mode works on Windows (with limitations)
✅ No macOS-specific errors on Windows
✅ Performance is acceptable
✅ Error handling is robust

## Timeline Estimate

- Phase 1: 2-3 hours
- Phase 2: 2-3 hours
- Phase 3: 1-2 hours
- Phase 4: 3-4 hours
- Phase 5: 1 hour
- Phase 6: 2-3 hours

**Total: 11-16 hours** for full Windows adaptation

**MVP (Minimum Viable Product):** 4-6 hours (Phases 1, 5, 6)
