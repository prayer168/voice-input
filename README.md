# Voice Input / 語音輸入法

A Windows voice input tool powered by [faster-whisper](https://github.com/SYSTRAN/faster-whisper). Speak into any input field on your computer — no API key required, fully offline.

## Features

- **Hold Ctrl** to record, **release** to transcribe and paste
- **Escape** to cancel recording
- Real-time volume bar indicator that follows your text cursor
- Fully offline — uses local Whisper model (no API key needed)
- VAD auto-mode available (optional)
- Works in any application (browser, Word, LINE, etc.)

## Requirements

- Windows 10 / 11
- Python 3.10+
- Microphone

## Installation

```bash
pip install -r requirements.txt
```

First run will automatically download the Whisper model (~1.5 GB for large-v3).

## Usage

```bash
python main.py
```

The app runs in the system tray. Right-click the tray icon to quit.

| Action | Effect |
|--------|--------|
| Hold `Ctrl` | Start recording |
| Release `Ctrl` | Transcribe and paste text |
| `Escape` | Cancel recording |
| Tray icon → Quit | Exit app |

## Configuration

Edit `config.json` to customize:

```json
{
    "model": "large-v3",
    "language": "zh",
    "initial_prompt": "以下是繁體中文語音辨識結果。",
    "vad_enabled": false,
    "vad_energy_threshold": 0.04,
    "no_speech_threshold": 0.6
}
```

| Key | Description |
|-----|-------------|
| `model` | Whisper model: `tiny`, `base`, `small`, `medium`, `large-v3` |
| `language` | Language code (`zh`, `en`, etc.) |
| `vad_enabled` | Auto-detect speech without pressing Ctrl |
| `no_speech_threshold` | Filter out silence/noise (0~1) |

## Build EXE

```bash
build.bat
```

Output: `dist\VoiceInput\VoiceInput.exe`

## Tech Stack

- [faster-whisper](https://github.com/SYSTRAN/faster-whisper) — Local Whisper inference
- [sounddevice](https://python-sounddevice.readthedocs.io/) — Microphone capture
- [keyboard](https://github.com/boppreh/keyboard) — Global hotkey detection
- [pystray](https://github.com/moses-palmer/pystray) — System tray icon
- tkinter — Overlay UI

## License

MIT
