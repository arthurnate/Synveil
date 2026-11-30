export default function HeroVisual() {
  return (
    <div className="relative flex aspect-square w-full items-center justify-center overflow-hidden">

      <div className="absolute inset-0 grid-background" />

      <div className="absolute h-64 w-64 rounded-full bg-accent/10 blur-[100px]" />

      <div className="absolute left-4 top-4 font-mono text-[10px] tracking-widest text-muted">
        FIG_01 — CODE TOPOLOGY
      </div>

      <svg
        viewBox="0 0 400 400"
        className="relative w-full max-w-[480px]"
        aria-hidden="true"
      >
        <g transform="translate(200 200)">
            <g className="wireframe-rotation">
          {Array.from({ length: 28 }, (_, i) => (
            <ellipse
              key={i}
              cx={0}
              cy={0}
              rx={145}
              ry={Math.max(
                5,
                Math.abs(Math.cos(i * Math.PI / 28)) * 145
                ).toFixed(4)}
              transform={`rotate(${(i * 6.43).toFixed(2)})`}
              fill="none"
              stroke="#d9fa53"
              strokeWidth={0.8}
              opacity={(0.45 + (i % 4) * 0.12).toFixed(2)}
            />
          ))}
        </g>
        </g>

        <circle
          cx="200"
          cy="200"
          r="175"
          fill="none"
          stroke="#ffffff"
          strokeOpacity="0.12"
          strokeDasharray="3 8"
        />

        <path
          d="M20 200 H380 M200 20 V380"
          stroke="white"
          strokeOpacity="0.1"
        />

        <circle cx="200" cy="200" r="5" fill="#d9fa53" />
        <circle cx="325" cy="125" r="5" fill="#d9fa53" />
        <circle cx="80" cy="280" r="3" fill="#f5f5f0" />
      </svg>

      <div className="absolute bottom-4 right-4 text-right font-mono text-[10px] leading-relaxed tracking-widest text-muted">
        STRUCTURE / SEMANTICS
        <br />
        <span className="text-accent">EVIDENCE / INTELLIGENCE</span>
      </div>
    </div>
  );
}