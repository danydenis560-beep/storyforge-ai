"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";

/** Studio navigation — IA defined in docs/09 §3. */
const SECTIONS = [
  { href: "/dashboard", label: "Dashboard", icon: "▦" },
  { href: "/dashboard#story", label: "Story", icon: "📖" },
  { href: "/dashboard#characters", label: "Characters", icon: "👤" },
  { href: "/dashboard#world", label: "World", icon: "🌍" },
  { href: "/dashboard#scenes", label: "Scenes", icon: "🎬" },
  { href: "/dashboard#prompts", label: "Prompts", icon: "⚡" },
  { href: "/dashboard#export", label: "Export", icon: "📦" },
] as const;

export function Sidebar() {
  const pathname = usePathname();
  return (
    <aside className="flex w-52 shrink-0 flex-col border-r border-line bg-surface p-4">
      <Link href="/" className="mb-8 flex items-center gap-2 font-semibold">
        <span aria-hidden>⚒</span> StoryForge
      </Link>
      <nav className="flex flex-col gap-1 text-sm">
        {SECTIONS.map((s) => (
          <Link
            key={s.label}
            href={s.href}
            className={`flex items-center gap-2 rounded-control px-3 py-2 hover:bg-surface-2 ${
              pathname === s.href ? "bg-surface-2 text-accent" : "text-ink-dim"
            }`}
          >
            <span aria-hidden>{s.icon}</span> {s.label}
          </Link>
        ))}
      </nav>
      <div className="mt-auto text-xs text-ink-dim">
        <p>v0.1.0 · mock provider</p>
      </div>
    </aside>
  );
}
