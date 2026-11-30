import {
  Workflow,
  ScanSearch,
  ShieldCheck,
  MessagesSquare,
} from "lucide-react";

const features = [
  {
    number: "01",
    icon: Workflow,
    title: "Agent orchestration",
    description:
      "Specialized agents dynamically assigned to investigate your code.",
  },
  {
    number: "02",
    icon: ScanSearch,
    title: "Hybrid intelligence",
    description:
      "Semantic and keyword retrieval across repository source code.",
  },
  {
    number: "03",
    icon: ShieldCheck,
    title: "Verified evidence",
    description:
      "Audit findings reviewed against actual files and source lines.",
  },
  {
    number: "04",
    icon: MessagesSquare,
    title: "Code conversations",
    description:
      "Explore implementation details through contextual repository chat.",
  },
];

export default function FeatureStrip() {
  return (
    <section className="grid gap-px border border-white/10 bg-white/10 sm:grid-cols-2 lg:grid-cols-4">
      {features.map((feature, index) => (
        <article
        key={feature.number}
        className={`group min-h-56 p-6 transition-all duration-300 hover:-translate-y-1 ${
            index === 0
            ? "bg-accent text-black"
            : "bg-background hover:bg-surface"
        }`}
        >
          <div className="flex items-center justify-between">
            <feature.icon
            size={28}
            strokeWidth={1.5}
            className="transition-transform duration-500 group-hover:-rotate-12 group-hover:scale-110"
            />
            <span className="font-mono text-xs opacity-50">
              /{feature.number}
            </span>
          </div>

          <h2 className="mt-12 text-xl font-bold tracking-tight">
            {feature.title}
          </h2>

          <p className="mt-3 text-sm leading-relaxed opacity-60">
            {feature.description}
          </p>
        </article>
      ))}
    </section>
  );
}