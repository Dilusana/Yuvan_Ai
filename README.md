# 🎧 Yuvan AI — Tamil Voice-Based Music Companion (v1.0)

[![Python 3.11](https://img.shields.io/badge/Python-3.11-blue.svg)](https://python.org)
[![FastAPI](https://img.shields.io/badge/Backend-FastAPI-009688.svg)](https://fastapi.tiangolo.com)
[![React 18](https://img.shields.io/badge/Frontend-React%2018%20%2B%20Vite-61DAFB.svg)](https://react.dev)
[![Claude AI](https://img.shields.io/badge/AI-Anthropic%20Claude-purple.svg)](https://anthropic.com)
[![Faster-Whisper](https://img.shields.io/badge/STT-Faster--Whisper-orange.svg)](https://github.com/SYSTRAN/faster-whisper)
[![Edge-TTS](https://img.shields.io/badge/TTS-Edge%20Neural-green.svg)](https://github.com/rany2/edge-tts)

**Yuvan AI** is an intelligent, emotionally aware Tamil desktop music companion. It blends Tamil speech recognition, Claude AI conversational intelligence, neural Tamil voice synthesis, and mood-adaptive Tamil music curation into a cinematic dark-themed desktop interface.

---

## 📸 Key Features

- **🗣️ Natural Tamil Voice Interaction**: Speak in conversational Tamil. Faster-Whisper transcribes speech with zero lag using an in-memory resilient audio pipeline.
- **✨ Emotionally Intuitive AI**: Powered by Claude AI, Yuvan acts as a warm, understanding companion (`நண்பா`), detecting nuance in Tamil, English, and Tanglish.
- **🎭 8 Core Emotional Moods**:
  - `Happy (மகிழ்ச்சி)`
  - `Sad (சோகம்)`
  - `Heartbreak (காதல் தோல்வி)`
  - `Romantic (காதல்)`
  - `Relaxed (அமைதி)`
  - `Motivated (துணிவு)`
  - `Stressed (மன அழுத்தம்)`
  - `Nostalgic (நினைவுகள்)`
- **🎵 Structured Song Catalog & Recommendation Engine**: 18+ iconic Tamil songs (featuring classics by Yuvan Shankar Raja, Ilaiyaraaja, A. R. Rahman, Harris Jayaraj, and Anirudh) with mood tags, metadata, and streaming links.
- **📻 Integrated Audio Player**: Plays optional, locally supplied authorized audio with a scrubbable timeline and volume ducking; falls back to YouTube links when local audio is unavailable.
- **🔊 Microsoft Neural Tamil TTS**: Crystal-clear spoken Tamil responses using `ta-IN-ValluvarNeural`.
- **🎨 Glassmorphic Desktop UI**: Deep navy/purple theme, animated audio equalizer waveforms, glowing ambient orb, session history moments, and responsive layout.
- **🧪 AI Singing Engine (R&D / Coming Soon)**: Experimental source scripts are included; generated audio, stems, lyrics, and analysis data are kept local and excluded from Git.

---

## 🏗️ Architecture Overview

```
                                ┌──────────────────────────────────────┐
                                │          React 18 / Vite UI          │
                                │   (Audio Recorder, Player, Chat)     │
                                └──────────────────┬───────────────────┘
                                                   │ HTTP / REST
                                                   ▼
                                ┌──────────────────────────────────────┐
                                │           FastAPI Backend            │
                                │              (server.py)             │
                                └──────┬───────────┬────────────┬──────┘
                                       │           │            │
             ┌─────────────────────────┘           │            └────────────────────────┐
             ▼                                     ▼                                     ▼
 ┌───────────────────────┐            ┌─────────────────────────┐           ┌────────────────────────┐
 │   Faster-Whisper STT  │            │     Claude AI Engine    │           │     Edge Neural TTS    │
 │ (Resilient PyAV Mono) │            │   (Emotion & Context)   │           │ (ta-IN-ValluvarNeural) │
 └───────────────────────┘            └────────────┬────────────┘           └────────────────────────┘
                                                   │
                                                   ▼
                                      ┌─────────────────────────┐
                                      │   Mood & Song Service   │
                                      │     (data/songs.json)   │
                                      └─────────────────────────┘
```

---

## 📂 Repository Structure

```
yuvan_ai_chatagent/
├── server.py              # Main FastAPI application (serves API & React UI)
├── voice_companion.py     # Claude conversation engine & session management
├── voice_engine.py        # Tamil Neural TTS engine (Edge TTS + IndicF5 fallback)
├── audio_transcriber.py   # PyAV audio container decoding & Faster-Whisper pipeline
├── mood_service.py        # Mood detection & structured song recommendation engine
├── data/
│   └── songs.json         # Structured catalog for all 8 supported moods
├── src/
│   ├── main.tsx           # Full-featured React desktop application
│   └── style.css          # Glassmorphic dark purple & electric-blue stylesheet
├── singing_engine/        # Experimental source scripts (media and generated data are local-only)
├── run_yuvan.ps1          # One-click Windows PowerShell desktop launcher
├── requirements.txt       # Python dependencies
├── package.json           # Node / Vite frontend configuration
├── .env.example           # Environment template
├── .gitmodules            # Optional Praxy and RVC source repositories
└── .gitignore             # Git ignore configuration
```

---

## 🚀 Quick Start Guide

### 1. Prerequisites
- **OS**: Windows 11 / 10
- **Python**: 3.11 (create a virtual environment locally; it is not included)
- **Node.js**: v18+ (needed to install frontend dependencies and build the UI)
- **Anthropic API Key**: For Claude conversation

### 2. Install Dependencies
From the project root in PowerShell:
```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
npm install
Copy-Item .env.example .env
```

### 3. Environment Setup
Edit `.env`:
```env
ANTHROPIC_API_KEY=your_actual_anthropic_api_key_here
CLAUDE_MODEL=claude-haiku-4-5-20251001
VOICE_PROVIDER=edge
```

The default `edge` provider does not require a local voice sample. The optional `indicf5` provider requires its local engine environment and your own `reference_12sec_24k.wav` in the project root; this personal reference audio is intentionally excluded from Git.

### 4. Launch Yuvan AI (Recommended)
Run the one-click launcher from PowerShell:
```powershell
.\run_yuvan.ps1
```
The launcher requires the project `.venv`; it builds the frontend if `dist/index.html` is missing, then starts the backend at `http://127.0.0.1:8000`.

### 5. Manual Launch (Alternative)
```powershell
# In PowerShell:
.\.venv\Scripts\python.exe -m uvicorn server:app --host 127.0.0.1 --port 8000
```
Open [http://127.0.0.1:8000](http://127.0.0.1:8000) in your browser.

---

## 🧪 Validation

Build the frontend:
```powershell
npm run build
```

Check Python syntax:
```powershell
.\.venv\Scripts\python.exe -m py_compile server.py mood_service.py voice_companion.py voice_engine.py
```

The chat and voice endpoints require a valid Anthropic API key; voice input also requires a working microphone and the speech-recognition dependencies.

---

## ⚠️ Known Limitations & Future Improvements

### Known Limitations
1. **RVC AI Singing Engine**: The experimental singing pipeline in `singing_engine/` requires a dedicated trained voice model (`.pth`) for Yuvan's singing voice and suffers from Windows Code Integrity blocking on newer RTX 50-series Blackwell GPUs. It is intentionally designated as **"Coming Soon (R&D)"** without attempting to fake singing via speech TTS.
2. **Music Streaming Licensing**: No music files are bundled. Users may add audio they are authorized to use locally; catalog songs otherwise open their YouTube links.

### Future Improvements (v1.1+)
- Train and integrate an authorized Yuvan singing RVC model when GPU driver code integrity issues are addressed.
- Native desktop wrapper using Electron or Tauri.
- 3D rigged avatar model with lip-sync audio alignment.
- Spotify Web API integration for licensed full-track in-app streaming.

---

## 📄 License & Attribution
- This repository does not currently include a project license. Original code is not granted for reuse unless a license is added.
- Built with Anthropic Claude API, Faster-Whisper, and Microsoft Edge TTS.
- All song recommendations, artists, and movie names remain the copyright of their respective producers, record labels, and composers.
