"use client";

import { useRef, useState, type DragEvent, type ChangeEvent } from "react";

const ACCEPTED = ".txt,.pdf,.png,.jpg,.jpeg,.mp3,.wav,.mp4,.mov";

interface Props {
  onFiles: (files: File[]) => void;
  disabled?: boolean;
}

export default function FileUploader({ onFiles, disabled }: Props) {
  const [isDragging, setIsDragging] = useState(false);
  const inputRef = useRef<HTMLInputElement>(null);

  const handleDrop = (e: DragEvent<HTMLDivElement>) => {
    e.preventDefault();
    setIsDragging(false);
    if (disabled) return;
    const files = Array.from(e.dataTransfer.files);
    if (files.length > 0) onFiles(files);
  };

  const handleChange = (e: ChangeEvent<HTMLInputElement>) => {
    const files = Array.from(e.target.files ?? []);
    if (files.length > 0) onFiles(files);
    e.target.value = "";
  };

  return (
    <div
      onDragOver={(e) => { e.preventDefault(); setIsDragging(true); }}
      onDragLeave={() => setIsDragging(false)}
      onDrop={handleDrop}
      onClick={() => !disabled && inputRef.current?.click()}
      role="button"
      tabIndex={0}
      aria-label="Drop files here or click to upload"
      onKeyDown={(e) => { if (e.key === "Enter" || e.key === " ") inputRef.current?.click(); }}
      className={`border-2 border-dashed rounded-xl p-10 text-center cursor-pointer transition-colors ${
        isDragging
          ? "border-blue-500 bg-blue-900/20"
          : "border-gray-600 hover:border-gray-500 bg-gray-800/50"
      } ${disabled ? "opacity-50 cursor-not-allowed" : ""}`}
    >
      <input
        ref={inputRef}
        type="file"
        accept={ACCEPTED}
        multiple
        onChange={handleChange}
        className="hidden"
        aria-hidden
      />
      <p className="text-4xl mb-3">📂</p>
      <p className="text-gray-300 font-medium">Drag & drop files here</p>
      <p className="text-gray-500 text-sm mt-1">or click to browse</p>
      <p className="text-gray-600 text-xs mt-3">
        Supported: .txt, .pdf, .png, .jpg, .jpeg, .mp3, .wav, .mp4, .mov
      </p>
    </div>
  );
}
