"use client";

import { useState } from "react";

interface Props {
  onSubmit: (text: string, sourceName?: string) => void;
  disabled?: boolean;
}

export default function TextInput({ onSubmit, disabled }: Props) {
  const [text, setText] = useState("");
  const [sourceName, setSourceName] = useState("");

  const handleSubmit = () => {
    if (!text.trim() || disabled) return;
    onSubmit(text.trim(), sourceName.trim() || undefined);
    setText("");
    setSourceName("");
  };

  return (
    <div className="bg-gray-800 rounded-xl border border-gray-700 p-4">
      <h3 className="text-white font-medium mb-3">Paste Raw Text</h3>
      <input
        type="text"
        value={sourceName}
        onChange={(e) => setSourceName(e.target.value)}
        placeholder="Source name (optional)"
        className="w-full bg-gray-700 text-white text-sm rounded-lg px-3 py-2 mb-3 border border-gray-600 focus:outline-none focus:border-blue-500"
        aria-label="Source name"
      />
      <textarea
        value={text}
        onChange={(e) => setText(e.target.value)}
        placeholder="Paste text here…"
        rows={6}
        className="w-full bg-gray-700 text-white text-sm rounded-lg px-3 py-2 mb-3 border border-gray-600 focus:outline-none focus:border-blue-500 resize-y"
        aria-label="Text to ingest"
      />
      <button
        onClick={handleSubmit}
        disabled={disabled || !text.trim()}
        className="bg-blue-600 hover:bg-blue-500 disabled:bg-gray-600 disabled:cursor-not-allowed text-white rounded-lg px-5 py-2 text-sm font-medium transition-colors"
      >
        Ingest Text
      </button>
    </div>
  );
}
