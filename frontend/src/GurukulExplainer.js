import { useState } from "react";
import { Card } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { 
  Play, 
  GraduationCap, 
  TrendingUp, 
  Award, 
  BookOpen, 
  Video, 
  CheckCircle,
  ArrowRight,
  Star,
  Users,
  Clock,
  ChevronRight
} from "lucide-react";
import "./GurukulExplainer.css";

export default function GurukulExplainer() {
  const [currentStep, setCurrentStep] = useState(0);
  const [selectedCourse, setSelectedCourse] = useState(null);

  const steps = [
    {
      id: 0,
      title: "Welcome to Gurukul",
      subtitle: "Your path to market mastery starts here",
      icon: <GraduationCap size={64} />,
      content: "Definedge Gurukul is India's premier online stock market education platform, founded by renowned expert Prashant Shah (CMT, CFTe) with 20+ years of experience."
    },
    {
      id: 1,
      title: "Structured Learning Path",
      subtitle: "From beginner to advanced trader",
      icon: <BookOpen size={64} />,
      content: "Master technical analysis through our carefully designed curriculum covering candlestick patterns, indicators, price action, and complete trading systems."
    },
    {
      id: 2,
      title: "Live & Interactive",
      subtitle: "Learn by doing, not just watching",
      icon: <Video size={64} />,
      content: "50+ HD video lessons, live trading sessions, practical assignments, and real NSE/BSE market examples to reinforce your learning."
    },
    {
      id: 3,
      title: "Complete Ecosystem",
      subtitle: "Integrated with powerful tools",
      icon: <TrendingUp size={64} />,
      content: "Apply what you learn immediately with Radar (technical analysis), RZones (market scanning), and Opestra (strategy building) - all seamlessly integrated."
    },
    {
      id: 4,
      title: "Join 10,000+ Traders",
      subtitle: "Start your journey today",
      icon: <Award size={64} />,
      content: "Earn certificates, track your progress, and join a thriving community of successful traders. Start with a 7-day free trial - no credit card required!"
    }
  ];

  const courses = [
    {
      id: 1,
      title: "Technical Analysis Masterclass",
      level: "Intermediate",
      duration: "12 hours",
      students: "5,000+",
      rating: 4.9,
      modules: ["Candlestick Patterns", "Support & Resistance", "Trend Analysis", "RSI & MACD", "Volume Analysis"],
      thumbnail: "📊"
    },
    {
      id: 2,
      title: "Understanding RSI Indicator",
      level: "Beginner",
      duration: "3 hours",
      students: "8,000+",
      rating: 4.8,
      modules: ["RSI Basics", "Overbought/Oversold", "Divergence Patterns", "RSI Strategies"],
      thumbnail: "📈"
    },
    {
      id: 3,
      title: "MACD Strategy for Trend Following",
      level: "Advanced",
      duration: "4 hours",
      students: "3,500+",
      rating: 4.9,
      modules: ["MACD Components", "Crossover Signals", "Histogram Trading", "Multi-timeframe MACD"],
      thumbnail: "📉"
    },
    {
      id: 4,
      title: "Moving Average Systems",
      level: "Intermediate",
      duration: "5 hours",
      students: "6,200+",
      rating: 4.9,
      modules: ["SMA vs EMA", "Golden/Death Cross", "MA Ribbons", "Dynamic Support/Resistance"],
      thumbnail: "〰️"
    },
    {
      id: 5,
      title: "Support and Resistance Mastery",
      level: "Beginner",
      duration: "4 hours",
      students: "9,500+",
      rating: 4.8,
      modules: ["S/R Identification", "Horizontal Levels", "Dynamic S/R", "Breakout Trading"],
      thumbnail: "📐"
    }
  ];

  const nextStep = () => {
    if (currentStep < steps.length - 1) {
      setCurrentStep(currentStep + 1);
    }
  };

  const prevStep = () => {
    if (currentStep > 0) {
      setCurrentStep(currentStep - 1);
    }
  };

  return (
    <div className="gurukul-explainer">
      {/* Hero Section */}
      <div className="explainer-hero">
        <div className="hero-content">
          <div className="hero-icon">
            <GraduationCap size={80} color="#F3B700" />
          </div>
          <h1 className="hero-title">Definedge Gurukul</h1>
          <p className="hero-subtitle">India's #1 Stock Market Education Platform</p>
          <div className="hero-stats">
            <div className="stat-item">
              <Users size={24} />
              <div>
                <div className="stat-value">10,000+</div>
                <div className="stat-label">Students</div>
              </div>
            </div>
            <div className="stat-item">
              <Video size={24} />
              <div>
                <div className="stat-value">50+</div>
                <div className="stat-label">Video Lessons</div>
              </div>
            </div>
            <div className="stat-item">
              <Star size={24} />
              <div>
                <div className="stat-value">4.9</div>
                <div className="stat-label">Average Rating</div>
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Interactive Journey */}
      <div className="explainer-journey">
        <h2 className="section-title">Your Learning Journey</h2>
        
        {/* Progress Bar */}
        <div className="progress-container">
          <div className="progress-bar">
            {steps.map((step, index) => (
              <div 
                key={step.id}
                className={`progress-step ${index <= currentStep ? 'active' : ''} ${index === currentStep ? 'current' : ''}`}
                onClick={() => setCurrentStep(index)}
              >
                <div className="step-circle">{index + 1}</div>
                <div className="step-label">{step.title.split(' ')[0]}</div>
              </div>
            ))}
          </div>
        </div>

        {/* Current Step Content */}
        <Card className="step-content-card">
          <div className="step-content">
            <div className="step-icon">
              {steps[currentStep].icon}
            </div>
            <h3 className="step-title">{steps[currentStep].title}</h3>
            <p className="step-subtitle">{steps[currentStep].subtitle}</p>
            <p className="step-description">{steps[currentStep].content}</p>
            
            <div className="step-navigation">
              <Button 
                onClick={prevStep} 
                disabled={currentStep === 0}
                style={{ visibility: currentStep === 0 ? 'hidden' : 'visible' }}
                data-testid="prev-step-button"
              >
                Previous
              </Button>
              <div className="step-indicator">
                {currentStep + 1} / {steps.length}
              </div>
              {currentStep < steps.length - 1 ? (
                <Button 
                  onClick={nextStep}
                  style={{ background: "var(--definedge-gold)", color: "var(--definedge-dark-blue)" }}
                  data-testid="next-step-button"
                >
                  Next <ArrowRight size={16} style={{ marginLeft: "6px" }} />
                </Button>
              ) : (
                <Button 
                  style={{ background: "var(--definedge-gold)", color: "var(--definedge-dark-blue)" }}
                  data-testid="start-trial-button"
                >
                  Start Free Trial
                </Button>
              )}
            </div>
          </div>
        </Card>
      </div>

      {/* Course Showcase */}
      <div className="course-showcase">
        <h2 className="section-title">Featured Courses</h2>
        <p className="section-subtitle">Structured learning from basics to advanced strategies</p>
        
        <div className="course-grid">
          {courses.map((course) => (
            <Card 
              key={course.id}
              className={`course-card ${selectedCourse?.id === course.id ? 'selected' : ''}`}
              onClick={() => setSelectedCourse(course)}
              data-testid={`course-card-${course.id}`}
            >
              <div className="course-thumbnail">{course.thumbnail}</div>
              <div className="course-info">
                <div className="course-level-badge">{course.level}</div>
                <h4 className="course-title">{course.title}</h4>
                <div className="course-meta">
                  <div className="meta-item">
                    <Clock size={14} />
                    <span>{course.duration}</span>
                  </div>
                  <div className="meta-item">
                    <Users size={14} />
                    <span>{course.students}</span>
                  </div>
                  <div className="meta-item">
                    <Star size={14} fill="#F3B700" color="#F3B700" />
                    <span>{course.rating}</span>
                  </div>
                </div>
              </div>
            </Card>
          ))}
        </div>

        {/* Course Details */}
        {selectedCourse && (
          <Card className="course-details-card">
            <div className="course-details">
              <div className="details-header">
                <div className="details-icon">{selectedCourse.thumbnail}</div>
                <div>
                  <h3>{selectedCourse.title}</h3>
                  <div className="details-meta">
                    <span className="level-badge">{selectedCourse.level}</span>
                    <span>•</span>
                    <span>{selectedCourse.duration}</span>
                    <span>•</span>
                    <span>{selectedCourse.students} students</span>
                  </div>
                </div>
              </div>
              
              <div className="course-modules">
                <h4>What You'll Learn:</h4>
                <div className="modules-list">
                  {selectedCourse.modules.map((module, idx) => (
                    <div key={idx} className="module-item">
                      <CheckCircle size={16} color="#10B981" />
                      <span>{module}</span>
                    </div>
                  ))}
                </div>
              </div>

              <Button 
                style={{ 
                  width: "100%", 
                  background: "var(--definedge-gold)", 
                  color: "var(--definedge-dark-blue)",
                  marginTop: "20px"
                }}
                data-testid="enroll-course-button"
              >
                <Play size={18} style={{ marginRight: "8px" }} />
                Start Learning
              </Button>
            </div>
          </Card>
        )}
      </div>

      {/* Integration Section */}
      <div className="integration-section">
        <h2 className="section-title">Complete Trading Ecosystem</h2>
        <p className="section-subtitle">Learn, analyze, and execute - all in one platform</p>
        
        <div className="integration-flow">
          <div className="integration-step">
            <div className="integration-icon gurukul-icon">
              <GraduationCap size={40} />
            </div>
            <h4>Gurukul</h4>
            <p>Learn Concepts</p>
          </div>
          
          <ChevronRight size={32} className="flow-arrow" />
          
          <div className="integration-step">
            <div className="integration-icon radar-icon">
              <TrendingUp size={40} />
            </div>
            <h4>Radar</h4>
            <p>Analyze Markets</p>
          </div>
          
          <ChevronRight size={32} className="flow-arrow" />
          
          <div className="integration-step">
            <div className="integration-icon rzones-icon">
              <BookOpen size={40} />
            </div>
            <h4>RZones</h4>
            <p>Scan Opportunities</p>
          </div>
          
          <ChevronRight size={32} className="flow-arrow" />
          
          <div className="integration-step">
            <div className="integration-icon opestra-icon">
              <Award size={40} />
            </div>
            <h4>Opestra</h4>
            <p>Execute Strategies</p>
          </div>
        </div>

        <div className="integration-example">
          <Card style={{ padding: "30px", background: "rgba(28, 78, 128, 0.05)" }}>
            <h4 style={{ marginBottom: "16px", color: "var(--definedge-blue)" }}>Example Workflow:</h4>
            <ol style={{ paddingLeft: "20px", lineHeight: "2" }}>
              <li>📚 <strong>Learn</strong> RSI indicator concepts in Gurukul course</li>
              <li>📊 <strong>Apply</strong> RSI filter in Radar for technical analysis</li>
              <li>🔍 <strong>Scan</strong> NSE/BSE stocks meeting RSI criteria in RZones</li>
              <li>🎯 <strong>Build</strong> complete RSI-based strategy in Opestra</li>
              <li>✅ <strong>Execute</strong> trades with confidence!</li>
            </ol>
          </Card>
        </div>
      </div>

      {/* CTA Section */}
      <div className="cta-section">
        <Card className="cta-card">
          <h2>Start Your Trading Journey Today</h2>
          <p>Join 10,000+ successful traders who transformed their market knowledge</p>
          <div className="cta-features">
            <div className="cta-feature">
              <CheckCircle size={20} color="#10B981" />
              <span>7-Day Free Trial</span>
            </div>
            <div className="cta-feature">
              <CheckCircle size={20} color="#10B981" />
              <span>No Credit Card Required</span>
            </div>
            <div className="cta-feature">
              <CheckCircle size={20} color="#10B981" />
              <span>Cancel Anytime</span>
            </div>
          </div>
          <Button 
            style={{ 
              background: "var(--definedge-gold)", 
              color: "var(--definedge-dark-blue)",
              height: "56px",
              fontSize: "18px",
              fontWeight: "700",
              marginTop: "24px"
            }}
            data-testid="main-cta-button"
          >
            <Play size={20} style={{ marginRight: "10px" }} />
            Try Gurukul Free
          </Button>
          <p style={{ marginTop: "16px", fontSize: "14px", color: "var(--text-secondary)" }}>
            Visit: <a href="https://gurukul.definedgesecurities.com" style={{ color: "var(--definedge-blue)", fontWeight: "600" }}>gurukul.definedgesecurities.com</a>
          </p>
        </Card>
      </div>
    </div>
  );
}
