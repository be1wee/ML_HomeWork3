from src.agent import MindlyAgent
from src.personas import get_available_personas

def main():
    print("Mindly AI Coach CLI\n")
    user_id = input("Enter your name: ").strip()
    if not user_id:
        user_id = "guest"
    
    available_personas = get_available_personas()
    
    print("\nAvailable personas:")
    for i, name in enumerate(available_personas, 1):
        print(f"  {i}. {name}")
    
    while True:
        try:
            choice = input("\nEnter persona number: ").strip()
            idx = int(choice) - 1
            if 0 <= idx < len(available_personas):
                persona = available_personas[idx]
                break
            else:
                print(f"Invalid number. Enter a number from 1 to {len(available_personas)}")
        except ValueError:
            print(f"Please enter a number from 1 to {len(available_personas)}")
    
    agent = MindlyAgent()
    
    print(f"\nWelcome, {user_id}! Persona: {persona}")
    print("Commands: /forget <text> - forget a fact, /forget all - delete all memory, /memory - show memory, /quit - exit\n")
    
    while True:
        user_input = input("\nYou: ")
        
        if user_input.lower() == "/quit":
            break
        elif user_input.lower().startswith("/forget"):
            parts = user_input.split(maxsplit=1)
            if len(parts) > 1:
                query = parts[1].strip()
            else:
                query = ""
            agent.forget(user_id, query)
            print(f"[System] Forgotten: {query if query else 'everything'}")
        elif user_input.lower() == "/memory":
            print(agent.show_memory(user_id))
        else:
            print("Agent: ", end="", flush=True)
            for chunk in agent.chat(user_id, persona, user_input, stream=True):
                print(chunk, end="", flush=True)
            print()

if __name__ == "__main__":
    main()