import React from "react";

export default function HistoryPanel({ sessions, currentSessionId, setCurrentSessionId }) {
  return (
    <div className="history-panel">
      <div className="history-title">History</div>
      {sessions.map((s) => (
        <div
          key={s.id}
          className={`history-item ${s.id === currentSessionId ? "active" : ""}`}
          onClick={() => setCurrentSessionId(s.id)}
        >
          {s.title}
        </div>
      ))}
    </div>
  );
}