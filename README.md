# J.A.R.V.I.S. (Just A Rather Very Intelligent System)
### *Stark Industries Tactical Assistant & Holographic Desktop HUD*

An authentic recreation of Tony Stark's iconic artificial intelligence **J.A.R.V.I.S.**, featuring a futuristic glowing Arc Reactor HUD, real-time system diagnostics, neural British voice synthesis, hands-free voice recognition, and PC automation.

---

## ⚡ Features

- **Iconic Holographic HUD**: Concentric rotating Arc Reactor, pulsing audio frequency visualizer, CRT scanlines, and Stark Industries aesthetic.
- **Authentic British Voice**: Powered by neural TTS (`en-GB-RyanNeural`), replicating Paul Bettany's refined cadence and witty tone.
- **Real-Time Telemetry**: Live circular gauges monitoring CPU, RAM, Battery reserves, Disk space, and workstation uptime via WebSockets.
- **Hands-Free Speech Recognition**: Speak naturally into your microphone or click the glowing Arc Reactor.
- **PC Control & Automation**:
  - Launch applications (Notepad, Calculator, VS Code, Browser, Spotify, Task Manager, etc.)
  - Control master audio volume (Mute, Volume Up, Volume Down)
  - Take screen captures and view live previews in the HUD
  - Lock workstation securely
- **Live Knowledge & Media**:
  - Real-time weather reports for any city via Open-Meteo
  - Instant YouTube media streaming & music playback
  - Wikipedia summaries on any topic
- **Dual AI Engine**:
  - Built-in intelligent Stark persona with Iron Man lore, dry humor, and contextual answers (works 100% offline without API keys).
  - Optional **Google Gemini API** integration for unlimited conversational depth.

---

## 🚀 Quick Launch

### 1. One-Click Launch (Windows)
Double-click `run_jarvis.bat` in this folder:
```cmd
run_jarvis.bat
```
This automatically starts the tactical backend and opens the holographic HUD in your browser.

### 2. Manual Command Line
```cmd
python main.py
```
Then navigate to: **`http://localhost:8000`** in Chrome or Edge.

---

## 🎙️ Spoken Command Directives

| Directive / Voice Command | Action Taken |
| :--- | :--- |
| `"Hey Jarvis, system status"` | Delivers vocal and visual diagnostic report of CPU, RAM, and Battery |
| `"What time is it?"` / `"Current date"` | Reports the exact time or date with Stark formality |
| `"Weather in New York"` | Fetches real-time atmospheric conditions and temperature |
| `"Play AC/DC Back in Black"` | Searches Stark media mainframe and streams on YouTube |
| `"Take a screenshot"` | Captures workstation screen and displays a preview in the HUD |
| `"Open Notepad"` / `"Open VS Code"` | Automatically launches the target desktop application |
| `"Mute audio"` / `"Volume up"` | Modifies system volume using Windows virtual audio keys |
| `"Lock workstation"` | Safely locks your Windows PC |
| `"Who are you?"` / `"Tell me a joke"` | Engages in dry, witty British conversation |
| `"Wikipedia Quantum Computing"` | Scours historical records and reads a concise summary |

---

## 🧠 Optional: Activating Google Gemini API

J.A.R.V.I.S. works immediately out of the box with built-in responses. To give him unlimited conversational intelligence:

1. Obtain a free API key from [Google AI Studio](https://aistudio.google.com/).
2. Set the environment variable before running:
   ```cmd
   set GEMINI_API_KEY=your_key_here
   python main.py
   ```
   Or add it directly to `config.py`.

---

*Designed and Engineered for pairing with Stark Industries Protocol.*
