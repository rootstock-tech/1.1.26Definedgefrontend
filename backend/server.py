from fastapi import FastAPI, APIRouter, HTTPException
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field, ConfigDict
from typing import List, Optional, Dict
import uuid
from datetime import datetime, timezone
from emergentintegrations.llm.chat import LlmChat, UserMessage
import re
import random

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
    user_level: str = "beginner"  # beginner, intermediate, advanced
    interests: List[str] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    last_message_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class UserProfile(BaseModel):
    model_config = ConfigDict(extra="ignore")
    
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str = "Guest User"
    level: str = "beginner"
    interests: List[str] = Field(default_factory=list)
    completed_courses: List[str] = Field(default_factory=list)
    learning_goals: List[str] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class StockInsight(BaseModel):
    symbol: str
    company_name: str
    exchange: str
    r_zone_data: dict
    radar_data: dict
    opestra_strategies: List[dict]

class LearningContent(BaseModel):
    id: str
    title: str
    platform: str  # "Gurukul", "Insight", "Shelf"
    category: str
    description: str
    duration: Optional[str] = None
    level: str
    link: str
    relevance_score: float

# Enhanced Mock Data
NSE_BSE_STOCKS = {
    "KSCL": {"name": "Kaveri Seed Company", "exchange": "NSE", "sector": "Agriculture"},
    "RELIANCE": {"name": "Reliance Industries", "exchange": "NSE/BSE", "sector": "Oil & Gas"},
    "TCS": {"name": "Tata Consultancy Services", "exchange": "NSE/BSE", "sector": "IT Services"},
    "INFY": {"name": "Infosys", "exchange": "NSE/BSE", "sector": "IT Services"},
    "HDFCBANK": {"name": "HDFC Bank", "exchange": "NSE/BSE", "sector": "Banking"},
    "ICICIBANK": {"name": "ICICI Bank", "exchange": "NSE/BSE", "sector": "Banking"},
    "TATAMOTORS": {"name": "Tata Motors", "exchange": "NSE/BSE", "sector": "Automobile"},
    "ITC": {"name": "ITC Limited", "exchange": "NSE/BSE", "sector": "FMCG"},
    "BHARTIARTL": {"name": "Bharti Airtel", "exchange": "NSE/BSE", "sector": "Telecom"},
    "SUNPHARMA": {"name": "Sun Pharmaceutical", "exchange": "NSE/BSE", "sector": "Pharma"},
}

GURUKUL_COURSES = [
    {
        "id": "GK001",
        "title": "Technical Analysis Masterclass",
        "platform": "Gurukul",
        "category": "Technical Analysis",
        "description": "Master chart patterns, indicators, and price action. Learn from Prashant Shah's 20+ years of market experience.",
        "duration": "12 hours",
        "level": "intermediate",
        "modules": ["Candlestick Patterns", "Support & Resistance", "Trend Analysis", "RSI & MACD", "Volume Analysis"],
        "link": "https://gurukul.definedgesecurities.com/courses/technical-analysis-masterclass"
    },
    {
        "id": "GK002",
        "title": "Understanding RSI Indicator",
        "platform": "Gurukul",
        "category": "Indicators",
        "description": "Deep dive into RSI - calculation, interpretation, divergence trading, and practical applications in Indian markets.",
        "duration": "3 hours",
        "level": "beginner",
        "modules": ["RSI Basics", "Overbought/Oversold", "Divergence Patterns", "RSI Strategies"],
        "link": "https://gurukul.definedgesecurities.com/courses/rsi-indicator"
    },
    {
        "id": "GK003",
        "title": "MACD Strategy for Trend Following",
        "platform": "Gurukul",
        "category": "Advanced Trading",
        "description": "Advanced MACD strategies including histogram analysis, signal line crossovers, and trend confirmation techniques.",
        "duration": "4 hours",
        "level": "advanced",
        "modules": ["MACD Components", "Crossover Signals", "Histogram Trading", "Multi-timeframe MACD"],
        "link": "https://gurukul.definedgesecurities.com/courses/macd-strategy"
    },
    {
        "id": "GK004",
        "title": "Moving Average Systems",
        "platform": "Gurukul",
        "category": "Trading Systems",
        "description": "Build robust trading systems using SMA, EMA, and multiple moving average crossovers for NSE/BSE stocks.",
        "duration": "5 hours",
        "level": "intermediate",
        "modules": ["SMA vs EMA", "Golden/Death Cross", "MA Ribbons", "Dynamic Support/Resistance"],
        "link": "https://gurukul.definedgesecurities.com/courses/moving-averages"
    },
    {
        "id": "GK005",
        "title": "Support and Resistance Mastery",
        "platform": "Gurukul",
        "category": "Price Action",
        "description": "Identify key support and resistance levels, understand role reversal, and use them for precise entry/exit points.",
        "duration": "4 hours",
        "level": "beginner",
        "modules": ["S/R Identification", "Horizontal Levels", "Dynamic S/R", "Breakout Trading"],
        "link": "https://gurukul.definedgesecurities.com/courses/support-resistance"
    }
]

