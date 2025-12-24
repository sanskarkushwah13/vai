import speech_recognition as sr
from gtts import gTTS
import pygame
import os
from agent import agent_app
from langchain_core.messages import HumanMessage

def speak(text):
    tts = gTTS(text=text, lang='hi')
    tts.save("temp.mp3")
    pygame.mixer.init()
    pygame.mixer.music.load("temp.mp3")
    pygame.mixer.music.play()
    while pygame.mixer.music.get_busy(): continue
    pygame.mixer.quit()
    os.remove("temp.mp3")

def listen():
    r = sr.Recognizer()
    with sr.Microphone() as source:
        r.adjust_for_ambient_noise(source)
        print("\nListening (सुन रहा हूँ)...")
        try:
            audio = r.listen(source, timeout=5)
            return r.recognize_google(audio, language='hi-IN')
        except: return None

def main():
    history = []
    print("Agent Ready with Hybrid Architecture. Speak in Hindi.")
    
    while True:
        user_input = listen()
        if not user_input: continue
        
        print(f"You: {user_input}")
        history.append(HumanMessage(content=user_input))
        
        # Invoke LangGraph
        result = agent_app.invoke({"messages": history})
        response = result["messages"][-1].content
        
        print(f"Agent: {response}")
        speak(response)
        history = result["messages"]

if __name__ == "__main__":
    main()