import { useState, useEffect } from "react";
import ChatWidget from "./components/ChatWidget";
import Login from "./components/Login";
import axios from "axios";
import "./App.css";
import { FaPaperPlane } from "react-icons/fa";
import { FaUserCircle } from "react-icons/fa";


function App() {
  
  const [isLoggedIn, setIsLoggedIn] = useState(false);
  const [showLogin, setShowLogin] = useState(false);
  const [username, setUsername] = useState("");
  
  // ✅ Lấy thông tin đăng nhập khi load trang
  useEffect(() => {
    const savedUser = localStorage.getItem("username");
    const loggedIn = localStorage.getItem("isLoggedIn") === "true";
    if (loggedIn && savedUser) {
      setUsername(savedUser);
      setIsLoggedIn(true);
    }
  }, []);

  const handleLogin = (user) => {
    setUsername(user);
    setIsLoggedIn(true);
    setShowLogin(false);

    // ✅ Lưu vào localStorage
    localStorage.setItem("username", user);
    localStorage.setItem("isLoggedIn", "true");

    alert(`Xin chào ${user}! Bạn đã đăng nhập thành công.`);
  };

  const handleLogout = () => {
    setIsLoggedIn(false);
    setUsername("");
    localStorage.removeItem("username");
    localStorage.removeItem("isLoggedIn");
  };
const handleSendUpdateNotification = async () => {
  if (!window.confirm("Bạn có chắc muốn gửi thông báo cập nhật dữ liệu không?")) {
    return;
  }

  const API_URL = "http://localhost:8000";

  try {
    await axios.post(`${API_URL}/notify-update`, {
      username: username,
      message: "Đã cập nhật dữ liệu",
    });
    alert("✅ Đã gửi thông báo cập nhật dữ liệu!");
  } catch (err) {
    console.error("Notify update error:", err);
    alert("❌ Gửi thông báo thất bại.");
  }
};


  return (
    <div className="app-container">
      <img src="/logoweb.png" alt="MobiFone Logo" className="logo-img"  onClick={() => window.location.reload()} />

      {/* Thanh topbar */}
      <header className="topbar">
        <h2>MobiFone Cloud Server</h2>
        {!isLoggedIn ? (
          <button className="login-btn" onClick={() => setShowLogin(true)}>
            Đăng nhập
          </button>
        ) : (
          <div className="user-section">
      <span className="username">
        <FaUserCircle style={{ marginRight: "6px", fontSize: "1.4em", color: "#fff" }} />
        {username}
      </span>
      <button className="logout-btn" onClick={() => setIsLoggedIn(false)}>
        Đăng xuất
      </button>
    </div>
        )}
      </header>

      {/* Form login dạng modal */}
      {showLogin && (
        <div className="modal-overlay" onClick={() => setShowLogin(false)}>
          <div className="modal-content" onClick={(e) => e.stopPropagation()}>
            <Login onLogin={(user) => handleLogin(user)} />
          </div>
        </div>
      )}

      {/* Nội dung chính */}
      <main className="main-content">
        <h2>Chào mừng bạn đến với hệ thống tư vấn và hỗ trợ dịch vụ Cloud Server của Mobifone!</h2>
        <p>Chúng tôi rất vui được hỗ trợ bạn.</p>
        <p>
          Hãy nhấp vào biểu tượng <strong>chatbot</strong> ở góc dưới bên phải
          màn hình để bắt đầu đặt câu hỏi hoặc nhận trợ giúp nhanh chóng.
        </p>
        <p>Chúc bạn trải nghiệm dịch vụ tuyệt vời!</p>
      </main>

      {/* Nút gửi thông báo nổi */}
      {isLoggedIn && (
        <div
          className="fab-notify"
          onClick={handleSendUpdateNotification}
          title="Gửi thông báo cập nhật dữ liệu"
        >
          <FaPaperPlane />
        </div>
      )}

      {/* Chat widget */}
      <ChatWidget />
    </div>
  );
}

export default App;