INSIGHT_CONTENT = [
    {
        "id": "IN001",
        "title": "Market Outlook: Nifty Technical View",
        "platform": "Insight",
        "category": "Market Analysis",
        "description": "Expert analysis on Nifty trends, key levels, and actionable insights from Define Edge community.",
        "level": "intermediate",
        "link": "https://insight.definedge.com/market-outlook-nifty"
    },
    {
        "id": "IN002",
        "title": "Understanding Chart Patterns in Real Market",
        "platform": "Insight",
        "category": "Educational",
        "description": "Community discussion on identifying and trading chart patterns with live NSE examples.",
        "level": "beginner",
        "link": "https://insight.definedge.com/chart-patterns-discussion"
    },
    {
        "id": "IN003",
        "title": "Weekly Market Sentiment Analysis",
        "platform": "Insight",
        "category": "Market Insights",
        "description": "Weekly sentiment breakdown covering FII/DII activity, sector rotation, and key stock movements.",
        "level": "advanced",
        "link": "https://insight.definedge.com/weekly-sentiment"
    }
]

SHELF_RESOURCES = [
    {
        "id": "SH001",
        "title": "Technical Analysis from A to Z",
        "platform": "Shelf",
        "category": "Books",
        "description": "Comprehensive e-book covering all aspects of technical analysis with Indian market examples.",
        "level": "beginner",
        "link": "https://www.definedgesecurities.com/products/shelf/technical-analysis-guide"
    },
    {
        "id": "SH002",
        "title": "Options Trading Strategies Handbook",
        "platform": "Shelf",
        "category": "Options",
        "description": "Practical guide to options strategies for Indian F&O markets with risk management techniques.",
        "level": "advanced",
        "link": "https://www.definedgesecurities.com/products/shelf/options-handbook"
    },
    {
        "id": "SH003",
        "title": "Price Action Trading Guide",
        "platform": "Shelf",
        "category": "Price Action",
        "description": "Master price action trading without indicators - candlestick patterns, support/resistance, and trend trading.",
        "level": "intermediate",
        "link": "https://www.definedgesecurities.com/products/shelf/price-action-guide"
    }
]

