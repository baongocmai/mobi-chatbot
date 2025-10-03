import { useState } from "react";
import ChatWindow from "./ChatWindow";
import './ChatWidget.css';  

export default function ChatWidget() {
  const [isOpen, setIsOpen] = useState(false);

  return (
    <div className="chat-widget-wrapper">
      {isOpen ? (
        <ChatWindow onClose={() => setIsOpen(false)} />
      ) : (
        <button
          className="chat-toggle-button"
          onClick={() => setIsOpen(true)}
          aria-label="Mở hộp chat"
        >
          💬
        </button>
      )}
    </div>
  );
}
