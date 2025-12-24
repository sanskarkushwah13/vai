def log_to_memory(user_input, agent_response, state_data):
    """Saves the conversation context to a file to track contradictions."""
    with open("memory_log.txt", "a", encoding="utf-8") as f:
        f.write(f"USER: {user_input}\n")
        f.write(f"STATE_DETECTED: {state_data}\n") # Tracking income/age changes
        f.write(f"AGENT: {agent_response}\n")
        f.write("-" * 30 + "\n")

# --- HOW IT HANDLES CONTRADICTIONS ---
# If the user says "My income is 2 lakhs" then later says "It is 4 lakhs",
# the Planner Node (LLM) sees the full history in history[] and must 
# explicitly ask: "आपने पहले २ लाख कहा था, अब आप ४ लाख कह रहे हैं। सही क्या है?"