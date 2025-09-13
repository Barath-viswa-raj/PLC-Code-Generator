import React, { useState, useRef, useEffect } from "react";
import { useNavigate } from "react-router-dom";

// Optional: for scroll-to-bottom on new messages
function useScrollToBottom(dep) {
  const endRef = useRef(null);
  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [dep]);
  return endRef;
}

export default function SimpleChatApp() {
  const [input, setInput] = useState("");
  const [chat, setChat] = useState([]);
  const [error, setError] = useState("");
  const endRef = useScrollToBottom(chat);
  const navigate = useNavigate();

  // Handle sending
  async function send() {
    setError("");
    if (!input.trim()) return;
    setChat(prev => [...prev, { role: "user", content: input }]);
    try {
      const res = await fetch("http://localhost:8000/generate-code", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ nl_input: input }) // Use 'prompt' if that's your backend key!
      });
      if (!res.ok) {
        setError("API error: " + res.status);
        setChat(prev => [
          ...prev,
          { role: "assistant", content: "API error: " + res.status }
        ]);
        setInput("");
        return;
      }
      const data = await res.json();
      if (data.generated_code) {
        setChat(prev => [
          ...prev,
          { role: "assistant", content: data.generated_code }
        ]);
      } else if (data.warnings && data.warnings.length) {
        setError(data.warnings[0]);
        setChat(prev => [
          ...prev,
          { role: "assistant", content: data.warnings[0] }
        ]);
      } else {
        setError("No code generated.");
        setChat(prev => [
          ...prev,
          { role: "assistant", content: "No code generated." }
        ]);
      }
    } catch (err) {
      setError("Network error: " + err.message);
      setChat(prev => [
        ...prev,
        { role: "assistant", content: "Network error: " + err.message }
      ]);
    }
    setInput("");
  }

  function handleKeyDown(e) {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      send();
    }
  }

  return (
    <div style={{ maxWidth: 600, margin: "2.5rem auto", fontFamily: "sans-serif" }}>
      {/* Back Button */}
      <button
        onClick={() => navigate("/")}
        style={{
          marginBottom: 18,
          background: "#f5f6f9",
          border: "1px solid #d4d5d9",
          borderRadius: 24,
          padding: "0.35em 1.3em",
          fontSize: 16,
          cursor: "pointer",
          color: "#2574c3",
          fontWeight: 600,
          display: "flex",
          alignItems: "center",
        }}
      >
        <span style={{ fontSize: 22, marginRight: 7 }}>&larr;</span>
        Back to Home
      </button>

      <h1 style={{ fontSize: 26, fontWeight: 700, textAlign: "center", marginBottom: 16 }}>
        PLC Code Generator Chat
      </h1>

      <div
        style={{
          minHeight: "250px",
          background: "#fafbfc",
          borderRadius: 10,
          border: "1px solid #e6e6e6",
          padding: "1.25em",
          marginBottom: "1.2em",
          boxShadow: "0px 2px 12px #f1f1f1"
        }}
      >
        {chat.length === 0 && (
          <div style={{ color: "#bbb", textAlign: "center" }}>
            <em>Ask for any PLC logic in chat style…</em>
          </div>
        )}
        {chat.map((msg, idx) => (
          <div
            key={idx}
            style={{
              marginBottom: 12,
              textAlign: msg.role === "user" ? "right" : "left"
            }}
          >
            <div
              style={{
                display: "inline-block",
                maxWidth: "75%",
                borderRadius: 11,
                background: msg.role === "user" ? "#2997ff" : "#ededed",
                color: msg.role === "user" ? "#fff" : "#283046",
                padding: ".6em 1.25em",
                whiteSpace: "pre-wrap",
                boxShadow: "0px 1px 6px 0px #ececec",
                fontSize: 16,
                fontFamily: "inherit",
                fontWeight: msg.role === "user" ? 600 : 400,
                borderBottomLeftRadius: msg.role === "user" ? 11 : 3,
                borderBottomRightRadius: msg.role === "assistant" ? 11 : 3,
                lineHeight: 1.55,
              }}
            >
              {msg.content}
            </div>
          </div>
        ))}
        <div ref={endRef} />
      </div>
      {/* Input Area */}
      <textarea
        style={{
          width: "100%",
          minHeight: 70,
          outline: "none",
          borderRadius: 7,
          border: "1px solid #b2b8c5",
          marginBottom: 10,
          padding: "10px 13px",
          fontSize: 16,
          fontFamily: "inherit",
          resize: "vertical"
        }}
        value={input}
        onChange={e => setInput(e.target.value)}
        placeholder="Describe PLC logic..."
        onKeyDown={handleKeyDown}
      />
      <button
        onClick={send}
        style={{
          background: "#2997ff",
          color: "#fff",
          border: "none",
          borderRadius: 7,
          padding: "0.7em 2.2em",
          fontWeight: 600,
          fontSize: 17,
          boxShadow: "0 0 5px #2997ff55",
          cursor: input.trim() ? "pointer" : "not-allowed",
          opacity: input.trim() ? 1 : 0.7,
          float: "right"
        }}
        disabled={!input.trim()}
      >
        Generate Code
      </button>
      <div style={{ clear: "both" }} />

      {error && <div style={{ color: "#d40000", margin: "18px 0 0 0" }}>{error}</div>}
    </div>
  );
}
