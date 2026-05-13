import React from "react";

export default function MessageBubble({ message }) {
  const isBot = message.role === "bot";

  return (
    <div className={`msg-row ${isBot ? "bot" : "user"}`}>
      <div className="msg-bubble">
        {message.text}
      </div>
    </div>
  );
}