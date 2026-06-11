import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "StoryForge AI — the open-source AI video creation OS",
  description:
    "Turn one idea into a complete video production: story, characters, scenes, and platform-ready prompts for Veo, Kling, Runway, Pika, Luma, Midjourney and more.",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en" className="dark">
      <body className="min-h-screen">{children}</body>
    </html>
  );
}
