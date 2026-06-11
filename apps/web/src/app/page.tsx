import Link from "next/link";

const PIPELINE = ["Idea", "Story", "Characters", "Scenes", "Prompts", "Export"];

const PLATFORMS = ["Veo", "Kling", "Runway", "Pika", "Luma", "Midjourney", "Flux", "SD"];

const FEATURES: { title: string; body: string }[] = [
  {
    title: "One canon, every platform",
    body: "A live story bible feeds compilers for 8 AI platforms. Change a character's coat once — every prompt everywhere updates.",
  },
  {
    title: "Consistency is enforced, not hoped for",
    body: "Locked appearance fields become verbatim consistency tokens. Drift gets flagged before you render, not after.",
  },
  {
    title: "Camera grammar, not vibes",
    body: "Shot lists with real direction — sizes, angles, movement, lighting — compiled into each platform's dialect.",
  },
  {
    title: "Yours, forever",
    body: "MIT-licensed, self-hostable with one command, exports everything. Your worlds never live in someone else's database.",
  },
];

export default function Landing() {
  return (
    <main className="mx-auto max-w-5xl px-6 py-16">
      <header className="flex items-center justify-between">
        <div className="flex items-center gap-2 text-lg font-semibold">
          <span aria-hidden>⚒</span> StoryForge <span className="text-accent">AI</span>
        </div>
        <nav className="flex items-center gap-5 text-sm text-ink-dim">
          <a href="https://github.com/storyforge-ai/storyforge" className="hover:text-ink">
            GitHub
          </a>
          <a href="/docs" className="hover:text-ink">
            Docs
          </a>
          <Link
            href="/dashboard"
            className="rounded-control bg-accent px-4 py-2 font-medium text-bg hover:brightness-110"
          >
            Open studio
          </Link>
        </nav>
      </header>

      <section className="mt-20 text-center">
        <h1 className="mx-auto max-w-3xl text-5xl font-semibold leading-tight">
          Type one idea.
          <br />
          Leave with a <span className="text-accent">production</span>.
        </h1>
        <p className="mx-auto mt-6 max-w-2xl text-lg text-ink-dim">
          The open-source AI video creation OS. Story, characters, world, scenes, shot
          lists — and ready-to-paste prompts for every major AI video platform, all from
          one consistent creative graph.
        </p>

        <div className="mt-10 flex flex-wrap items-center justify-center gap-2 text-sm">
          {PIPELINE.map((step, i) => (
            <span key={step} className="flex items-center gap-2">
              <span
                className={`rounded-full border border-line px-3 py-1 ${
                  i === 0 ? "border-accent text-accent" : "text-ink-dim"
                }`}
              >
                {step}
              </span>
              {i < PIPELINE.length - 1 && <span className="text-ink-dim">→</span>}
            </span>
          ))}
        </div>

        <div className="mx-auto mt-12 max-w-2xl rounded-card border border-line bg-surface p-6 text-left">
          <p className="text-xs uppercase tracking-wide text-ink-dim">Try the idea</p>
          <p className="prompt-mono mt-2">
            “A story about a detective who discovers a mysterious package.”
          </p>
          <p className="mt-4 text-sm text-ink-dim">
            → 6 episodes · 3 consistent characters · 18 scenes · 54 shots · prompts
            compiled for{" "}
            {PLATFORMS.map((p, i) => (
              <span key={p}>
                <span className="text-ink">{p}</span>
                {i < PLATFORMS.length - 1 ? " · " : ""}
              </span>
            ))}
          </p>
        </div>
      </section>

      <section className="mt-24 grid gap-4 sm:grid-cols-2">
        {FEATURES.map((f) => (
          <div key={f.title} className="rounded-card border border-line bg-surface p-6">
            <h3 className="font-medium">{f.title}</h3>
            <p className="mt-2 text-sm leading-relaxed text-ink-dim">{f.body}</p>
          </div>
        ))}
      </section>

      <footer className="mt-24 border-t border-line pt-8 text-sm text-ink-dim">
        <p>
          MIT licensed · self-host with <code className="font-mono">docker compose up</code> ·
          built in public by the StoryForge community.
        </p>
      </footer>
    </main>
  );
}
