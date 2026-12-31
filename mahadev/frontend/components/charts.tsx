"use client";

// Dependency-free SVG charts tuned for the dark navy theme.

export function Donut({ slices, size = 148 }: {
  slices: { label: string; value: number; color: string }[]; size?: number;
}) {
  const total = slices.reduce((s, x) => s + x.value, 0);
  const r = size / 2 - 12;
  const c = 2 * Math.PI * r;
  let acc = 0;
  return (
    <div className="flex items-center gap-5">
      <svg width={size} height={size} viewBox={`0 0 ${size} ${size}`}>
        <circle cx={size / 2} cy={size / 2} r={r} fill="none" stroke="rgba(255,255,255,0.06)" strokeWidth={14} />
        {total > 0 && slices.map((s, i) => {
          const frac = s.value / total;
          const dash = `${frac * c} ${c}`;
          const offset = -acc * c;
          acc += frac;
          return (
            <circle key={i} cx={size / 2} cy={size / 2} r={r} fill="none" stroke={s.color}
              strokeWidth={14} strokeDasharray={dash} strokeDashoffset={offset}
              transform={`rotate(-90 ${size / 2} ${size / 2})`} strokeLinecap="butt" />
          );
        })}
        <text x="50%" y="50%" textAnchor="middle" dominantBaseline="central"
          fill="#e2e8f0" fontSize="20" fontWeight="700">{total}</text>
      </svg>
      <ul className="space-y-1.5 text-xs">
        {slices.map((s, i) => (
          <li key={i} className="flex items-center gap-2 text-slate-300">
            <span className="h-2.5 w-2.5 rounded-sm" style={{ background: s.color }} />
            {s.label} <span className="font-semibold text-slate-100">{s.value}</span>
          </li>
        ))}
      </ul>
    </div>
  );
}

export function Sparkline({ points, width = 260, height = 64, color = "#14B8A6" }: {
  points: number[]; width?: number; height?: number; color?: string;
}) {
  const max = Math.max(...points, 1);
  const step = points.length > 1 ? width / (points.length - 1) : width;
  const coords = points.map((p, i) => `${i * step},${height - (p / max) * (height - 8) - 4}`);
  const path = "M" + coords.join(" L");
  return (
    <svg width={width} height={height} viewBox={`0 0 ${width} ${height}`}>
      <defs>
        <linearGradient id="spark" x1="0" x2="0" y1="0" y2="1">
          <stop offset="0%" stopColor={color} stopOpacity="0.35" />
          <stop offset="100%" stopColor={color} stopOpacity="0" />
        </linearGradient>
      </defs>
      <path d={`${path} L${width},${height} L0,${height} Z`} fill="url(#spark)" />
      <path d={path} fill="none" stroke={color} strokeWidth="2.5" strokeLinejoin="round" />
    </svg>
  );
}
