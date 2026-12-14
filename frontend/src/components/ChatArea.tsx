import { useRef, useState } from "react";
import { ArrowUp, Paperclip, Square } from "lucide-react";
import type { Message } from "../types";

interface Props {
  messages: Message[];
  mode: string;
  loading: boolean;
  error: string;
  onSend: (message: string) => void;
  onUpload: (file: File) => void;
  onContextOpen: () => void;
}

export function ChatArea({ messages, mode, loading, error, onSend, onUpload, onContextOpen }: Props) {
  const [draft, setDraft] = useState("");
  const fileRef = useRef<HTMLInputElement>(null);

  function submit() {
    const message = draft.trim();
    if (!message || loading) return;
    onSend(message);
    setDraft("");
  }

  return (
    <main className="chat-area">
      <header className="workspace-header">
        <div>
          <span className="eyebrow">Workspace</span>
          <h1>{mode}</h1>
        </div>
        <div className="header-actions">
          <button className="status-pill"><span /> Gemini live</button>
          <button className="context-button" onClick={onContextOpen}>Context</button>
        </div>
      </header>

      <div className={`conversation ${messages.length === 0 ? "welcome-state" : ""}`}>
        {messages.length === 0 ? (
          <div className="welcome">
            <div className="orb"><div /></div>
            <span className="welcome-kicker">NexaMind intelligence</span>
            <h2>What will we understand today?</h2>
            <p>Ask a question, analyze a document, or combine both with a grounded response.</p>
            <div className="prompt-grid">
              {["Summarize my uploaded documents", "Explain a topic with sources", "Create a study plan"].map((prompt) => (
                <button key={prompt} onClick={() => onSend(prompt)}>{prompt}</button>
              ))}
            </div>
          </div>
        ) : messages.map((message) => (
          <div className={`message ${message.role}`} key={message.id}>
            {message.role === "assistant" && <div className="assistant-mark" />}
            <div className="message-body">
              {message.role === "assistant" && <strong>NexaMind</strong>}
              <p>{message.content}</p>
            </div>
          </div>
        ))}
        {loading && (
          <div className="message assistant">
            <div className="assistant-mark" />
            <div className="typing"><span /><span /><span /></div>
          </div>
        )}
        {error && <div className="error-banner">{error}</div>}
      </div>

      <div className="composer-wrap">
        <div className="composer">
          <button
            className="attach-button"
            onClick={() => fileRef.current?.click()}
            aria-label="Attach document"
          >
            <Paperclip size={18} />
          </button>
          <input
            ref={fileRef}
            type="file"
            accept=".pdf,.docx,.txt,.md,.csv"
            hidden
            onChange={(event) => {
              const file = event.target.files?.[0];
              if (file) onUpload(file);
              event.target.value = "";
            }}
          />
          <textarea
            value={draft}
            onChange={(event) => setDraft(event.target.value)}
            onKeyDown={(event) => {
              if (event.key === "Enter" && !event.shiftKey) {
                event.preventDefault();
                submit();
              }
            }}
            placeholder={`Message NexaMind in ${mode.toLowerCase()} mode...`}
            rows={1}
          />
          <button className="send-button" onClick={submit} disabled={!draft.trim() || loading}>
            {loading ? <Square size={15} fill="currentColor" /> : <ArrowUp size={18} />}
          </button>
        </div>
        <div className="composer-foot">
          NexaMind can make mistakes. Verify important information.
        </div>
      </div>
    </main>
  );
}
