import React, { useState, useRef, useEffect } from "react";
import axios from "axios";
import { v4 as uuidv4 } from "uuid";
import MessageBubble from "./MessageBubble";

export default function ChatPanel({
  currentSessionId,
  setCurrentSessionId,
  upsertSession,
}) {
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const bottomRef = useRef(null);

  const sessionId = useRef(currentSessionId || uuidv4());


  useEffect(() => {
    if (currentSessionId) {
      sessionId.current = currentSessionId;
    }
  }, [currentSessionId]);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, loading]);

  const sendMessage = async () => {
    if (!input.trim() || loading) return;

    if (!currentSessionId) {
      setCurrentSessionId(sessionId.current);
      upsertSession({
        id: sessionId.current,
        title: input.slice(0, 30),
        timestamp: new Date(),
      });
    }

    const text = input.trim();
    setMessages((m) => [
      ...m,
      { id: uuidv4(), role: "user", text },
    ]);
    setInput("");
    setLoading(true);

    try {
      const res = await axios.post("/chat", {
        message: text,
        session_id: sessionId.current,
      });

      
      setMessages((m) => [
        ...m,
        {
          id: uuidv4(),
          role: "bot",
          text: res.data.reply || "Processed",
        },
      ]);
    } catch {
      setMessages((m) => [
        ...m,
        {
          id: uuidv4(),
          role: "bot",
          text: "Backend unavailable",
        },
      ]);
    }

    setLoading(false);
  };

  return (
    <div className="chat-panel">
      <div className="chat-header">
        <div className="chat-title">
          Working Capitals Billing Operations
        </div>
        <div className="chat-subtitle">
          Internal Billing Assistant
        </div>
      </div>

      <div className="chat-messages">
        {messages.map((m) => (
          <MessageBubble key={m.id} message={m} />
        ))}
        {loading && <div className="msg-bubble">Loading...</div>}
        <div ref={bottomRef} />
      </div>

      <div className="chat-input">
        <textarea
          placeholder="Ask About Reports,Schedules or Billing"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={(e) => e.key === "Enter" && sendMessage()}
        />
        <button onClick={sendMessage} disabled={!input.trim()}>
          Send
        </button>
      </div>
    </div>
  );
}