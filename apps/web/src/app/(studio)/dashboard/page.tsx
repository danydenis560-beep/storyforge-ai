"use client";

import { useEffect, useState } from "react";
import { api, ApiError, type Project } from "@/lib/api";
import { Sidebar } from "@/components/Sidebar";

/** Demo cards shown when the API is unreachable or the visitor isn't signed in —
 *  the dashboard should teach the pipeline even in its empty state (docs/09 §7). */
const DEMO_PROJECTS: Project[] = [
  {
    id: "demo-1",
    title: "The Carrier",
    description: "A detective discovers a mysterious package.",
    genre: "mystery",
    format: "series",
    status: "active",
    updated_at: new Date().toISOString(),
  },
  {
    id: "demo-2",
    title: "Moss & Stars",
    description: "A botanist on a generation ship grows the last forest.",
    genre: "scifi",
    format: "short_film",
    status: "active",
    updated_at: new Date().toISOString(),
  },
];

const PIPELINE_STAGES = ["Story", "Characters", "Scenes", "Prompts", "Export"];

export default function Dashboard() {
  const [projects, setProjects] = useState<Project[] | null>(null);
  const [demoMode, setDemoMode] = useState(false);

  useEffect(() => {
    api
      .listProjects()
      .then(setProjects)
      .catch((err: unknown) => {
        // 401 (not signed in) or network error → show the demo state.
        if (err instanceof ApiError || err instanceof TypeError) {
          setDemoMode(true);
          setProjects(DEMO_PROJECTS);
        }
      });
  }, []);

  return (
    <div className="flex min-h-screen">
      <Sidebar />
      <main className="flex-1 p-8">
        <div className="mb-8 flex items-center justify-between">
          <h1 className="text-2xl font-semibold">Your productions</h1>
          <button className="rounded-control bg-accent px-4 py-2 text-sm font-medium text-bg hover:brightness-110">
            + New production
          </button>
        </div>

        {demoMode && (
          <div className="ai-draft mb-6 p-4 text-sm text-ink-dim">
            Showing demo data — start the API (<code className="font-mono">make api-dev</code>)
            and sign in to see your projects. Seed the demo project with{" "}
            <code className="font-mono">python scripts/seed_demo.py</code>.
          </div>
        )}

        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {(projects ?? []).map((p) => (
            <article
              key={p.id}
              className="rounded-card border border-line bg-surface p-5 transition-colors hover:border-accent/50"
            >
              <h2 className="font-medium">{p.title}</h2>
              <p className="mt-1 line-clamp-2 text-sm text-ink-dim">{p.description}</p>
              <p className="mt-3 text-xs uppercase tracking-wide text-ink-dim">
                {p.genre} · {p.format.replace("_", " ")}
              </p>
              <div className="mt-4 flex gap-1" aria-label="pipeline progress">
                {PIPELINE_STAGES.map((stage, i) => (
                  <span
                    key={stage}
                    title={stage}
                    className={`h-1.5 flex-1 rounded-full ${
                      i < 2 ? "bg-accent" : "bg-surface-2"
                    }`}
                  />
                ))}
              </div>
            </article>
          ))}
          {projects === null && (
            <p className="text-sm text-ink-dim">Loading…</p>
          )}
        </div>
      </main>
    </div>
  );
}
