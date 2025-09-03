# main_friendly.py - Modified for Render Deployment
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import logging
import os
from typing import List, Optional
import random

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="CBT Friend Chatbot - MVP",
    description="Natural CBT chatbot with mock responses for demo",
    version="MVP-1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mental health detection (keep this for routing)
MENTAL_HEALTH_KEYWORDS = {
    'depression': ['depressed', 'sad', 'hopeless', 'down', 'blue', 'lonely'],
    'anxiety': ['anxious', 'worried', 'nervous', 'panic', 'scared', 'stressed'],
    'suicidal': ['suicide', 'kill myself', 'end my life', 'want to die'],
    'anger': ['angry', 'furious', 'frustrated', 'mad'],
}

# Mock CBT responses for demo (TEMPORARY - replace when you add your model back)
MOCK_CBT_RESPONSES = [
    "I understand you're feeling anxious. That's completely valid. Can you help me understand what thoughts are going through your mind right now?",
    "Thank you for sharing that with me. Let's try a CBT technique called 'thought challenging.' What evidence do you have that supports this worry?",
    "That's great self-awareness! Now, what evidence might contradict or challenge this thought? Sometimes our minds focus on worst-case scenarios.",
    "Excellent reflection! How might you reframe this situation in a more balanced, realistic way? What would you tell a friend in this situation?",
    "I can see you're working hard on this. Remember, changing thought patterns takes practice. How are you feeling right now compared to when we started?",
    "It sounds like you're experiencing some difficult emotions. Let's pause for a moment - can you notice what you're feeling in your body right now?",
    "That's a very human response to stress. Let's try breaking this down into smaller, more manageable pieces. What's one small step you could take today?",
    "I hear that you're struggling with this situation. What are some thoughts that keep coming up for you when you think about this challenge?"
]

class ChatMessage(BaseModel):
    role: str
    content: str
    timestamp: Optional[str] = None

class CBTChatRequest(BaseModel):
    message: str
    conversation_history: Optional[List[ChatMessage]] = []
    session_id: Optional[str] = "default"

class CBTChatResponse(BaseModel):
    response: str
    therapy_type: str
    mental_health_detected: List[str]
    suggestions: List[str]
    conversation_id: str
    requires_professional_help: bool

def detect_mental_health_issues(text: str) -> List[str]:
    detected = []
    text_lower = text.lower()
    for category, keywords in MENTAL_HEALTH_KEYWORDS.items():
        for keyword in keywords:
            if keyword in text_lower:
                detected.append(category)
                break
    return list(set(detected))

@app.on_event("startup")
async def startup_message():
    logger.info("PocketPsyc CBT Server started successfully!")
    logger.info("Running with mock responses for demo - replace with your T5 model later")

@app.get("/")
async def root():
    return {
        "message": "PocketPsyc CBT Server is running!",
        "status": "healthy",
        "endpoints": ["/health", "/cbt/chat", "/cbt/resources"],
        "note": "Demo version with mock responses"
    }

@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "model_status": "mock_demo",
        "model_type": "CBT_Demo_Bot",
        "server": "Render",
        "endpoints_working": True
    }

# ADD THIS NEW ENDPOINT for your website
@app.post("/api/chat")
async def simple_chat(request: dict):
    """Simple endpoint that matches your website's expected format"""
    try:
        message = request.get("message", "").strip()
        
        if not message:
            raise HTTPException(status_code=400, detail="Message field is required")
        
        # Use your existing logic
        detected_issues = detect_mental_health_issues(message)
        
        # Crisis handling
        if 'suicidal' in detected_issues:
            return {
                "response": "I'm really worried about you right now. Please call 988 or go to the emergency room. Your life matters and you don't have to face this alone.",
                "status": "success"
            }
        
        # Select appropriate mock response based on detected issues
        if 'anxiety' in detected_issues:
            response = random.choice([
                "I understand you're feeling anxious. That's completely valid. Can you help me understand what thoughts are going through your mind right now?",
                "It sounds like you're experiencing some difficult emotions. Let's pause for a moment - can you notice what you're feeling in your body right now?",
                "That's a very human response to stress. Let's try breaking this down into smaller, more manageable pieces."
            ])
        elif 'depression' in detected_issues:
            response = random.choice([
                "Thank you for sharing that with me. Let's try a CBT technique called 'thought challenging.' What evidence do you have that supports this worry?",
                "I can see you're working hard on this. Remember, changing thought patterns takes practice. How are you feeling right now compared to when we started?",
                "I hear that you're struggling with this situation. What are some thoughts that keep coming up for you when you think about this challenge?"
            ])
        else:
            response = random.choice(MOCK_CBT_RESPONSES)
        
        return {
            "response": response,
            "status": "success"
        }
        
    except Exception as e:
        logger.error(f"Error in simple chat: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")

@app.post("/cbt/chat", response_model=CBTChatResponse)
async def natural_chat(request: CBTChatRequest):
    """Your original endpoint - now using mock responses for demo"""
    try:
        detected_issues = detect_mental_health_issues(request.message)
        
        # Crisis handling (keep this safety feature)
        if 'suicidal' in detected_issues:
            return CBTChatResponse(
                response="I'm really worried about you right now. Please call 988 or go to the emergency room. Your life matters and you don't have to face this alone.",
                therapy_type="crisis_intervention",
                mental_health_detected=detected_issues,
                suggestions=["Call 988 now", "Go to ER", "Call someone you trust"],
                conversation_id=request.session_id,
                requires_professional_help=True
            )
        
        # Use mock response for now
        response_text = random.choice(MOCK_CBT_RESPONSES)
        
        # Simple suggestions based on detected issues
        suggestions = []
        if 'anxiety' in detected_issues:
            suggestions = ["Try some deep breathing", "Take things one step at a time", "You're not alone in feeling this way"]
        elif 'depression' in detected_issues:
            suggestions = ["Small steps count", "Be gentle with yourself", "Consider talking to someone you trust"]
        else:
            suggestions = ["Keep sharing", "You're doing great by opening up", "Take care of yourself"]
        
        return CBTChatResponse(
            response=response_text,
            therapy_type="natural_support" if detected_issues else "friendly_chat",
            mental_health_detected=detected_issues,
            suggestions=suggestions,
            conversation_id=request.session_id,
            requires_professional_help=len(detected_issues) > 0
        )
        
    except Exception as e:
        logger.error(f"Error in chat: {str(e)}")
        return CBTChatResponse(
            response="I'm having a moment here, but I'm still with you. What's on your mind?",
            therapy_type="error_recovery",
            mental_health_detected=[],
            suggestions=["Keep talking"],
            conversation_id=request.session_id,
            requires_professional_help=False
        )

@app.get("/cbt/resources")
async def get_resources():
    return {
        "crisis_lines": [
            {"name": "Suicide Prevention Lifeline", "number": "988"},
            {"name": "Crisis Text Line", "number": "Text HOME to 741741"}
        ],
        "tips": [
            "Take deep breaths when overwhelmed",
            "Talk to someone you trust",
            "Be kind to yourself"
        ]
    }

if __name__ == "__main__":
    import uvicorn
    port = int(os.environ.get("PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=port)