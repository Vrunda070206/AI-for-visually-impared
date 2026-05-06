import os
import google.generativeai as genai
from utils import logger

class SceneSummarizer:
    """Uses LLM (Gemini) or rule-based logic to summarize scene info."""
    
    def __init__(self):
        self.api_key = os.getenv("GEMINI_API_KEY")
        self.use_llm = False
        
        if self.api_key and self.api_key != "your_api_key_here":
            try:
                genai.configure(api_key=self.api_key)
                self.model = genai.GenerativeModel('gemini-1.5-flash') # fast and lightweight
                self.use_llm = True
                logger.info("Gemini LLM configured successfully.")
            except Exception as e:
                logger.error(f"Failed to configure Gemini LLM: {e}")
        else:
            logger.warning("No valid GEMINI_API_KEY found. Falling back to rule-based summarization.")

    def generate_summary(self, scene_info):
        """Generates a concise summary under 15 words based on scene info."""
        counts = scene_info.get("counts", {})
        activities = scene_info.get("activities", [])
        
        if not counts:
            return "The room appears empty."
            
        if self.use_llm:
            try:
                # Prepare a concise prompt
                obj_str = ", ".join([f"{k} ({v})" for k, v in counts.items()])
                act_str = ", ".join(activities) if activities else "None"
                
                prompt = (
                    "You are an assistant for a visually impaired person. "
                    "Provide a natural, single-sentence summary of the scene in UNDER 15 WORDS. "
                    f"Detected objects and counts: {obj_str}. "
                    f"Possible activities: {act_str}."
                )
                
                response = self.model.generate_content(prompt)
                summary = response.text.strip().replace("\n", " ")
                return summary
            except Exception as e:
                logger.error(f"LLM generation failed: {e}")
                # Fall through to rule-based
                
        # Rule-based fallback
        return self._rule_based_summary(counts, activities)
        
    def _rule_based_summary(self, counts, activities):
        if activities:
            return f"I see people {activities[0]}."
            
        objects_desc = []
        for obj, count in list(counts.items())[:3]: # limit to top 3 objects
            if count == 1:
                objects_desc.append(f"a {obj}")
            else:
                objects_desc.append(f"{count} {obj}s")
                
        if objects_desc:
            return "I see " + ", ".join(objects_desc) + "."
            
        return "Unknown objects nearby."
