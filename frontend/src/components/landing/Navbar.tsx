import { ArrowUpRight, Asterisk, GraphHub } from "lucide-react";

export default function Navbar() {
  return (
    <header className="flex items-center justify-between border-b border-white/10 py-6">
      <a href="/" className="flex items-center gap-2">
        <Asterisk
          size={32}
          strokeWidth={3}
          className="text-accent"
        />

        <span className="text-2xl font-bold tracking-tighter">
          synveil<span className="text-accent">.</span>
        </span>
      </a>

      <div className="hidden items-center gap-2 font-mono text-[10px] tracking-widest text-muted md:flex">
        <span className="h-2 w-2 rounded-full bg-accent" />
        MULTI-AGENT INTELLIGENCE
      </div>

      <a
        href="https://github.com/arthurnate/Synveil"
        target="_blank"
        rel="noopener noreferrer"
        className="flex items-center gap-2 border border-white/15 px-4 py-2.5 text-sm transition-colors hover:border-accent hover:text-accent"
      >
        <GraphHub size={16} />
        GitHub
        <ArrowUpRight size={14} />
      </a>
    </header>
  );
}