"use client";

import { useState } from "react";
import type { CompiledPrompt } from "@/lib/api";

/** The most-used surface in the app: prompt text + one-click copy (docs/09 §1.4). */
export function PromptCard({ prompt }: { prompt: CompiledPrompt }) {
  const [copied, setCopied] = useState(false);

  async function copy() {
    await navigator.clipboard.writeText(prompt.content);
    setCopied(true);
    setTimeout(() => setCopied(false), 1500);
  }

  return (
    <div className="rounded-card border border-line bg-surface p-4">
      <div className="mb-2 flex items-center justify-between gap-2">
        <div className="flex items-center gap-2 text-xs text-ink-dim">
          {prompt.shot_number != null && <span>Shot {prompt.shot_number}</span>}
          <span className="rounded-full border border-line px-2 py-0.5 uppercase tracking-wide">
            {prompt.platform}
          </span>
          <span>{prompt.kind}</span>
        </div>
        <button
          onClick={copy}
          className="rounded-control border border-line px-3 py-1 text-xs text-ink-dim hover:border-accent hover:text-accent"
        >
          {copied ? "✓ copied" : "⧉ copy"}
        </button>
      </div>

      <p className="prompt-mono whitespace-pre-wrap">{prompt.content}</p>

      {Object.keys(prompt.params).length > 0 && (
        <p className="mt-2 font-mono text-xs text-ink-dim">
          {Object.entries(prompt.params)
            .map(([k, v]) => `${k}=${typeof v === "object" ? JSON.stringify(v) : String(v)}`)
            .join("  ")}
        </p>
      )}

      {prompt.warnings.length > 0 && (
        <ul className="mt-2 space-y-1">
          {prompt.warnings.map((w) => (
            <li key={w} className="text-xs text-warn">
              ⚠ {w}
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
