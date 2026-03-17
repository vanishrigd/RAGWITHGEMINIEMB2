"use client";

import Header from "@/components/layout/Header";
import ChatWindow from "@/components/chat/ChatWindow";
import { useChat } from "@/hooks/useChat";

export default function ChatPage() {
  const { messages, isLoading, sourceFilter, setSourceFilter, sendMessage, clearMessages } =
    useChat();

  return (
    <>
      <Header title="Chat" />
      <div className="flex-1 overflow-hidden">
        <ChatWindow
          messages={messages}
          isLoading={isLoading}
          sourceFilter={sourceFilter}
          onFilterChange={setSourceFilter}
          onSend={sendMessage}
          onClear={clearMessages}
        />
      </div>
    </>
  );
}
