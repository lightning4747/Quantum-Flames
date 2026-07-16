import { useEffect, useRef, useState } from "react";
import type { FlamesResponse } from "../api/flames";
import "./ResultCard.css";

const TIER_CONFIG: Record<string, { color: string; emoji: string; glow: string }> = {
  "Arch Nemesis":  { color: "#dc2626", emoji: "⚔️",  glow: "rgba(220,38,38,0.45)" },
  "Enemies":       { color: "#f97316", emoji: "🔥",  glow: "rgba(249,115,22,0.4)"  },
  "Passers-by":    { color: "#64748b", emoji: "👋",  glow: "rgba(100,116,139,0.3)" },
  "Close Friends": { color: "#38bdf8", emoji: "🤝",  glow: "rgba(56,189,248,0.4)"  },
  "Has a Chance":  { color: "#a78bfa", emoji: "💫",  glow: "rgba(167,139,250,0.45)" },
  "Lovers":        { color: "#f472b6", emoji: "💕",  glow: "rgba(244,114,182,0.5)"  },
  "Soulmates":     { color: "#fbbf24", emoji: "💛",  glow: "rgba(251,191,36,0.5)"  },
  "God's Plan":    { color: "#ffffff", emoji: "✨",  glow: "rgba(255,255,255,0.55)" },
};

interface Props extends FlamesResponse {}

function useCountUp(target: number, duration = 1200) {
  const [value, setValue] = useState(0);
  const raf = useRef<number | null>(null);

  useEffect(() => {
    const start = performance.now();
    const tick = (now: number) => {
      const elapsed = now - start;
      const progress = Math.min(elapsed / duration, 1);
      const eased = 1 - Math.pow(1 - progress, 3); // ease-out cubic
      setValue(parseFloat((eased * target).toFixed(2)));
      if (progress < 1) raf.current = requestAnimationFrame(tick);
    };
    raf.current = requestAnimationFrame(tick);
    return () => { if (raf.current) cancelAnimationFrame(raf.current); };
  }, [target, duration]);

  return value;
}

export function ResultCard({ tier, score_pct, distribution, shots }: Props) {
  const cfg = TIER_CONFIG[tier] ?? { color: "#a78bfa", emoji: "🌌", glow: "rgba(167,139,250,0.4)" };
  const animatedScore = useCountUp(score_pct);
  const [expanded, setExpanded] = useState(false);

  const bitstrings = ["11", "00", "01", "10"];

  return (
    <div className="result-card" style={{ "--tier-color": cfg.color, "--tier-glow": cfg.glow } as React.CSSProperties}>
      <div className="tier-emoji">{cfg.emoji}</div>

      <h2 className="tier-label" style={{ color: cfg.color, textShadow: `0 0 24px ${cfg.glow}` }}>
        {tier}
      </h2>

      <div className="score-ring">
        <svg viewBox="0 0 120 120" className="score-svg">
          <circle cx="60" cy="60" r="52" className="track" />
          <circle
            cx="60" cy="60" r="52"
            className="fill-arc"
            style={{
              stroke: cfg.color,
              strokeDasharray: `${(score_pct / 100) * 327} 327`,
              filter: `drop-shadow(0 0 8px ${cfg.glow})`,
            }}
          />
        </svg>
        <div className="score-inner">
          <span className="score-number">{animatedScore.toFixed(1)}</span>
          <span className="score-unit">%</span>
        </div>
      </div>

      <p className="score-label">compatibility</p>

      <button
        className="details-toggle"
        onClick={() => setExpanded((v) => !v)}
        aria-expanded={expanded}
        id="quantum-details-btn"
      >
        {expanded ? "Hide" : "Show"} Quantum Details
        <span className={`chevron ${expanded ? "chevron--open" : ""}`}>›</span>
      </button>

      {expanded && (
        <div className="distribution">
          <h3 className="dist-title">Shot Distribution ({shots.toLocaleString()} shots)</h3>
          <div className="dist-rows">
            {bitstrings.map((bits) => {
              const count = distribution[bits] ?? 0;
              const pct = ((count / shots) * 100).toFixed(1);
              const barW = (count / shots) * 100;
              return (
                <div className="dist-row" key={bits}>
                  <code className="dist-bits">{bits}</code>
                  <div className="dist-bar-track">
                    <div
                      className="dist-bar-fill"
                      style={{ width: `${barW}%`, background: cfg.color }}
                    />
                  </div>
                  <span className="dist-pct">{pct}%</span>
                  <span className="dist-count">({count.toLocaleString()})</span>
                </div>
              );
            })}
          </div>
        </div>
      )}
    </div>
  );
}
