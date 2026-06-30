from fastapi import APIRouter, Depends
from services import AIService

# 1. Initialize the mini-router. 
# We add a prefix so every endpoint here automatically starts with /v1
router = APIRouter(prefix="/v1")

def get_ai_service() -> AIService:
    return AIService()

# 2. Attach your endpoints to this 'router' object instead of 'app'
@router.get("/hello")
async def say_hello():
    return {"message": "Hello from the isolated routes file!"}

@router.get("/goodbye")
async def say_goodbye():
    return {"message": "Goodbye from the isolated routes file!"}

@router.get("/process")
async def process_text(
    prompt: str, 
    # FastAPI automatically provisions the service instance here
    ai_service: AIService = Depends(get_ai_service)
):
    # The route function is now a clean "thin controller"
    result = await ai_service.format_prompt(prompt)
    return {"status": "success", "data": result}