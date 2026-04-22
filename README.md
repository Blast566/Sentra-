🧠 Sentra — AI Emotional Support Assistant

Sentra is a privacy-aware, non-clinical AI emotional support application built with Python and Tkinter. It provides users with a safe, structured environment to express their thoughts while receiving supportive, tone-adaptive responses powered by an LLM.

This project focuses on human-centered AI design, emphasizing safety, emotional awareness, and minimal data usage.

🚀 Features
💬 Conversational AI Support
Uses an LLM to provide reflective, supportive responses
Maintains conversational context for meaningful interactions
🎭 Tone Customization
Users can choose between:
Supportive
Neutral
Motivational
Allows personalization of interaction style
⚠️ Risk Detection System
Detects high-risk phrases (e.g., self-harm indicators)
Automatically halts session and encourages seeking real-world help
📊 Emotion Intensity Tracking
Analyzes emotional intensity per message
Tracks:
Session intensity
Overall average across sessions
🔒 Privacy-First Design
No persistent storage of conversations
Minimal backend dependency (API-based only)
🖥️ Interactive GUI
Built using Tkinter
Chat-style interface with scrollable message history
Real-time typing indicator
🏗️ Architecture Overview

The system is structured into modular components:

RiskDetector
Scans user input for high-risk phrases
DataStore
Tracks session metrics and emotional intensity
LLMEmotionalSupportGUI
Handles UI, user interaction, and AI communication
EmotionAnalyzer (external module)
Computes emotional intensity per message
🧪 Tech Stack
Language: Python
Frontend: Tkinter
AI Integration: OpenAI API (gpt-4o-mini)
Concurrency: Threading (for non-blocking UI)
