"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";

export default function Sidebar() {
  const pathname = usePathname();

  const links = [
    { href: "/chat", label: "Chat", icon: "💬" },
    { href: "/ingest", label: "Ingest Data", icon: "📁" },
  ];

  return (
    <aside className="w-60 bg-gray-900 border-r border-gray-700 flex flex-col h-full">
      <div className="p-4 border-b border-gray-700">
        <h1 className="text-white font-bold text-lg">Multimodal RAG</h1>
        <p className="text-gray-400 text-xs mt-1">Gemini Embedding 2 Preview</p>
      </div>
      <nav className="flex-1 p-3 space-y-1">
        {links.map((link) => (
          <Link
            key={link.href}
            href={link.href}
            className={`flex items-center gap-3 px-3 py-2 rounded-lg text-sm transition-colors ${
              pathname === link.href
                ? "bg-gray-700 text-white"
                : "text-gray-400 hover:bg-gray-800 hover:text-white"
            }`}
          >
            <span>{link.icon}</span>
            <span>{link.label}</span>
          </Link>
        ))}
      </nav>
      <div className="p-4 border-t border-gray-700">
        <p className="text-gray-500 text-xs">Powered by Euri API</p>
      </div>
    </aside>
  );
}
