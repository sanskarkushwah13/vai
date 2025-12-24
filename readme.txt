Setup Instructions

1. Prerequisites
Ensure you have Python 3.10+ and Anaconda (optional but recommended) installed.

2. Install Dependencies
Run the following command to install all necessary libraries:

Bash

pip install langchain-groq langgraph SpeechRecognition gTTS pygame python-dotenv

3. API Configuration
Create a file named .env in the root folder and add your Groq API Key:

Code snippet

GROQ_API_KEY=your_groq_api_key_here
(Get a free key at console.groq.com)

4. Project Structure
Ensure your folder looks like this:

main.py (Voice Interface & TTS Cache)

agent.py (LangGraph Logic & Memory Management)

user_memory.json (Auto-generated memory file)

tts_cache/ (Auto-generated audio storage)

.env (Your secrets)

📖 How to Use the Code
Step 1: Initialize the System
Run the main script:

Bash

python main.py
The terminal will display "Agent Ready... Listening".

Step 2: Conversational Flow
Greeting: Say "नमस्ते" (Namaste). The agent will respond and ask how it can help.

Provide Data: Say "मैं उत्तर प्रदेश से हूँ" (I am from UP).

Observation: Check user_memory.json. You will see state: "Uttar Pradesh" saved instantly.

Complete Profile: Tell your age and income (e.g., "मेरी आयु 65 साल है और आय 2 लाख है").

Agent Action: The Planner will recognize you have provided all required info and trigger the Executor to run the check_eligibility tool.

Listen to Results: The agent will read out the schemes (e.g., PM Vaya Vandana, UP Ration Card).

Observation: Check the tts_cache/ folder. You will see .mp3 files stored there.


Stage,Component,Technology Used,Output
Input,Speech-to-Text,Google Speech API,Hindi Text String
Reasoning,Planner Node,Llama-3.3-70b (Groq),AI Intent / Tool Call
Storage,Persistence,Python JSON / OS,Updated user_memory.json
Output,Text-to-Speech,gTTS / Pygame,Cached MP3 Audio