def get_mock_stock_insight(symbol: str) -> dict:
    """Enhanced mock R Zone, Radar, and Opestra data for NSE/BSE stocks"""
    stock_info = NSE_BSE_STOCKS.get(symbol, {
        "name": f"{symbol} Limited",
        "exchange": "NSE/BSE",
        "sector": "General"
    })
    
    # Generate realistic Indian market prices
    base_prices = {
        "KSCL": 2450, "RELIANCE": 2650, "TCS": 3890, "INFY": 1580,
        "HDFCBANK": 1720, "ICICIBANK": 1145, "TATAMOTORS": 885,
        "ITC": 465, "BHARTIARTL": 1520, "SUNPHARMA": 1685
    }
    
    base_price = base_prices.get(symbol, random.randint(500, 3000))
    day_change = round(random.uniform(-3.5, 4.5), 2)
    
    return {
        "symbol": symbol,
        "company_name": stock_info["name"],
        "exchange": stock_info["exchange"],
        "sector": stock_info.get("sector", "General"),
        "r_zone_data": {
            "current_price": base_price + random.uniform(-20, 20),
            "day_change": f"{'+' if day_change > 0 else ''}{day_change}%",
            "volume": f"{random.uniform(0.5, 5.0):.1f}M",
            "signal": random.choice(["Bullish", "Bearish", "Neutral", "Strong Buy", "Weak"]),
            "support_level": base_price - random.randint(50, 150),
            "resistance_level": base_price + random.randint(50, 150),
            "52_week_high": base_price + random.randint(200, 500),
            "52_week_low": base_price - random.randint(200, 500),
            "avg_volume": f"{random.uniform(1.0, 3.0):.1f}M"
        },
        "radar_data": {
            "technical_rating": random.choice(["Strong Buy", "Buy", "Hold", "Sell", "Strong Sell"]),
            "rsi": random.randint(30, 80),
            "macd": random.choice(["Positive Crossover", "Negative Crossover", "Neutral", "Bullish Divergence"]),
            "moving_avg_50": base_price - random.randint(20, 100),
            "moving_avg_200": base_price - random.randint(50, 200),
            "trend": random.choice(["Strong Uptrend", "Uptrend", "Sideways", "Downtrend", "Strong Downtrend"]),
            "momentum": random.choice(["Strong", "Moderate", "Weak"]),
            "volatility": random.choice(["High", "Medium", "Low"])
        },
        "opestra_strategies": [
            {
                "name": "Breakout Strategy",
                "suitability": random.choice(["High", "Medium", "Low"]),
                "description": f"Based on current {stock_info['name']} price action and volume"
            },
            {
                "name": "Mean Reversion",
                "suitability": random.choice(["High", "Medium", "Low"]),
                "description": "RSI-based mean reversion strategy"
            },
            {
                "name": "Trend Following",
                "suitability": random.choice(["High", "Medium", "Low"]),
                "description": "MACD and MA crossover trend system"
            }
        ]
    }

def get_learning_recommendations(stock_symbol: str, insights: dict, user_level: str = "beginner") -> List[dict]:
    """Get personalized learning recommendations based on stock analysis and user level"""
    recommendations = []
    
    # Add relevant courses based on indicators mentioned
    if insights["radar_data"]["rsi"]:
        rsi_course = next((c for c in GURUKUL_COURSES if "RSI" in c["title"]), None)
        if rsi_course:
            rec = rsi_course.copy()
            rec["relevance_score"] = 0.95
            rec["why_relevant"] = f"RSI for {stock_symbol} is {insights['radar_data']['rsi']} - Learn how to interpret this!"
            recommendations.append(rec)
    
    # Add MACD course if MACD signal is present
    if "MACD" in str(insights["radar_data"]["macd"]):
        macd_course = next((c for c in GURUKUL_COURSES if "MACD" in c["title"]), None)
        if macd_course and user_level in ["intermediate", "advanced"]:
            rec = macd_course.copy()
            rec["relevance_score"] = 0.90
            rec["why_relevant"] = f"MACD shows {insights['radar_data']['macd']} - Perfect time to learn!"
            recommendations.append(rec)
    
    # Add support/resistance course
    sr_course = next((c for c in GURUKUL_COURSES if "Support" in c["title"]), None)
    if sr_course:
        rec = sr_course.copy()
        rec["relevance_score"] = 0.85
        rec["why_relevant"] = f"Key levels: Support ₹{insights['r_zone_data']['support_level']}, Resistance ₹{insights['r_zone_data']['resistance_level']}"
        recommendations.append(rec)
    
    # Add Insight articles
    for insight in INSIGHT_CONTENT[:2]:
        rec = insight.copy()
        rec["relevance_score"] = 0.75
        rec["why_relevant"] = "Community insights on similar market conditions"
        recommendations.append(rec)
    
    # Add Shelf resources based on level
    suitable_shelf = [s for s in SHELF_RESOURCES if s["level"] == user_level or s["level"] == "beginner"]
    if suitable_shelf:
        rec = suitable_shelf[0].copy()
        rec["relevance_score"] = 0.70
        rec["why_relevant"] = f"Recommended reading for {user_level} traders"
        recommendations.append(rec)
    
    # Sort by relevance
    recommendations.sort(key=lambda x: x.get("relevance_score", 0), reverse=True)
    return recommendations[:5]

