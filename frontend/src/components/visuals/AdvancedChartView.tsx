import React, { useMemo, useState } from 'react';
import { VisualConcept } from '../../types';
import { Info } from 'lucide-react';

interface AdvancedChartViewProps {
  visual: VisualConcept;
  params: Record<string, any>;
}

interface Point {
  x: number;
  y: number;
  label?: string;
}

export const AdvancedChartView: React.FC<AdvancedChartViewProps> = ({ visual, params }) => {
  const [hoverIdx, setHoverIdx] = useState<number | null>(null);
  const spec = visual.chartSpec || { kind: 'generic_function', title: visual.title, xLabel: 'x', yLabel: 'y' };
  const W = 440;
  const H = 260;
  const PAD = { top: 26, right: 24, bottom: 38, left: 48 };
  const plotW = W - PAD.left - PAD.right;
  const plotH = H - PAD.top - PAD.bottom;

  const computed = useMemo(() => {
    const kind = spec.kind;

    if (kind === 'source_bar_chart' && spec.data && spec.data.length > 0) {
      const bars = spec.data;
      const maxVal = Math.max(...bars.map((b) => Math.abs(b.value)), 1);
      return { mode: 'bar' as const, bars, maxVal, subtitle: 'Values extracted directly from your uploaded document' };
    }

    if (kind === 'projectile_trajectory') {
      const u = Number(params.velocity ?? 28);
      const deg = Number(params.angle ?? 45);
      const g = Number(params.gravity ?? 9.8);
      const rad = (deg * Math.PI) / 180;
      const range = Math.max(1, (u * u * Math.sin(2 * rad)) / g);
      const maxH = (u * u * Math.sin(rad) * Math.sin(rad)) / (2 * g);
      const pts: Point[] = [];
      const N = 40;
      for (let i = 0; i <= N; i++) {
        const x = (i / N) * range;
        const y = Math.max(0, x * Math.tan(rad) - (g * x * x) / (2 * u * u * Math.cos(rad) * Math.cos(rad)));
        pts.push({ x, y });
      }
      return {
        mode: 'line' as const,
        series: [{ name: `θ=${deg}°, u=${u}m/s`, color: '#4f46e5', points: pts }],
        xMin: 0,
        xMax: Math.max(10, Math.ceil(range * 1.08)),
        yMin: 0,
        yMax: Math.max(5, Math.ceil(maxH * 1.2)),
        marker: { x: range / 2, y: maxH, label: `Peak (${(range / 2).toFixed(1)}m, ${maxH.toFixed(1)}m)` },
        subtitle: `Range R = ${range.toFixed(1)} m · Max Height H = ${maxH.toFixed(1)} m`
      };
    }

    if (kind === 'derivative_tangent') {
      const x0 = Number(params.xVal ?? 2.0);
      const dx = Math.max(0.05, Number(params.deltaX ?? 1.0));
      const fn = (x: number) => x * x;
      const pts: Point[] = [];
      for (let i = -30; i <= 30; i++) {
        const x = i * 0.12;
        pts.push({ x, y: fn(x) });
      }
      const y0 = fn(x0);
      const x1 = x0 + dx;
      const y1 = fn(x1);
      const secSlope = (y1 - y0) / dx;
      const tanSlope = 2 * x0;
      const tanPts: Point[] = [
        { x: x0 - 1.5, y: y0 + tanSlope * -1.5 },
        { x: x0 + 1.5, y: y0 + tanSlope * 1.5 }
      ];
      const secPts: Point[] = [
        { x: x0 - 0.6, y: y0 + secSlope * -0.6 },
        { x: x1 + 0.6, y: y1 + secSlope * 0.6 }
      ];
      return {
        mode: 'line' as const,
        series: [
          { name: 'f(x) = x²', color: '#4f46e5', points: pts },
          { name: `Secant (m=${secSlope.toFixed(2)})`, color: '#f59e0b', points: secPts, dashed: true },
          { name: `Tangent (f'=${tanSlope.toFixed(2)})`, color: '#10b981', points: tanPts }
        ],
        xMin: -3.6,
        xMax: 3.6,
        yMin: -2,
        yMax: 13,
        marker: { x: x0, y: y0, label: `P(${x0.toFixed(1)}, ${y0.toFixed(2)})` },
        subtitle: `Tangent slope f'(${x0.toFixed(1)}) = ${tanSlope.toFixed(2)} | Secant slope = ${secSlope.toFixed(2)}`
      };
    }

    if (kind === 'quadratic') {
      const a = Number(params.a ?? 1);
      const b = Number(params.b ?? -2);
      const c = Number(params.c ?? -3);
      const pts: Point[] = [];
      for (let i = -50; i <= 50; i++) {
        const x = i * 0.12;
        pts.push({ x, y: a * x * x + b * x + c });
      }
      const vx = Math.abs(a) > 0.01 ? -b / (2 * a) : 0;
      const vy = a * vx * vx + b * vx + c;
      return {
        mode: 'line' as const,
        series: [{ name: `${a}x² + ${b}x + ${c}`, color: '#7c3aed', points: pts }],
        xMin: -6,
        xMax: 6,
        yMin: -10,
        yMax: 12,
        marker: { x: vx, y: vy, label: `Vertex (${vx.toFixed(1)}, ${vy.toFixed(1)})` },
        subtitle: `Discriminant D = ${(b * b - 4 * a * c).toFixed(1)}`
      };
    }

    if (kind === 'ohms_law_vi') {
      const V = Number(params.voltage ?? 12);
      const R = Math.max(1, Number(params.resistance ?? 4));
      const I = V / R;
      const pts: Point[] = [];
      for (let v = 0; v <= 24; v += 2) {
        pts.push({ x: v, y: v / R });
      }
      return {
        mode: 'line' as const,
        series: [{ name: `I = V / ${R}Ω`, color: '#0284c7', points: pts }],
        xMin: 0,
        xMax: 24,
        yMin: 0,
        yMax: Math.max(4, Math.ceil(24 / R) + 1),
        marker: { x: V, y: I, label: `(${V}V, ${I.toFixed(2)}A)` },
        subtitle: `Slope 1/R = ${(1 / R).toFixed(3)} S · Operating Power P = ${(V * I).toFixed(1)} W`
      };
    }

    if (kind === 'newton_accel') {
      const F = Number(params.force ?? 20);
      const m = Math.max(1, Number(params.mass ?? 5));
      const a = F / m;
      const pts: Point[] = [];
      for (let f = 0; f <= 100; f += 10) {
        pts.push({ x: f, y: f / m });
      }
      return {
        mode: 'line' as const,
        series: [{ name: `a = F / ${m}kg`, color: '#10b981', points: pts }],
        xMin: 0,
        xMax: 100,
        yMin: 0,
        yMax: Math.max(10, Math.ceil(100 / m)),
        marker: { x: F, y: a, label: `(${F}N, ${a.toFixed(2)}m/s²)` },
        subtitle: `Linear proportionality: a = F / m = ${a.toFixed(2)} m/s²`
      };
    }

    if (kind === 'photosynthesis_rate') {
      const light = Number(params.lightIntensity ?? 70);
      const co2 = Number(params.co2Concentration ?? 50);
      const pts: Point[] = [];
      const co2Factor = 0.4 + 0.6 * (co2 / 100);
      for (let l = 0; l <= 100; l += 5) {
        pts.push({ x: l, y: ((100 * l) / (l + 25)) * co2Factor });
      }
      const curRate = ((100 * light) / (light + 25)) * co2Factor;
      return {
        mode: 'line' as const,
        series: [{ name: `CO₂=${co2}ppm`, color: '#16a34a', points: pts }],
        xMin: 0,
        xMax: 100,
        yMin: 0,
        yMax: 100,
        marker: { x: light, y: curRate, label: `(${light}%, ${curRate.toFixed(0)}%)` },
        subtitle: 'Illustrative light-saturation curve showing enzymatic plateau at high intensity'
      };
    }

    if (kind === 'sine_wave') {
      const freq = Number(params.frequency ?? 2);
      const amp = Number(params.amplitude ?? 30);
      const pts: Point[] = [];
      for (let x = 0; x <= 100; x += 2) {
        pts.push({ x, y: amp * Math.sin((2 * Math.PI * freq * x) / 100) });
      }
      return {
        mode: 'line' as const,
        series: [{ name: `A=${amp}, f=${freq}Hz`, color: '#0ea5e9', points: pts }],
        xMin: 0,
        xMax: 100,
        yMin: -65,
        yMax: 65,
        subtitle: `y(x) = ${amp} sin(2π · ${freq} · x / 100)`
      };
    }

    if (kind === 'complexity_comparison') {
      const ns = [2, 4, 8, 12, 16, 20, 24, 28, 32];
      return {
        mode: 'line' as const,
        series: [
          { name: 'O(log n)', color: '#10b981', points: ns.map((n) => ({ x: n, y: Math.log2(n) })) },
          { name: 'O(n)', color: '#3b82f6', points: ns.map((n) => ({ x: n, y: n })) },
          { name: 'O(n log n)', color: '#f59e0b', points: ns.map((n) => ({ x: n, y: n * Math.log2(n) })) },
          { name: 'O(n²)', color: '#ef4444', points: ns.map((n) => ({ x: n, y: n * n })) }
        ],
        xMin: 0,
        xMax: 32,
        yMin: 0,
        yMax: 1024,
        subtitle: 'Asymptotic growth comparison for increasing input size n'
      };
    }

    // Generic function fallback
    const pts: Point[] = [];
    for (let x = 0; x <= 10; x += 0.5) {
      pts.push({ x, y: x * 1.8 + 2 });
    }
    return {
      mode: 'line' as const,
      series: [{ name: 'Model Curve', color: '#4f46e5', points: pts }],
      xMin: 0,
      xMax: 10,
      yMin: 0,
      yMax: 22,
      subtitle: 'Illustrative mathematical relationship'
    };
  }, [spec, params]);

  return (
    <div className="bg-white rounded-2xl border border-slate-200 p-4 shadow-sm">
      <div className="flex items-start justify-between gap-2 mb-2">
        <div>
          <h4 className="text-xs font-extrabold text-slate-800">{spec.title || visual.title}</h4>
          <p className="text-[11px] text-slate-500">{computed.subtitle}</p>
        </div>
        {visual.isIllustrative !== false && (
          <span className="inline-flex items-center gap-1 text-[10px] font-bold px-2 py-0.5 rounded-full bg-amber-50 text-amber-700 border border-amber-200 shrink-0">
            <Info className="w-3 h-3" /> Illustrative Model
          </span>
        )}
      </div>

      {computed.mode === 'bar' ? (
        <svg viewBox={`0 0 ${W} ${H}`} className="w-full h-auto bg-slate-50/60 rounded-xl border border-slate-100">
          <line x1={PAD.left} y1={H - PAD.bottom} x2={W - PAD.right} y2={H - PAD.bottom} stroke="#cbd5e1" strokeWidth="1.5" />
          <line x1={PAD.left} y1={PAD.top} x2={PAD.left} y2={H - PAD.bottom} stroke="#cbd5e1" strokeWidth="1.5" />
          {computed.bars.map((b, i) => {
            const bw = Math.min(40, (plotW / computed.bars.length) * 0.65);
            const gap = plotW / computed.bars.length;
            const cx = PAD.left + gap * i + gap / 2;
            const bh = (Math.abs(b.value) / computed.maxVal) * (plotH - 12);
            const y = H - PAD.bottom - bh;
            return (
              <g key={i} onMouseEnter={() => setHoverIdx(i)} onMouseLeave={() => setHoverIdx(null)} className="cursor-pointer">
                <rect
                  x={cx - bw / 2}
                  y={y}
                  width={bw}
                  height={bh}
                  rx={5}
                  fill={hoverIdx === i ? '#4338ca' : '#6366f1'}
                />
                <text x={cx} y={y - 5} textAnchor="middle" className="text-[10px] font-bold fill-slate-700">
                  {b.value}
                </text>
                <text x={cx} y={H - PAD.bottom + 14} textAnchor="middle" className="text-[9px] fill-slate-500">
                  {b.label.slice(0, 9)}
                </text>
              </g>
            );
          })}
        </svg>
      ) : (
        <svg viewBox={`0 0 ${W} ${H}`} className="w-full h-auto bg-slate-50/60 rounded-xl border border-slate-100">
          {/* Grid lines */}
          {[0, 0.25, 0.5, 0.75, 1].map((t, idx) => {
            const gy = PAD.top + t * plotH;
            const val = computed.yMax - t * (computed.yMax - computed.yMin);
            return (
              <g key={idx}>
                <line x1={PAD.left} y1={gy} x2={W - PAD.right} y2={gy} stroke="#e2e8f0" strokeDasharray="3 3" />
                <text x={PAD.left - 6} y={gy + 3} textAnchor="end" className="text-[9px] fill-slate-400 font-mono">
                  {Math.abs(val) >= 100 ? val.toFixed(0) : val.toFixed(1)}
                </text>
              </g>
            );
          })}
          {[0, 0.25, 0.5, 0.75, 1].map((t, idx) => {
            const gx = PAD.left + t * plotW;
            const val = computed.xMin + t * (computed.xMax - computed.xMin);
            return (
              <g key={idx}>
                <line x1={gx} y1={PAD.top} x2={gx} y2={H - PAD.bottom} stroke="#e2e8f0" strokeDasharray="3 3" />
                <text x={gx} y={H - PAD.bottom + 13} textAnchor="middle" className="text-[9px] fill-slate-400 font-mono">
                  {val.toFixed(1)}
                </text>
              </g>
            );
          })}

          {/* Axes */}
          <line x1={PAD.left} y1={H - PAD.bottom} x2={W - PAD.right} y2={H - PAD.bottom} stroke="#94a3b8" strokeWidth="1.5" />
          <line x1={PAD.left} y1={PAD.top} x2={PAD.left} y2={H - PAD.bottom} stroke="#94a3b8" strokeWidth="1.5" />

          {/* Axis Labels */}
          <text x={PAD.left + plotW / 2} y={H - 6} textAnchor="middle" className="text-[10px] font-bold fill-slate-600">
            {spec.xLabel || 'x'}
          </text>
          <text
            x={13}
            y={PAD.top + plotH / 2}
            textAnchor="middle"
            transform={`rotate(-90 13 ${PAD.top + plotH / 2})`}
            className="text-[10px] font-bold fill-slate-600"
          >
            {spec.yLabel || 'y'}
          </text>

          {/* Series Paths */}
          {computed.series.map((s, sIdx) => {
            const mapX = (x: number) => PAD.left + ((x - computed.xMin) / (computed.xMax - computed.xMin)) * plotW;
            const mapY = (y: number) => PAD.top + plotH - ((y - computed.yMin) / (computed.yMax - computed.yMin)) * plotH;
            const d = s.points
              .map((p, i) => `${i === 0 ? 'M' : 'L'} ${mapX(p.x).toFixed(1)} ${Math.max(PAD.top, Math.min(H - PAD.bottom, mapY(p.y))).toFixed(1)}`)
              .join(' ');
            return (
              <path
                key={sIdx}
                d={d}
                fill="none"
                stroke={s.color}
                strokeWidth="2.5"
                strokeDasharray={(s as any).dashed ? '5 4' : undefined}
                strokeLinecap="round"
              />
            );
          })}

          {/* Highlight Marker */}
          {computed.marker && (() => {
            const mx = PAD.left + ((computed.marker.x - computed.xMin) / (computed.xMax - computed.xMin)) * plotW;
            const my = PAD.top + plotH - ((computed.marker.y - computed.yMin) / (computed.yMax - computed.yMin)) * plotH;
            if (my < PAD.top - 5 || my > H - PAD.bottom + 5) return null;
            return (
              <g>
                <circle cx={mx} cy={my} r="5.5" fill="#ef4444" stroke="#ffffff" strokeWidth="2" />
                <rect x={Math.min(W - 145, Math.max(PAD.left, mx - 45))} y={Math.max(4, my - 24)} width="128" height="17" rx="5" fill="#0f172a" opacity="0.88" />
                <text x={Math.min(W - 81, Math.max(PAD.left + 64, mx + 19))} y={Math.max(15, my - 12)} textAnchor="middle" className="text-[9px] font-bold fill-white">
                  {computed.marker.label}
                </text>
              </g>
            );
          })()}
        </svg>
      )}

      {/* Legend */}
      {computed.mode === 'line' && (
        <div className="flex flex-wrap gap-3 mt-2.5">
          {computed.series.map((s, idx) => (
            <div key={idx} className="flex items-center gap-1.5 text-[11px] font-semibold text-slate-600">
              <span className="w-3 h-1.5 rounded-full" style={{ backgroundColor: s.color }} />
              {s.name}
            </div>
          ))}
        </div>
      )}
    </div>
  );
};
