import React from "react";

export default function Sidebar() {
  return (
    <div className="sidebar">
      <div className="sidebar-title">
        Carlyle <br />Working Capitals
      </div>

      <div className="sidebar-menu">
        <div className="sidebar-item active">Chat</div>
        <div className="sidebar-item">Dashboard</div>
        <div className="sidebar-item">Scheduler</div>
        <div className="sidebar-item">Settings</div>
      </div>
    </div>
  );
}