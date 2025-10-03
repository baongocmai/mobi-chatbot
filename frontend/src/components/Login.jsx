import { useState } from "react";
import "./Login.css";

export default function Login({ onLogin }) {
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");

  const handleLogin = (e) => {
    e.preventDefault();
    if (username === "Mobifone Staff" && password === "admin123") {
      onLogin(username);
    } else {
      setError("Sai tên đăng nhập hoặc mật khẩu.");
    }
  };

  return (
    <div className="login-box">
      <h2>Đăng nhập quản trị</h2>
      <form onSubmit={handleLogin}>
        <input
          type="text"
          placeholder="Tên đăng nhập"
          value={username}
          onChange={(e) => setUsername(e.target.value)}
        />
        <input
          type="password"
          placeholder="Mật khẩu"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
        />
        <button type="submit">Đăng nhập</button>
        {error && <p className="error-text">{error}</p>}
      </form>
    </div>
  );
}
