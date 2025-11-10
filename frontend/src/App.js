import { useState, useEffect, useRef } from "react";
import "@/App.css";
import axios from "axios";
import { BrowserRouter, Routes, Route } from "react-router-dom";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { ScrollArea } from "@/components/ui/scroll-area";
import { Card } from "@/components/ui/card";
import { Send, Plus, MessageSquare, TrendingUp, BookOpen, Sparkles, Settings, GraduationCap, Target, Video } from "lucide-react";
import { toast } from "sonner";
import AdminPanel from "./AdminPanel";
import ExplainerDemo from "./pages/ExplainerDemo";

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

function ChatInterface() {
  const [sessions, setSessions] = useState([]);
  const [currentSession, setCurrentSession] = useState(null);
  const [messages, setMessages] = useState([]);
  const [inputMessage, setInputMessage] = useState("");
  const [isLoading, setIsLoading] = useState(false);
  const [stockData, setStockData] = useState(null);
  const [learningContent, setLearningContent] = useState(null);
  const [showAdmin, setShowAdmin] = useState(false);
  const messagesEndRef = useRef(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  useEffect(() => {
    loadSessions();
  }, []);

  const loadSessions = async () => {
    try {
      const response = await axios.get(`${API}/chat/sessions`);
      setSessions(response.data);
      if (response.data.length === 0) {
        createNewSession();
      } else {
        selectSession(response.data[0]);
      }
    } catch (error) {
      console.error("Error loading sessions:", error);
    }
  };

  const createNewSession = async () => {
    try {
      const response = await axios.post(`${API}/chat/new`);
      const newSession = response.data;
      setSessions([newSession, ...sessions]);
      setCurrentSession(newSession);
      setMessages([]);
      setStockData(null);
    } catch (error) {
      console.error("Error creating session:", error);
      toast.error("Failed to create new chat");
    }
  };

  const selectSession = async (session) => {
    setCurrentSession(session);
    try {
      const response = await axios.get(`${API}/chat/history/${session.id}`);
      setMessages(response.data);
      setStockData(null);
    } catch (error) {
      console.error("Error loading messages:", error);
    }
  };

  const sendMessage = async () => {
    if (!inputMessage.trim() || !currentSession) return;

    const userMsg = inputMessage;
    setInputMessage("");
    setIsLoading(true);

    // Optimistically add user message
    const tempUserMsg = {
      role: "user",
      content: userMsg,
      timestamp: new Date().toISOString(),
    };
    setMessages([...messages, tempUserMsg]);

    try {
      const response = await axios.post(`${API}/chat/message`, {
        session_id: currentSession.id,
        content: userMsg,
      });

      // Update messages with actual server response (replace temp message with real ones)
      setMessages(prevMessages => {
        const withoutTemp = prevMessages.slice(0, -1);
        return [...withoutTemp, response.data.user_message, response.data.ai_message];
      });
      
      if (response.data.stock_data) {
        setStockData(response.data.stock_data);
        setLearningContent(response.data.learning_content);
      } else {
        setStockData(null);
        setLearningContent(null);
      }

      loadSessions();
    } catch (error) {
      console.error("Error sending message:", error);
      toast.error("Failed to send message");
    } finally {
      setIsLoading(false);
    }
  };

  const handleKeyPress = (e) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      sendMessage();
    }
  };

  if (showAdmin) {
    return <AdminPanel onBack={() => setShowAdmin(false)} />;
  }

  return (
    <>
      <div className="chat-container">
        {/* Sidebar */}
        <div className="sidebar">
          <div className="sidebar-header">
            <div className="brand">
              <TrendingUp className="brand-icon" />
              <div>
                <h1 className="brand-title">Definedge</h1>
                <p className="brand-subtitle">Learning Assistant</p>
              </div>
            </div>
            <Button
              onClick={createNewSession}
              className="new-chat-btn"
              data-testid="new-chat-button"
            >
              <Plus size={18} />
              New Chat
            </Button>
            <Button
              onClick={() => setShowAdmin(true)}
              style={{
                width: "100%",
                marginTop: "12px",
                background: "var(--definedge-blue)",
                color: "white",
                height: "40px",
                borderRadius: "10px",
                fontSize: "14px"
              }}
              data-testid="admin-panel-button"
            >
              <Settings size={16} style={{ marginRight: "6px" }} />
              Admin Panel
            </Button>
            <Button
              onClick={() => window.open('/explainer', '_blank')}
              style={{
                width: "100%",
                marginTop: "12px",
                background: "var(--definedge-gold)",
                color: "var(--definedge-dark-blue)",
                height: "40px",
                borderRadius: "10px",
                fontSize: "14px"
              }}
              data-testid="video-demo-button"
            >
              <Video size={16} style={{ marginRight: "6px" }} />
              Video Demo
            </Button>
          </div>

          <ScrollArea className="sessions-list">
            {sessions.map((session) => (
              <div
                key={session.id}
                className={`session-item ${
                  currentSession?.id === session.id ? "active" : ""
                }`}
                onClick={() => selectSession(session)}
                data-testid={`session-${session.id}`}
              >
                <MessageSquare size={16} />
                <span className="session-title">{session.title}</span>
              </div>
            ))}
          </ScrollArea>
        </div>

        {/* Main Chat Area */}
        <div className="main-chat">
          {messages.length === 0 ? (
            <div className="welcome-screen">
              <div className="welcome-content">
                <div className="welcome-icon">
                  <Sparkles size={48} />
                </div>
                <h2 className="welcome-title">Welcome to Definedge Learning Assistant</h2>
                <p className="welcome-subtitle">
                  Ask me about any stock and I'll help you understand it with insights from R Zone & Radar,
                  plus recommend relevant courses from Gurukul, Insight, and Shelf.
                </p>
                <div className="welcome-examples">
                  <div className="example-card">
                    <TrendingUp size={20} />
                    <span>"Tell me about KSCL stock"</span>
                  </div>
                  <div className="example-card">
                    <BookOpen size={20} />
                    <span>"What does RSI mean?"</span>
                  </div>
                  <div className="example-card">
                    <MessageSquare size={20} />
                    <span>"Help me understand support levels"</span>
                  </div>
                </div>
              </div>
            </div>
          ) : (
            <ScrollArea className="messages-area">
              <div className="messages-container">
                {messages.map((msg, index) => (
                  <div
                    key={index}
                    className={`message ${msg.role}`}
                    data-testid={`message-${msg.role}-${index}`}
                  >
                    <div className="message-avatar">
                      {msg.role === "user" ? (
                        <div className="user-avatar">You</div>
                      ) : (
                        <TrendingUp size={20} />
                      )}
                    </div>
                    <div className="message-content">
                      <p className="message-text">{msg.content}</p>
                      {msg.stock_symbol && msg.role === "user" && (
                        <span className="stock-badge">{msg.stock_symbol}</span>
                      )}
                    </div>
                  </div>
                ))}
                {isLoading && (
                  <div className="message assistant">
                    <div className="message-avatar">
                      <TrendingUp size={20} />
                    </div>
                    <div className="message-content">
                      <div className="typing-indicator">
                        <span></span>
                        <span></span>
                        <span></span>
                      </div>
                    </div>
                  </div>
                )}
                <div ref={messagesEndRef} />
              </div>
            </ScrollArea>
          )}

          {/* Input Area */}
          <div className="input-area">
            <div className="input-container">
              <Input
                type="text"
                placeholder="Ask about any stock (e.g., KSCL, RELIANCE)..."
                value={inputMessage}
                onChange={(e) => setInputMessage(e.target.value)}
                onKeyPress={handleKeyPress}
                disabled={isLoading}
                className="chat-input"
                data-testid="chat-input"
              />
              <Button
                onClick={sendMessage}
                disabled={isLoading || !inputMessage.trim()}
                className="send-button"
                data-testid="send-button"
              >
                <Send size={18} />
              </Button>
            </div>
          </div>
        </div>

        {/* Stock Insights Panel */}
        {stockData && (
          <div className="insights-panel" key="insights-panel">
            <Card className="insights-card">
              <h3 className="insights-title">
                <TrendingUp size={20} />
                {stockData.symbol} - {stockData.company_name}
              </h3>
              
              <div style={{ fontSize: "12px", color: "var(--text-secondary)", marginBottom: "16px" }}>
                {stockData.exchange} | {stockData.sector}
              </div>

              <div className="insight-section">
                <h4 className="section-title">
                  <Target size={14} />
                  R Zone Data
                </h4>
                <div className="data-grid">
                  <div className="data-item">
                    <span className="data-label">Price</span>
                    <span className="data-value">₹{stockData.r_zone_data.current_price.toFixed(2)}</span>
                  </div>
                  <div className="data-item">
                    <span className="data-label">Change</span>
                    <span className={`data-value ${stockData.r_zone_data.day_change.includes('+') ? 'positive' : 'negative'}`}>
                      {stockData.r_zone_data.day_change}
                    </span>
                  </div>
                  <div className="data-item">
                    <span className="data-label">Signal</span>
                    <span className="data-value">{stockData.r_zone_data.signal}</span>
                  </div>
                  <div className="data-item">
                    <span className="data-label">Support</span>
                    <span className="data-value">₹{stockData.r_zone_data.support_level}</span>
                  </div>
                  <div className="data-item">
                    <span className="data-label">Resistance</span>
                    <span className="data-value">₹{stockData.r_zone_data.resistance_level}</span>
                  </div>
                </div>
              </div>

              <div className="insight-section">
                <h4 className="section-title">
                  <TrendingUp size={14} />
                  Radar Analysis
                </h4>
                <div className="data-grid">
                  <div className="data-item">
                    <span className="data-label">Rating</span>
                    <span className="data-value">{stockData.radar_data.technical_rating}</span>
                  </div>
                  <div className="data-item">
                    <span className="data-label">RSI</span>
                    <span className="data-value">{stockData.radar_data.rsi}</span>
                  </div>
                  <div className="data-item">
                    <span className="data-label">MACD</span>
                    <span className="data-value">{stockData.radar_data.macd}</span>
                  </div>
                  <div className="data-item">
                    <span className="data-label">Trend</span>
                    <span className="data-value">{stockData.radar_data.trend}</span>
                  </div>
                </div>
              </div>

              {stockData.opestra_strategies && (
                <div className="insight-section">
                  <h4 className="section-title">Opestra Strategies</h4>
                  <div style={{ display: "flex", flexDirection: "column", gap: "8px" }}>
                    {stockData.opestra_strategies.map((strategy, idx) => (
                      <div key={idx} style={{
                        padding: "10px 12px",
                        background: "rgba(243, 183, 0, 0.05)",
                        border: "1px solid rgba(243, 183, 0, 0.2)",
                        borderRadius: "8px",
                        fontSize: "13px"
                      }}>
                        <div style={{ fontWeight: 700, color: "var(--definedge-blue)", marginBottom: "4px" }}>
                          {strategy.name}
                        </div>
                        <div style={{ color: "var(--text-secondary)", fontSize: "12px" }}>
                          Suitability: {strategy.suitability}
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </Card>

            {/* Learning Recommendations */}
            {learningContent && learningContent.length > 0 && (
              <div className="learning-recommendations">
                <h3 style={{
                  fontFamily: "Space Grotesk, sans-serif",
                  fontSize: "18px",
                  fontWeight: 700,
                  color: "var(--definedge-blue)",
                  marginBottom: "16px",
                  display: "flex",
                  alignItems: "center",
                  gap: "8px"
                }}>
                  <GraduationCap size={20} style={{ color: "var(--definedge-gold)" }} />
                  Recommended Learning
                </h3>
                {learningContent.slice(0, 3).map((item, idx) => (
                  <div key={idx} className="learning-item" data-testid={`learning-item-${idx}`}>
                    <div className="learning-item-platform">{item.platform}</div>
                    <div className="learning-item-title">{item.title}</div>
                    <div className="learning-item-desc">
                      {item.why_relevant || item.description}
                    </div>
                    {item.duration && (
                      <div style={{ fontSize: "11px", color: "var(--text-secondary)", marginTop: "6px" }}>
                        Duration: {item.duration} | Level: {item.level}
                      </div>
                    )}
                  </div>
                ))}
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
}

function App() {
  return (
    <div className="App">
      <BrowserRouter>
        <Routes>
          <Route path="/" element={<ChatInterface />} />
          <Route path="/explainer" element={<ExplainerDemo />} />
        </Routes>
      </BrowserRouter>
    </div>
  );
}

export default App;