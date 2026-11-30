"use client";

import { useState, useRef  } from "react";
import { useRouter } from "next/navigation";
import {
  ArrowUpRight,
  GraphHub,
  Asterisk,
} from "lucide-react";
import gsap from "gsap";
import { useGSAP } from "@gsap/react";

import HeroVisual from "./HeroVisual";

gsap.registerPlugin(useGSAP);

export default function Hero() {
  const [url, setUrl] = useState("");
  const [error, setError] = useState("");
  const router = useRouter();

  function handleSubmit(e: React.FormEvent) {
    e.preventDefault();

    const valid =
      /^https:\/\/github\.com\/[\w.-]+\/[\w.-]+\/?$/.test(
        url.trim()
      );

    if (!valid) {
      setError("Enter a valid public GitHub repository URL.");
      return;
    }

    router.push(
      `/workspace?repo=${encodeURIComponent(url.trim())}`
    );
  }

  const heroRef = useRef<HTMLElement>(null);

useGSAP(() => {
  if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
    return;
  }

  const tl = gsap.timeline();

  tl.from(".hero-reveal", {
    y: 30,
    opacity: 0,
    duration: 0.85,
    stagger: 0.12,
    ease: "power3.out",
  }).from(
    ".hero-visual",
    {
      opacity: 0,
      scale: 0.94,
      duration: 1.2,
      ease: "power2.out",
    },
    "-=0.7"
  );
}, { scope: heroRef });

  return (
    <section
        ref={heroRef}
        className="relative pt-8 pb-12 lg:pt-10 lg:pb-16"
        >

      <div className="mb-6 flex items-center gap-3 font-mono text-[11px] uppercase tracking-[0.2em] text-muted hero-reveal">
        <span className="bg-accent px-2 py-1 text-black">
          001
        </span>
        Autonomous code intelligence
      </div>

      <div className="grid items-center gap-8 lg:grid-cols-[1.3fr_1fr]">

        <div className="relative z-10">

          <h1 className="text-[clamp(3.5rem,7.5vw,8rem)] font-bold leading-[0.9] tracking-[-0.075em] hero-reveal">
            See beyond
            <br />
            <span className="scanline-text">
              syntax.
            </span>
          </h1>

          <p className="mt-8 max-w-lg text-lg leading-relaxed text-muted hero-reveal">
            Understand what lies beneath your code.
            Specialized AI agents inspect, analyze and
            verify your repository — one line at a time.
          </p>

          <form
            onSubmit={handleSubmit}
            className="mt-10 max-w-xl hero-reveal"
          >
            <label className="mb-3 block font-mono text-[10px] uppercase tracking-widest text-muted">
              Enter repository URL
            </label>

            <div className="flex flex-col gap-2 border border-white/15 bg-surface p-2 transition-colors focus-within:border-accent sm:flex-row">

              <div className="flex min-w-0 flex-1 items-center gap-3 px-3">
                <GraphHub size={20} className="shrink-0 text-muted" />

                <input
                  value={url}
                  onChange={(e) => {
                    setUrl(e.target.value);
                    setError("");
                  }}
                  placeholder="github.com/owner/repository"
                  aria-label="GitHub repository URL"
                  className="min-w-0 w-full bg-transparent py-3 text-sm outline-none placeholder:text-neutral-600"
                />
              </div>

              <button
                type="submit"
                className="flex cursor-pointer items-center justify-center gap-3 bg-accent px-6 py-4 font-bold text-black transition-colors hover:bg-white rounded-md"
              >
                Analyze
                <ArrowUpRight
                size={20}
                className="transition-transform duration-300 group-hover:translate-x-0.5 group-hover:-translate-y-0.5"
                />
              </button>
            </div>

            {error && (
              <p className="mt-3 text-sm text-red-400">
                {error}
              </p>
            )}

            <p className="mt-4 font-mono text-[10px] uppercase tracking-wider text-muted hero-reveal">
              Public repositories / Python code analysis
            </p>
          </form>
        </div>

        <div className="hero-visual">
        <HeroVisual />
        </div>
      </div>

      <div className="mt-12 flex items-center gap-3 border-t border-white/10 pt-5">
        <Asterisk size={22} className="text-accent" />
        <span className="font-mono text-[10px] uppercase tracking-widest text-muted hero-reveal">
          From raw source to verified intelligence.
        </span>
      </div>
    </section>
  );
}