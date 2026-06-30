# src/app/services.py

class AIService:
    """
    This class houses your actual backend business functions.
    """
    async def format_prompt(self, user_prompt: str) -> str:
        # Put your core logic or third-party client calls here
        return f"Processed Prompt: {user_prompt.strip()}"