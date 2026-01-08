import { useState, useEffect, useRef } from "react";
import axios from "axios";
import './ChatWidget.css';

// Configure axios defaults for long AI processing
axios.defaults.timeout = 30000; // 30 seconds globally
import ReactMarkdown from "react-markdown";
import { FaUserCircle, FaPaperPlane, FaMicrophoneAlt } from "react-icons/fa";


export default function ChatWindow({ onClose }) {
  const [messages, setMessages] = useState([]);
  const [question, setQuestion] = useState("");
  const [loading, setLoading] = useState(false);
  const messagesEndRef = useRef(null);
  const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
  const recognitionRef = useRef(null);
  
  // API URL: Use relative path (proxied by nginx in production)
  // In dev: set VITE_API_URL=http://localhost:8000/api
  // In prod: nginx proxies /api/* to backend:8000/api/*
  const API_URL = import.meta.env.VITE_API_URL || "/api";
  
  const suggestedQuestions = [
  "Mobifone có các gói Cloud Server nào?",
  "Các dịch vụ có ưu đãi như thế nào?",
  "Làm sao để đăng ký dịch vụ Cloud Server?",
  "Hỗ trợ kỹ thuật của Mobifone Cloud ra sao?",
];

  const [isRecording, setIsRecording] = useState(false);
  const [recordingStatus, setRecordingStatus] = useState(""); // hiển thị trạng thái
  useEffect(() => {
  if (SpeechRecognition) {
    const recognition = new SpeechRecognition();
    recognition.lang = "vi-VN";
    recognition.continuous = false;
    recognition.interimResults = false;

    recognition.onstart = () => {
      setIsRecording(true);
    };

    recognition.onresult = (event) => {
      const transcript = event.results[0][0].transcript;
      setQuestion(transcript);
      setTimeout(() => setRecordingStatus(""), 2000);
    };

    recognition.onerror = (event) => {
      console.error("Lỗi Speech Recognition:", event.error);
      setRecordingStatus("❌ Có lỗi xảy ra");
      setTimeout(() => setRecordingStatus(""), 2000);
    };

    recognition.onend = () => {
      setIsRecording(false);
    };

    recognitionRef.current = recognition;
  }
}, []);



  useEffect(() => {
    const welcomeMsg = {
      role: "bot",
      content: "Xin chào! Quý khách cần MobiFone Cloud Server hỗ trợ gì ạ?",
    };
    setMessages([welcomeMsg]);
  }, []);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  const getHistoryPairs = (messages) => {
    const history = [];
    for (let i = 0; i < messages.length - 1; i++) {
      if (messages[i].role === "user" && messages[i + 1].role === "bot") {
        history.push({ user: messages[i].content, bot: messages[i + 1].content });
        i++; // skip bot message just paired
      }
    }
    return history;
  };
const handleSend = async (q) => {
  const currentQuestion = q ?? question;
  if (!currentQuestion.trim()) return;

  const userMsg = { role: "user", content: currentQuestion };
  const updatedMessages = [...messages, userMsg];
  setMessages(updatedMessages);
  setQuestion("");
  setLoading(true);

  const historyPairs = getHistoryPairs(updatedMessages);
  // Use relative URL to work with both localhost and ngrok
  const API_URL = "/api";

  // Get or create persistent user ID for cache optimization
  let userId = localStorage.getItem('chatbot_user_id');
  if (!userId) {
    userId = "web_user_" + Date.now();
    localStorage.setItem('chatbot_user_id', userId);
  }

  try {
    const requestData = {
      question: currentQuestion,
      user_id: userId, // Use persistent user ID for better cache hit rate
      history: historyPairs,
    };
    
    console.log("Sending request to:", `${API_URL}/v1/query`);
    console.log("Request data:", requestData);
    
    const res = await axios.post(`${API_URL}/v1/query`, requestData, {
      timeout: 30000, // 30 seconds timeout for AI processing
      headers: {
        'Content-Type': 'application/json'
      }
    });

    const botMsg = {
      role: "bot",
      content: res.data.answer,
      source: res.data.source,
    };

    setMessages((prev) => [...prev, botMsg]);
  } catch (err) {
    console.error("API call error:", err);
    console.error("Error details:", err.response?.data);
    console.error("Error status:", err.response?.status);
    
    let errorMessage = "Xin lỗi, hiện không thể xử lý yêu cầu.";
    if (err.response?.data?.detail) {
      errorMessage += ` (${err.response.data.detail})`;
    } else if (err.message) {
      errorMessage += ` (${err.message})`;
    }
    
    setMessages((prev) => [
      ...prev,
      { role: "bot", content: errorMessage },
    ]);
  } finally {
    setLoading(false);
  }
};


  return (
    <div className="chat-window">
      <div className="chat-header">
        <span>💬 Chat bot tư vấn dịch vụ Cloud Server</span>
        <button onClick={onClose} aria-label="Đóng chat">✕</button>
      </div>
      <div className="chat-messages">
        {!messages.some(msg => msg.role === "user") && (
  <div className="suggested-questions">
    <div className="suggested-list">
      {suggestedQuestions.map((q, idx) => (
        <button
          key={idx}
          type="button"
          className="suggested-question-btn"
          onClick={() => handleSend(q)}
        >
          {q}
        </button>
      ))}
    </div>
  </div>
)}
        {messages.map((msg, i) => (
          <div
            key={i}
            className={msg.role === "user" ? "message-user" : "message-bot"}
            title={msg.source ? `Nguồn: ${msg.source}` : undefined}
          >
            {msg.role === "bot" ? (
              <ReactMarkdown breaks>{msg.content}</ReactMarkdown>
            ) : (
              msg.content
            )}
          </div>
        ))}
        {loading && <div className="loading">Đang trả lời...</div>}
        <div ref={messagesEndRef} />
      </div>
      <div className="chat-input-area">
  <input
    type="text"
    placeholder="Nhập câu hỏi ..."
    value={question}
    onChange={(e) => setQuestion(e.target.value)}
    onKeyDown={(e) => e.key === "Enter" && !loading && handleSend()}
    disabled={loading}
    aria-label="Nhập câu hỏi"
    className="chat-input"
  />
  <button
  onClick={() => recognitionRef.current?.start()}
  disabled={loading || isRecording}
  aria-label="Ghi âm"
  className={`chat-send-btn ${isRecording ? "recording-btn-blink" : ""}`}
  title="Hỏi bằng giọng nói"
>
  <FaMicrophoneAlt style={{ marginRight: "6px", fontSize: "1.4em", color: "#fff" }} />
</button>

  <button
    onClick={handleSend}
    disabled={loading}
    aria-label="Gửi câu hỏi"
    className="chat-send-btn"
  >
    Gửi
  </button>
</div>
{recordingStatus && (
  <div className="recording-status">
    {recordingStatus}
  </div>
)}


    </div>
  );
}
