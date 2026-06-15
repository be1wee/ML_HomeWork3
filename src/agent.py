import os
import logging
from typing import Iterator
from openai import OpenAI
from dotenv import load_dotenv

from .memory import MemoryManager
from .personas import get_persona_prompt

load_dotenv()

os.makedirs("./data", exist_ok=True)
logging.basicConfig(
    filename='./data/log_file.log',
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    encoding='utf-8'
)

class MindlyAgent:
    def __init__(self, storage_dir: str = "./data/memory"):
        self.memory_manager = MemoryManager(storage_dir)
        self.client = OpenAI(
            base_url="https://openrouter.ai/api/v1",
            api_key=os.getenv("OPENROUTER_API_KEY"),
        )
        self.model = os.getenv("OPENROUTER_MODEL", "openrouter/owl-alpha")
        logging.info(f"MindlyAgent initialized with model: {self.model}")
    
    def chat(self, user_id: str, persona: str, message: str, stream: bool = True) -> Iterator[str] | str:
        logging.info(f"[{user_id}] Input: {message[:100]}")
        
        facts = self.memory_manager.search_facts(user_id, message, top_k=5)
        if not facts:
            facts = "I don't have any saved facts about you yet."
        
        logging.info(f"[{user_id}] Retrieved facts: {facts[:200]}")
        
        system_prompt = get_persona_prompt(persona)
        
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": f"Here's what I remember about the user:\n{facts}\n\nCurrent user message: {message}\n\nRespond as a coach."}
        ]
        
        response = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            stream=stream,
        )
        
        if stream:
            def generate():
                full_response = ""
                for chunk in response:
                    if chunk.choices[0].delta.content:
                        content = chunk.choices[0].delta.content
                        full_response += content
                        yield content
                self.memory_manager.add_fact(user_id, f"User said: {message[:200]}")
                logging.info(f"[{user_id}] Assistant response: {full_response[:200]}")
                logging.info(f"[{user_id}] Added fact from user message")
            return generate()
        else:
            full_response = response.choices[0].message.content
            self.memory_manager.add_fact(user_id, f"User said: {message[:200]}")
            logging.info(f"[{user_id}] Assistant response: {full_response[:200]}")
            logging.info(f"{user_id}] Added fact from user message")
            return full_response
    
    def forget(self, user_id: str, query: str):
        logging.info(f"[{user_id}] Forget called with query: {query}")
        if query == "all":
            self.memory_manager.delete_all_memory(user_id)
            logging.info(f"[{user_id}] Deleted all memory")
        else:
            self.memory_manager.forget_fact(user_id, query)
            logging.info(f"[{user_id}] Deleted facts containing: {query}")
    
    def show_memory(self, user_id: str) -> str:
        result = self.memory_manager.get_all_facts_as_text(user_id)
        logging.info(f"[{user_id}] Showed memory")
        return result