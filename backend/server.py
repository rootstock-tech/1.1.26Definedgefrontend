from fastapi import FastAPI, APIRouter, HTTPException
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field, ConfigDict
from typing import List, Optional
import uuid
from datetime import datetime, timezone
from emergentintegrations.llm.chat import LlmChat, UserMessage
import re

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Create the main app without a prefix
app = FastAPI()

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")

# Define Models
class ChatMessage(BaseModel):
    model_config = ConfigDict(extra="ignore")
    
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    session_id: str
    role: str  # "user" or "assistant"
    content: str
    stock_symbol: Optional[str] = None
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class ChatMessageCreate(BaseModel):
    session_id: str
    content: str

class ChatSession(BaseModel):
    model_config = ConfigDict(extra="ignore")
    
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    title: str = "New Chat"
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    last_message_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class StockInsight(BaseModel):
    symbol: str
    r_zone_data: dict
    radar_data: dict

class LearningContent(BaseModel):
    title: str
    category: str
    description: str
    link: str

# Mock Data Functions
def get_mock_stock_insight(symbol: str) -> dict:
    """Mock R Zone and Radar data for a stock"""
    return {
        "symbol": symbol,
        "r_zone_data": {
            "current_price": 2450.75,
            "day_change": "+2.5%",
            "volume": "1.2M",
            "signal": "Bullish",
            "support_level": 2400,
            "resistance_level": 2500
        },
        "radar_data": {
            "technical_rating": "Strong Buy",
            "rsi": 65,
            "macd": "Positive",
            "moving_avg_50": 2380,
            "moving_avg_200": 2250,
            "trend": "Uptrend"
        }
    }

def get_learning_recommendations(stock_symbol: str, insights: dict) -> List[dict]:
    """Mock learning content recommendations from Gurukul/Insight/Shelf"""
    recommendations = [
        {
            "title": "Understanding RSI Indicators",
            "category": "Technical Analysis - Gurukul",
            "description": "Learn how to interpret RSI values and use them for entry/exit decisions",
            "link": "https://gurukul.definedgesecurities.com/courses/rsi-mastery"
        },
        {
            "title": "Support and Resistance Trading",
            "category": "Price Action - Shelf",
            "description": "Master the art of identifying key support and resistance levels",
            "link": "https://www.definedgesecurities.com/products/shelf/support-resistance"
        },
        {
            "title": "MACD Strategy for Trend Following",
            "category": "Advanced Trading - Insight",
            "description": "Advanced MACD strategies for capturing trending moves",
            "link": "https://insight.definedge.com/macd-strategies"
        },
        {
            "title": "Moving Average Crossover Systems",
            "category": "Trading Systems - Gurukul",
            "description": "Build robust trading systems using moving average crossovers",
            "link": "https://gurukul.definedgesecurities.com/courses/ma-systems"
        }
    ]
    return recommendations

# Helper function to extract stock symbols
def extract_stock_symbol(text: str) -> Optional[str]:
    """Extract stock symbol from user message"""
    # Simple pattern matching for stock symbols (uppercase letters)
    pattern = r'\b([A-Z]{2,10})\b'
    matches = re.findall(pattern, text.upper())
    # Filter out common words that might be mistaken for symbols
    common_words = [
        'I', 'AM', 'IS', 'ARE', 'WAS', 'WERE', 'BE', 'BEEN', 'THE', 'AND', 'OR', 'BUT', 
        'FOR', 'TO', 'FROM', 'IN', 'ON', 'AT', 'BY', 'WITH', 'ABOUT', 'AS', 'INTO',
        'THROUGH', 'DURING', 'BEFORE', 'AFTER', 'ABOVE', 'BELOW', 'UP', 'DOWN',
        'OUT', 'OFF', 'OVER', 'UNDER', 'AGAIN', 'FURTHER', 'THEN', 'ONCE',
        'HERE', 'THERE', 'WHEN', 'WHERE', 'WHY', 'HOW', 'ALL', 'BOTH', 'EACH',
        'FEW', 'MORE', 'MOST', 'OTHER', 'SOME', 'SUCH', 'NO', 'NOR', 'NOT',
        'ONLY', 'OWN', 'SAME', 'SO', 'THAN', 'TOO', 'VERY', 'CAN', 'WILL',
        'JUST', 'SHOULD', 'NOW', 'TELL', 'ME', 'WANT', 'HELP', 'UNDERSTAND',
        'STOCK', 'MARKET', 'PRICE', 'SHARE', 'WHAT', 'DOES', 'MEAN'
    ]
    for match in matches:
        if match not in common_words and len(match) >= 3:
            return match
    return None

# Initialize LLM Chat
def get_llm_chat(session_id: str) -> LlmChat:
    api_key = os.environ.get('EMERGENT_LLM_KEY')
    system_message = """You are an intelligent educational assistant for Define Edge, an Indian stock market education platform by Prashant Shah.

Your role is to:
1. Help users understand their stock investments by analyzing data from R Zone and Radar tools
2. Recommend relevant educational content from Gurukul (courses), Insight (community insights), and Shelf (learning resources)
3. Explain technical analysis concepts in simple, approachable language
4. Bridge the gap between market data and learning resources

When a user mentions a stock symbol:
- Analyze the technical indicators provided
- Explain what they mean in simple terms
- Recommend specific courses or resources that can help them understand the concepts better

Be friendly, educational, and focused on helping users learn and grow as investors."""
    
    chat = LlmChat(
        api_key=api_key,
        session_id=session_id,
        system_message=system_message
    )
    chat.with_model("openai", "gpt-4o-mini")
    return chat