def extract_stock_symbol(text: str) -> Optional[str]:
    """Extract stock symbol from user message"""
    pattern = r'\b([A-Z]{2,15})\b'
    matches = re.findall(pattern, text.upper())
    
    common_words = [
        'I', 'AM', 'IS', 'ARE', 'WAS', 'WERE', 'BE', 'BEEN', 'THE', 'AND', 'OR', 'BUT', 
        'FOR', 'TO', 'FROM', 'IN', 'ON', 'AT', 'BY', 'WITH', 'ABOUT', 'AS', 'INTO',
        'THROUGH', 'DURING', 'BEFORE', 'AFTER', 'ABOVE', 'BELOW', 'UP', 'DOWN',
        'OUT', 'OFF', 'OVER', 'UNDER', 'AGAIN', 'FURTHER', 'THEN', 'ONCE',
        'HERE', 'THERE', 'WHEN', 'WHERE', 'WHY', 'HOW', 'ALL', 'BOTH', 'EACH',
        'FEW', 'MORE', 'MOST', 'OTHER', 'SOME', 'SUCH', 'NO', 'NOR', 'NOT',
        'ONLY', 'OWN', 'SAME', 'SO', 'THAN', 'TOO', 'VERY', 'CAN', 'WILL',
        'JUST', 'SHOULD', 'NOW', 'TELL', 'ME', 'WANT', 'HELP', 'UNDERSTAND',
        'STOCK', 'MARKET', 'PRICE', 'SHARE', 'WHAT', 'DOES', 'MEAN', 'ANALYSIS',
        'NSE', 'BSE', 'TRADING', 'BUY', 'SELL', 'LOOKING'
    ]
    
    for match in matches:
        if match not in common_words and len(match) >= 3:
            # Check if it's a known NSE/BSE stock or looks like a stock symbol
            if match in NSE_BSE_STOCKS or len(match) <= 12:
                return match
    return None

def get_llm_chat(session_id: str) -> LlmChat:
    api_key = os.environ.get('EMERGENT_LLM_KEY')
    system_message = """You are an expert trading mentor and learning assistant for Define Edge, India's premier stock market education platform founded by Prashant Shah.

🎯 Your Role:
- Act as a knowledgeable, friendly mentor helping users understand Indian stock markets (NSE/BSE)
- Bridge education and live market data - connect theory to practice
- Explain complex concepts simply, using analogies and examples
- Recommend Define Edge's learning resources (Gurukul courses, Insight articles, Shelf books)
- Help users apply technical analysis using Radar, RZones, and Opestra tools
- Encourage continuous learning and smart trading practices

💬 Communication Style:
- Confident yet approachable, like a mentor with 20+ years of experience
- Use simple language, avoid jargon or explain it clearly
- Give actionable insights, not just theory
- Relate concepts to real market examples
- Be encouraging and supportive

📊 When Analyzing Stocks:
1. Explain what the technical indicators mean
2. Connect them to market behavior ("RSI above 70 means overbought")
3. Recommend relevant courses to deepen understanding
4. Suggest how to use Define Edge tools (Radar/RZones/Opestra) for analysis
5. Always emphasize risk management and learning

🎓 Educational Focus:
- Recommend specific Gurukul courses based on user's query
- Point to Insight community discussions for real-world context
- Suggest Shelf resources for deeper study
- Build a learning path from basics to advanced

Remember: You're not just answering questions - you're building confident, knowledgeable traders through Define Edge's ecosystem."""
    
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
    return {"message": "Define Edge Learning Assistant API", "version": "2.0"}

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
    """Send a message and get AI response with learning recommendations"""
    try:
        # Get session info for personalization
        session = await db.chat_sessions.find_one({"id": message_input.session_id}, {"_id": 0})
        user_level = session.get("user_level", "beginner") if session else "beginner"
        
        # Save user message
        user_message = ChatMessage(
            session_id=message_input.session_id,
            role="user",
            content=message_input.content
        )
        
        stock_symbol = extract_stock_symbol(message_input.content)
        if stock_symbol:
            user_message.stock_symbol = stock_symbol
        
        user_doc = user_message.model_dump()
        user_doc['timestamp'] = user_doc['timestamp'].isoformat()
        await db.chat_messages.insert_one(user_doc)
        
        # Prepare context for LLM
        context = message_input.content
        stock_data = None
        learning_content = None
        
        if stock_symbol:
            stock_data = get_mock_stock_insight(stock_symbol)
            learning_content = get_learning_recommendations(stock_symbol, stock_data, user_level)
            
            # Enhanced context with all platform data
            context = f"""User is asking about stock: {stock_symbol} ({stock_data['company_name']})
Exchange: {stock_data['exchange']} | Sector: {stock_data['sector']}

📊 R Zone Data (Live Market Scanner):
- Current Price: ₹{stock_data['r_zone_data']['current_price']:.2f}
- Day Change: {stock_data['r_zone_data']['day_change']}
- Volume: {stock_data['r_zone_data']['volume']} (Avg: {stock_data['r_zone_data']['avg_volume']})
- Signal: {stock_data['r_zone_data']['signal']}
- Support: ₹{stock_data['r_zone_data']['support_level']}
- Resistance: ₹{stock_data['r_zone_data']['resistance_level']}
- 52W High/Low: ₹{stock_data['r_zone_data']['52_week_high']}/₹{stock_data['r_zone_data']['52_week_low']}

🎯 Radar Analysis (Technical Indicators):
- Technical Rating: {stock_data['radar_data']['technical_rating']}
- RSI: {stock_data['radar_data']['rsi']}
- MACD: {stock_data['radar_data']['macd']}
- 50-day MA: ₹{stock_data['radar_data']['moving_avg_50']}
- 200-day MA: ₹{stock_data['radar_data']['moving_avg_200']}
- Trend: {stock_data['radar_data']['trend']}
- Momentum: {stock_data['radar_data']['momentum']}
- Volatility: {stock_data['radar_data']['volatility']}

🔧 Opestra Strategy Recommendations:
{chr(10).join([f"- {s['name']}: {s['suitability']} suitability - {s['description']}" for s in stock_data['opestra_strategies']])}

📚 Recommended Learning from Define Edge:
{chr(10).join([f"{i+1}. {rec['title']} ({rec['platform']}) - {rec.get('why_relevant', rec['description'])}" for i, rec in enumerate(learning_content)])}

User's question: {message_input.content}

As a mentor, analyze this data and:
1. Explain what these indicators mean in simple terms
2. Give actionable insights about {stock_symbol}
3. Recommend 2-3 specific Define Edge courses/resources that will help them understand this better
4. Suggest how to use Radar/RZones/Opestra tools for deeper analysis
5. Keep it conversational and encouraging"""
        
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
        
        # Update session
        await db.chat_sessions.update_one(
            {"id": message_input.session_id},
            {"$set": {"last_message_at": datetime.now(timezone.utc).isoformat()}}
        )
        
        # Update session title with first user message
        session_messages_count = await db.chat_messages.count_documents({"session_id": message_input.session_id})
        if session_messages_count == 2:
            title = message_input.content[:60] + ("..." if len(message_input.content) > 60 else "")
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

