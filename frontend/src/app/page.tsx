import Navbar from "@/components/landing/Navbar";
import Hero from "@/components/landing/Hero";
import FeatureStrip from "@/components/landing/FeatureStrip";

export default function Home() {
  return (
    <main className="mx-auto min-h-screen max-w-[1600px] px-6 md:px-12 lg:px-16">
      <Navbar />
      <Hero />
      <FeatureStrip />

      <footer className="flex flex-wrap items-center justify-between gap-4 py-8 font-mono text-[10px] uppercase tracking-widest text-muted">
        <span>© 2026 Synveil</span>
        <span>Built for the curious.</span>
        <span>System v0.1</span>
      </footer>
    </main>
  );
}