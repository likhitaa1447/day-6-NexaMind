import { useEffect, useState } from "react";
import { Sidebar } from "./components/Sidebar";
import { ChatArea } from "./components/ChatArea";
import { ContextPanel } from "./components/ContextPanel";
import { listDocuments, postChat, uploadDocument } from "./services/api";
import type { ConversationMode, Message, SourceCitation } from "./types";

interface DocumentItem {
  id: string;
  name: string;
  page_count: number;
  chunk_count: number;
}

const modeForLabel: Record<string, ConversationMode> = {
  "General AI": "general",
  "Document Chat": "document",
  "Hybrid AI": "hybrid",
};

export default function App() {
  const [sidebarCollapsed, setSidebarCollapsed] = useState(false);
  const [contextOpen, setContextOpen] = useState(true);
  const [activeLabel, setActiveLabel] = useState("Hybrid AI");
  const [messages, setMessages] = useState<Message[]>([]);
  const [sources, setSources] = useState<SourceCitation[]>([]);
  const [documents, setDocuments] = useState<DocumentItem[]>([]);
  const [conversationId, setConversationId] = useState<string | undefined>();
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const mode = modeForLabel[activeLabel] ?? "hybrid";

  useEffect(() => {
    listDocuments()
      .then(setDocuments)
      .catch(() => setDocuments([]));
  }, []);

  function selectNavigation(label: string) {
    setActiveLabel(label);
    if (modeForLabel[label]) setError("");
  }

  function newConversation() {
    setMessages([]);
    setSources([]);
    setConversationId(undefined);
    setError("");
  }

  async function sendMessage(message: string) {
    setError("");
    setMessages((current) => [
      ...current,
      { id: crypto.randomUUID(), role: "user", content: message },
    ]);
    setLoading(true);
    try {
      const response = await postChat(message, mode, conversationId);
      setConversationId(response.conversation_id);
      setSources(response.sources || []);
      setMessages((current) => [
        ...current,
        {
          id: crypto.randomUUID(),
          role: "assistant",
          content: response.answer,
          sources: response.sources,
        },
      ]);
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "An unexpected error occurred.");
    } finally {
      setLoading(false);
    }
  }

  async function handleUpload(file: File) {
    setError("");
    setLoading(true);
    try {
      await uploadDocument(file);
      setDocuments(await listDocuments());
      setActiveLabel("Document Chat");
      setMessages((current) => [
        ...current,
        {
          id: crypto.randomUUID(),
          role: "assistant",
          content: `${file.name} is ready. You can now ask questions about it.`,
        },
      ]);
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "Upload failed.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="app-shell">
      <Sidebar
        collapsed={sidebarCollapsed}
        active={activeLabel}
        onToggle={() => setSidebarCollapsed((value) => !value)}
        onSelect={selectNavigation}
        onNew={newConversation}
      />
      <ChatArea
        messages={messages}
        mode={activeLabel}
        loading={loading}
        error={error}
        onSend={sendMessage}
        onUpload={handleUpload}
        onContextOpen={() => setContextOpen(true)}
      />
      <ContextPanel
        documents={documents}
        sources={sources}
        mode={activeLabel}
        open={contextOpen}
        onClose={() => setContextOpen(false)}
      />
    </div>
  );
}
