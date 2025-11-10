import GurukulExplainer from "../GurukulExplainer";
import { Button } from "@/components/ui/button";
import { ArrowLeft } from "lucide-react";
import { useNavigate } from "react-router-dom";

export default function ExplainerDemo() {
  const navigate = useNavigate();

  return (
    <div style={{ 
      position: "fixed",
      top: 0,
      left: 0,
      right: 0,
      bottom: 0,
      overflow: "auto",
      background: "linear-gradient(135deg, #0D2E52 0%, #1C4E80 50%, #2E6BA8 100%)"
    }}>
      <div style={{ 
        padding: "20px", 
        background: "white", 
        boxShadow: "0 2px 8px rgba(0,0,0,0.1)",
        position: "sticky",
        top: 0,
        zIndex: 100
      }}>
        <Button 
          onClick={() => navigate("/")}
          style={{ background: "var(--definedge-blue)", color: "white" }}
          data-testid="back-to-chat"
        >
          <ArrowLeft size={18} style={{ marginRight: "8px" }} />
          Back to Chatbot
        </Button>
      </div>
      <GurukulExplainer />
    </div>
  );
}
