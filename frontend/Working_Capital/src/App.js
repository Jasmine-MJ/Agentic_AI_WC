import React, { useState } from "react";
import Sidebar from "./components/Sidebar";
import ChatPanel from "./components/ChatPanel";
import HistoryPanel from "./components/HistoryPanel";
import "./App.css";

export default function App() {
  const [sessions, setSessions] = useState([]);
  const [currentSessionId, setCurrentSessionId] = useState(null);

  const upsertSession = (session) => {
    setSessions((prev) => {
      if (prev.find((s) => s.id === session.id)) return prev;
      return [session, ...prev];
    });
  };

  return (
    <div className="app-root">
      <Sidebar />
      <ChatPanel
        currentSessionId={currentSessionId}
        setCurrentSessionId={setCurrentSessionId}
        upsertSession={upsertSession}
      />
      <HistoryPanel
        sessions={sessions}
        currentSessionId={currentSessionId}
        setCurrentSessionId={setCurrentSessionId}
      />
    </div>
  );
}
