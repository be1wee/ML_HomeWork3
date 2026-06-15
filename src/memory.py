import json
import os
from datetime import datetime
from typing import List, Dict, Any

class MemoryManager:
    def __init__(self, storage_dir: str = "./data/memory"):
        self.storage_dir = storage_dir
        os.makedirs(storage_dir, exist_ok=True)
    
    def _get_user_file(self, user_id: str) -> str:
        return os.path.join(self.storage_dir, f"{user_id}.json")
    
    def _load_memory(self, user_id: str) -> List[Dict[str, Any]]:
        file_path = self._get_user_file(user_id)
        if not os.path.exists(file_path):
            return []
        with open(file_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    
    def _save_memory(self, user_id: str, memory: List[Dict[str, Any]]):
        file_path = self._get_user_file(user_id)
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(memory, f, ensure_ascii=False, indent=2)
    
    def add_fact(self, user_id: str, fact: str):
        memory = self._load_memory(user_id)
        memory.append({
            "fact": fact,
            "created_at": datetime.now().isoformat(),
            "dont_mention": False
        })
        self._save_memory(user_id, memory)
    
    def search_facts(self, user_id: str, query: str, top_k: int = 5) -> str:
        facts = self._load_memory(user_id)
        if not facts:
            return ""
        
        query_words = set(query.lower().split())
        scored = []
        for fact in facts:
            if fact.get("dont_mention", False):
                continue
            fact_words = set(fact['fact'].lower().split())
            score = len(query_words & fact_words)
            if score > 0:
                scored.append((score, fact['fact']))
        
        scored.sort(reverse=True)
        top_facts = [fact for score, fact in scored[:top_k]]
        
        if not top_facts:
            return ""
        
        return "Вот что я помню:\n" + "\n".join(f"{i}. {f}" for i, f in enumerate(top_facts, 1))
    
    def get_all_facts_as_text(self, user_id: str) -> str:
        facts = self._load_memory(user_id)
        if not facts:
            return "I don't have any saved facts about you yet."
        result = "Here's what I remember (all memory):\n"
        for i, f in enumerate(facts, 1):
            dont_mention = " (forbidden to mention)" if f.get("dont_mention", False) else ""
            result += f"{i}. {f['fact']}{dont_mention}\n"
        return result
        
    def forget_fact(self, user_id: str, query: str):
        memory = self._load_memory(user_id)
        new_memory = [f for f in memory if query.lower() not in f['fact'].lower()]
        self._save_memory(user_id, new_memory)
    
    def delete_all_memory(self, user_id: str):
        file_path = self._get_user_file(user_id)
        if os.path.exists(file_path):
            os.remove(file_path)
    
    def mark_dont_mention(self, user_id: str, query: str):
        memory = self._load_memory(user_id)
        for f in memory:
            if query.lower() in f['fact'].lower():
                f['dont_mention'] = True
        self._save_memory(user_id, memory)