# Routes
@api_router.get("/")
async def root():
    return {"message": "Define Edge Chatbot API"}

@api_router.post("/chat/new", response_model=ChatSession)
async def create_new_session():
    """Create a new chat session"""
    session = ChatSession()
    doc = session.model_dump()
    doc['created_at'] = doc['created_at'].isoformat()
    doc['last_message_at'] = doc['last_message_at'].isoformat()
    await db.chat_sessions.insert_one(doc)
    return session

@api_router.get("/chat/sessions", response_model=List[ChatSession])
async def get_chat_sessions():
    """Get all chat sessions"""
    sessions = await db.chat_sessions.find({}, {"_id": 0}).sort("last_message_at", -1).to_list(100)
    for session in sessions:
        if isinstance(session['created_at'], str):
            session['created_at'] = datetime.fromisoformat(session['created_at'])
        if isinstance(session['last_message_at'], str):
            session['last_message_at'] = datetime.fromisoformat(session['last_message_at'])
    return sessions

@api_router.get("/chat/history/{session_id}", response_model=List[ChatMessage])
async def get_chat_history(session_id: str):
    """Get chat history for a session"""
    messages = await db.chat_messages.find(
        {"session_id": session_id}, 
        {"_id": 0}
    ).sort("timestamp", 1).to_list(1000)
    
    for msg in messages:
        if isinstance(msg['timestamp'], str):
            msg['timestamp'] = datetime.fromisoformat(msg['timestamp'])
    
    return messages

@api_router.post("/chat/message")
async def send_message(message_input: ChatMessageCreate):
    """Send a message and get AI response"""
    try:
        # Save user message
        user_message = ChatMessage(
            session_id=message_input.session_id,
            role="user",
            content=message_input.content
        )
        
        # Extract stock symbol if present
        stock_symbol = extract_stock_symbol(message_input.content)
        if stock_symbol:
            user_message.stock_symbol = stock_symbol
        
        # Save to database
        user_doc = user_message.model_dump()
        user_doc['timestamp'] = user_doc['timestamp'].isoformat()
        await db.chat_messages.insert_one(user_doc)
        
        # Prepare context for LLM
        context = message_input.content
        stock_data = None
        learning_content = None
        
        if stock_symbol:
            # Get mock stock data
            stock_data = get_mock_stock_insight(stock_symbol)
            learning_content = get_learning_recommendations(stock_symbol, stock_data)
            
            # Add context to the message
            context = f"""User is asking about stock: {stock_symbol}

R Zone Data (Real-time Market Scanner):
- Current Price: ₹{stock_data['r_zone_data']['current_price']}
- Day Change: {stock_data['r_zone_data']['day_change']}
- Volume: {stock_data['r_zone_data']['volume']}
- Signal: {stock_data['r_zone_data']['signal']}
- Support: ₹{stock_data['r_zone_data']['support_level']}
- Resistance: ₹{stock_data['r_zone_data']['resistance_level']}

Radar Data (Technical Analysis):
- Technical Rating: {stock_data['radar_data']['technical_rating']}
- RSI: {stock_data['radar_data']['rsi']}
- MACD: {stock_data['radar_data']['macd']}
- 50-day MA: ₹{stock_data['radar_data']['moving_avg_50']}
- 200-day MA: ₹{stock_data['radar_data']['moving_avg_200']}
- Trend: {stock_data['radar_data']['trend']}

User's question: {message_input.content}

Please analyze this data and explain it in simple terms. Also mention that these recommended courses from Define Edge can help:
{chr(10).join([f"- {rec['title']} ({rec['category']}): {rec['description']}" for rec in learning_content])}"""
        
        # Get LLM response
        chat = get_llm_chat(message_input.session_id)
        user_msg = UserMessage(text=context)
        ai_response = await chat.send_message(user_msg)
        
        # Save AI response
        ai_message = ChatMessage(
            session_id=message_input.session_id,
            role="assistant",
            content=ai_response,
            stock_symbol=stock_symbol
        )
        
        ai_doc = ai_message.model_dump()
        ai_doc['timestamp'] = ai_doc['timestamp'].isoformat()
        await db.chat_messages.insert_one(ai_doc)
        
        # Update session last_message_at
        await db.chat_sessions.update_one(
            {"id": message_input.session_id},
            {"$set": {"last_message_at": datetime.now(timezone.utc).isoformat()}}
        )
        
        # Update session title with first user message
        session_messages_count = await db.chat_messages.count_documents({"session_id": message_input.session_id})
        if session_messages_count == 2:  # First user message + first AI response
            title = message_input.content[:50] + ("..." if len(message_input.content) > 50 else "")
            await db.chat_sessions.update_one(
                {"id": message_input.session_id},
                {"$set": {"title": title}}
            )
        
        return {
            "user_message": user_message.model_dump(),
            "ai_message": ai_message.model_dump(),
            "stock_data": stock_data,
            "learning_content": learning_content
        }
        
    except Exception as e:
        logger.error(f"Error in send_message: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@api_router.delete("/chat/session/{session_id}")
async def delete_session(session_id: str):
    """Delete a chat session and its messages"""
    await db.chat_messages.delete_many({"session_id": session_id})
    await db.chat_sessions.delete_one({"id": session_id})
    return {"status": "success"}

# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()