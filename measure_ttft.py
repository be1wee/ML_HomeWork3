import time
import sys
from src.agent import MindlyAgent
from src.personas import get_available_personas

def measure_ttft():
    user_id = "ttft_test"
    persona = get_available_personas()[0]
    agent = MindlyAgent()
    
    message = "Привет, как дела?"
    
    print(f"Измерение TTFT для модели: {agent.model}")
    print(f"Сообщение: {message}")
    print()
    
    start = time.time()
    first_token_time = None
    
    for chunk in agent.chat(user_id, persona, message, stream=True):
        if first_token_time is None:
            first_token_time = time.time()
            ttft = first_token_time - start
            print(f"TTFT: {ttft:.3f} секунд")
            print()
            print("Ответ агента: ", end="", flush=True)
    
        sys.stdout.write(chunk)
        sys.stdout.flush()
    
    print("\n")

if __name__ == "__main__":
    measure_ttft()