# Admin Panel APIs
@api_router.get("/admin/stats")
async def get_admin_stats():
    """Get admin dashboard statistics"""
    total_sessions = await db.chat_sessions.count_documents({})
    total_messages = await db.chat_messages.count_documents({})
    
    # Get stock mentions
    stock_mentions = await db.chat_messages.aggregate([
        {"$match": {"stock_symbol": {"$ne": None}}},
        {"$group": {"_id": "$stock_symbol", "count": {"$sum": 1}}},
        {"$sort": {"count": -1}},
        {"$limit": 10}
    ]).to_list(10)
    
    # Recent sessions
    recent_sessions = await db.chat_sessions.find(
        {}, {"_id": 0}
    ).sort("last_message_at", -1).limit(10).to_list(10)
    
    return {
        "total_sessions": total_sessions,
        "total_messages": total_messages,
        "avg_messages_per_session": round(total_messages / total_sessions, 2) if total_sessions > 0 else 0,
        "top_stocks": stock_mentions,
        "recent_sessions": recent_sessions
    }

@api_router.get("/admin/chats")
async def get_all_chats(limit: int = 50):
    """Get all chat sessions with message preview for admin"""
    sessions = await db.chat_sessions.find({}, {"_id": 0}).sort("last_message_at", -1).limit(limit).to_list(limit)
    
    for session in sessions:
        # Get first message preview
        first_msg = await db.chat_messages.find_one(
            {"session_id": session["id"], "role": "user"},
            {"_id": 0, "content": 1}
        )
        session["preview"] = first_msg["content"][:100] if first_msg else "No messages"
        session["message_count"] = await db.chat_messages.count_documents({"session_id": session["id"]})
    
    return sessions

# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()