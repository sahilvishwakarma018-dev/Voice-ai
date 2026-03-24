---
title: Voice AI
emoji: 🎙️
colorFrom: blue
colorTo: purple
sdk: docker
pinned: false
---

# 🎙️ Voice AI

A real-time voice AI assistant powered by **Groq (LLaMA 3)** with speech-to-text and text-to-speech.

## Features
- 🎤 **Voice input** via Web Speech API (browser microphone)
- 🔊 **Voice output** via browser Speech Synthesis
- ⚡ **Fast responses** using Groq's LLaMA 3 model
- 💬 **Text fallback** — type instead of speaking
- 🕐 **Conversation history** maintained per session

## Setup (for local development)

1. Clone the repo
2. Install dependencies: `pip install -r requirements.txt`
3. Set your Groq API key: `export GROQ_API_KEY=your_key_here`
4. Run: `uvicorn app:app --reload`
5. Open: `http://localhost:8000`

## Getting a Free Groq API Key
1. Go to [console.groq.com](https://console.groq.com)
2. Sign up for free
3. Create an API key

## Hosting on Hugging Face Spaces
See deployment instructions in the project README.
