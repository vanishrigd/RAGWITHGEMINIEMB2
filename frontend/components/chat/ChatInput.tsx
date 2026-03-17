"use client";

import { useState, useRef, type KeyboardEvent } from "react";
import type { SourceType } from "@/lib/types";

interface Props {
  onSend: (message: string) => void;
  isLoading: boolean;
  sourceFilter: SourceType;
  onFilterChange: (filter: SourceType) => void;
}

const SOURCE_OPTIONS: { value: SourceType; label: string }[] = [
  { value: "all", label: "All sources" },
  { value: "text", label: "Text" },
  { value: "pdf", label: "PDF" },
  { value: "image", label: "Image" },
  { value: "audio", label: "Audio" },
  { value: "video", label: "Video" },
];

export default function ChatInput({ onSend, isLoading, sourceFilter, onFilterChange }: Props) {
  const [value, setValue] = useState("");
  const textareaRef = useRef<HTMLTextAreaElement>(null);

  const handleSubmit = () => {
    const trimmed = value.trim();
    if (!trimmed || isLoading) return;
    onSend(trimmed);
    setValue("");
    if (textareaRef.current) textareaRef.current.style.height = "auto";
  };

  const handleKeyDown = (e: KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      handleSubmit();
    }
  };

  const handleInput = () => {
    const ta = textareaRef.current;
    if (ta) {
      ta.style.height = "auto";
      ta.style.height = `${Math.min(ta.scrollHeight, 200)}px`;
    }
  };

  return (
    <div className="border-t border-gray-700 bg-gray-800 p-4">
      <div className="max-w-3xl mx-auto">
        <div className="mb-2 flex items-center gap-2">
          <label className="text-gray-400 text-xs">Filter:</label>
          <select
            value={sourceFilter}
            onChange={(e) => onFilterChange(e.target.value as SourceType)}
            className="bg-gray-700 text-gray-300 text-xs rounded px-2 py-1 border border-gray-600 focus:outline-none"
            aria-label="Source type filter"
          >
            {SOURCE_OPTIONS.map((o) => (
              <option key={o.value} value={o.value}>{o.label}</option>
            ))}
          </select>
        </div>
        <div className="flex gap-3 items-end bg-gray-700 rounded-xl border border-gray-600 p-3">
          <textarea
            ref={textareaRef}
            value={value}
            onChange={(e) => setValue(e.target.value)}
            onInput={handleInput}
            onKeyDown={handleKeyDown}
            placeholder="Ask a question… (Enter to send, Shift+Enter for newline)"
            rows={1}
            className="flex-1 bg-transparent text-white placeholder-gray-400 text-sm resize-none focus:outline-none max-h-48"
            aria-label="Chat input"
            disabled={isLoading}
          />
          <button
            onClick={handleSubmit}
            disabled={isLoading || !value.trim()}
            className="bg-blue-600 hover:bg-blue-500 disabled:bg-gray-600 disabled:cursor-not-allowed text-white rounded-lg px-4 py-2 text-sm font-medium transition-colors flex-shrink-0"
            aria-label="Send message"
          >
            {isLoading ? "…" : "Send"}
          </button>
        </div>
        <p className="text-gray-600 text-xs mt-1 text-center">
          Enter to send · Shift+Enter for newline
        </p>
      </div>
    </div>
  );
}
