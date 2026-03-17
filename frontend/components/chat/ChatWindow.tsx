"use client";

import { useEffect, useRef } from "react";
import type { Message, SourceType } from "@/lib/types";
import MessageBubble from "./MessageBubble";
import ChatInput from "./ChatInput";

interface Props {
  messages: Message[];
  isLoading: boolean;
  sourceFilter: SourceType;
  onFilterChange: (f: SourceType) => void;
  onSend: (msg: string) => void;
  onClear: () => void;
}

export default function ChatWindow({
  messages,
  isLoading,
  sourceFilter,
  onFilterChange,
  onSend,
  onClear,
}: Props) {
  const bottomRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  return (
    <div className="flex flex-col h-full">
      <div className="flex items-center justify-between px-6 py-3 border-b border-gray-700">
        <span className="text-gray-400 text-sm">{messages.length > 0 ? `${messages.length} messages` : "No messages yet"}</span>
        {messages.length > 0 && (
          <button
            onClick={onClear}
            className="text-gray-500 hover:text-gray-300 text-xs transition-colors"
            aria-label="Clear chat"
          >
            Clear chat
          </button>
        )}
      </div>

      <div className="flex-1 overflow-y-auto px-4 py-6">
        {messages.length === 0 ? (
          <div className="flex flex-col items-center justify-center h-full text-center">
            <p className="text-4xl mb-4">💬</p>
            <p className="text-gray-400 text-lg font-medium">Ask anything</p>
            <p className="text-gray-600 text-sm mt-2">
              Upload documents in the Ingest tab, then ask questions here.
            </p>
          </div>
        ) : (
          <div className="max-w-3xl mx-auto">
            {messages.map((msg) => (
              <MessageBubble key={msg.id} message={msg} />
            ))}
            {isLoading && messages[messages.length - 1]?.role === "user" && (
              <div className="flex items-center gap-2 text-gray-400 text-sm mb-4">
                <span className="flex gap-1">
                  <span className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: "0ms" }} />
                  <span className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: "150ms" }} />
                  <span className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: "300ms" }} />
                </span>
                <span>Thinking…</span>
              </div>
            )}
            <div ref={bottomRef} />
          </div>
        )}
      </div>

      <ChatInput
        onSend={onSend}
        isLoading={isLoading}
        sourceFilter={sourceFilter}
        onFilterChange={onFilterChange}
      />
    </div>
  );
}
