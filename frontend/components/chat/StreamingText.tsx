"use client";

interface Props {
  content: string;
  isStreaming: boolean;
}

export default function StreamingText({ content, isStreaming }: Props) {
  return (
    <span className="whitespace-pre-wrap break-words">
      {content}
      {isStreaming && (
        <span className="inline-block w-2 h-4 bg-gray-400 ml-0.5 animate-pulse" />
      )}
    </span>
  );
}
