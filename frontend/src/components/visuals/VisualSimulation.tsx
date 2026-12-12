import React, { useState, useEffect, useRef } from 'react';
import { VisualConcept } from '../../types';
import { Play, Pause, RotateCcw, Info, ExternalLink, ZoomIn, ZoomOut, Compass, SkipBack, SkipForward, BarChart3, Cpu, Layers, Activity } from 'lucide-react';
import { AdvancedChartView } from './AdvancedChartView';
import { AlgorithmVisualizerView } from './AlgorithmVisualizerView';

interface VisualSimulationProps {
  visual: VisualConcept;
  activeStep?: number;
  onStepSelect?: (step: number) => void;
}

export const VisualSimulation: React.FC<VisualSimulationProps> = ({ visual, activeStep = 1, onStepSelect }) => {
  const [params, setParams] = useState<Record<string, any>>(visual.defaultParams || {});
  const prefersReducedMotion = typeof window !== 'undefined' && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  const [isPlaying, setIsPlaying] = useState<boolean>(!prefersReducedMotion);
  const [activeStepState, setActiveStepState] = useState<number>(activeStep);
  const [spatialZoom, setSpatialZoom] = useState<number>(1.0);
  const [tilt, setTilt] = useState<{ rx: number; ry: number }>({ rx: 0, ry: 0 });
  const availableViews = visual.availableViews && visual.availableViews.length > 0
    ? visual.availableViews
    : visual.algorithmMeta
    ? ['algorithm', 'chart']
    : visual.chartSpec
    ? ['animation', 'chart']
    : ['animation'];
  const [activeView, setActiveView] = useState<string>(availableViews[0]);
  const canvasRef = useRef<HTMLCanvasElement | null>(null);

  useEffect(() => {
    setParams(visual.defaultParams || {});
    setActiveStepState(activeStep || 1);
    const nextViews = visual.availableViews && visual.availableViews.length > 0
      ? visual.availableViews
      : visual.algorithmMeta
      ? ['algorithm', 'chart']
      : visual.chartSpec
      ? ['animation', 'chart']
      : ['animation'];
    setActiveView(nextViews[0]);
  }, [visual, activeStep]);

  const handleParamChange = (name: string, val: any) => {
    setParams(prev => ({ ...prev, [name]: val }));
  };

  // Render simulation on canvas
  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    if (!ctx) return;

    let animId: number;
    let t = 0;

    const render = () => {
      ctx.clearRect(0, 0, canvas.width, canvas.height);
      const width = canvas.width;
      const height = canvas.height;

      if (visual.id === 'newton_second_law') {
        const force = Number(params.force ?? 20);
        const mass = Number(params.mass ?? 5);
        const acceleration = force / mass;

        // Ground line
        ctx.strokeStyle = '#94a3b8';
        ctx.lineWidth = 2;
        ctx.beginPath();
        ctx.moveTo(20, height - 60);
        ctx.lineTo(width - 20, height - 60);
        ctx.stroke();

        // Cart position
        const speed = isPlaying ? (acceleration * 0.4) : 0;
        t += speed;
        const cartWidth = 100 + mass * 3;
        const cartHeight = 50;
        const maxTravel = width - cartWidth - 60;
        const cartX = 40 + (t % maxTravel);
        const cartY = height - 60 - cartHeight;

        // Cart Body
        ctx.fillStyle = '#0ea5e9';
        ctx.roundRect(cartX, cartY, cartWidth, cartHeight, 8);
        ctx.fill();
        ctx.strokeStyle = '#0284c7';
        ctx.lineWidth = 2;
        ctx.stroke();

        // Mass text inside cart
        ctx.fillStyle = '#ffffff';
        ctx.font = 'bold 14px "Plus Jakarta Sans", sans-serif';
        ctx.textAlign = 'center';
        ctx.fillText(`m = ${mass} kg`, cartX + cartWidth / 2, cartY + cartHeight / 2 + 5);

        // Wheels
        ctx.fillStyle = '#334155';
        ctx.beginPath();
        ctx.arc(cartX + 25, height - 55, 12, 0, Math.PI * 2);
        ctx.arc(cartX + cartWidth - 25, height - 55, 12, 0, Math.PI * 2);
        ctx.fill();

        // Force Vector Arrow (Green)
        if (force > 0) {
          const arrowLen = Math.min(120, force * 1.5);
          const arrowStartX = cartX + cartWidth;
          const arrowStartY = cartY + cartHeight / 2;

          ctx.strokeStyle = '#10b981';
          ctx.fillStyle = '#10b981';
          ctx.lineWidth = 4;
          ctx.beginPath();
          ctx.moveTo(arrowStartX, arrowStartY);
          ctx.lineTo(arrowStartX + arrowLen, arrowStartY);
          ctx.stroke();

          // Arrow head
          ctx.beginPath();
          ctx.moveTo(arrowStartX + arrowLen, arrowStartY - 6);
          ctx.lineTo(arrowStartX + arrowLen + 10, arrowStartY);
          ctx.lineTo(arrowStartX + arrowLen, arrowStartY + 6);
          ctx.fill();

          ctx.fillStyle = '#047857';
          ctx.font = 'bold 13px sans-serif';
          ctx.fillText(`F = ${force} N`, arrowStartX + arrowLen / 2, arrowStartY - 10);
        }

        // Live calculation readout box
        ctx.fillStyle = '#f8fafc';
        ctx.strokeStyle = '#e2e8f0';
        ctx.lineWidth = 1;
        ctx.roundRect(20, 20, 220, 75, 8);
        ctx.fill();
        ctx.stroke();

        ctx.fillStyle = '#0f172a';
        ctx.font = 'bold 13px sans-serif';
        ctx.textAlign = 'left';
        ctx.fillText(`Applied Force (F): ${force} N`, 30, 42);
        ctx.fillText(`Inertial Mass (m): ${mass} kg`, 30, 62);

        ctx.fillStyle = '#0284c7';
        ctx.font = 'bold 14px sans-serif';
        ctx.fillText(`Acceleration (a): ${acceleration.toFixed(2)} m/s²`, 30, 83);
      } else if (visual.id === 'calculus_derivative') {
        const xVal = Number(params.xVal ?? 1.5);
        const deltaX = Number(params.deltaX ?? 0.8);

        // Coordinate Origin
        const originX = width / 2;
        const originY = height - 50;
        const scaleX = 40;
        const scaleY = 15;

        // Axes
        ctx.strokeStyle = '#cbd5e1';
        ctx.lineWidth = 1;
        ctx.beginPath();
        ctx.moveTo(30, originY);
        ctx.lineTo(width - 30, originY);
        ctx.moveTo(originX, 20);
        ctx.lineTo(originX, height - 20);
        ctx.stroke();

        // Curve f(x) = x^2
        ctx.strokeStyle = '#6366f1';
        ctx.lineWidth = 3;
        ctx.beginPath();
        for (let px = -3.5; px <= 3.5; px += 0.05) {
          const cy = px * px;
          const sx = originX + px * scaleX;
          const sy = originY - cy * scaleY;
          if (px === -3.5) ctx.moveTo(sx, sy);
          else ctx.lineTo(sx, sy);
        }
        ctx.stroke();

        // Point P
        const yP = xVal * xVal;
        const pxP = originX + xVal * scaleX;
        const pyP = originY - yP * scaleY;

        // Point Q
        const xQ = xVal + deltaX;
        const yQ = xQ * xQ;
        const pxQ = originX + xQ * scaleX;
        const pyQ = originY - yQ * scaleY;

        // Secant Line (Orange)
        ctx.strokeStyle = '#f59e0b';
        ctx.lineWidth = 2;
        ctx.beginPath();
        const secantSlope = (yQ - yP) / (xQ - xVal);
        ctx.moveTo(pxP - 80, pyP + 80 * secantSlope * (scaleY / scaleX));
        ctx.lineTo(pxQ + 80, pyQ - 80 * secantSlope * (scaleY / scaleX));
        ctx.stroke();

        // Tangent Line (Emerald)
        const tangentSlope = 2 * xVal;
        ctx.strokeStyle = '#10b981';
        ctx.setLineDash([4, 4]);
        ctx.lineWidth = 2;
        ctx.beginPath();
        ctx.moveTo(pxP - 70, pyP + 70 * tangentSlope * (scaleY / scaleX));
        ctx.lineTo(pxP + 70, pyP - 70 * tangentSlope * (scaleY / scaleX));
        ctx.stroke();
        ctx.setLineDash([]);

        // Dots P and Q
        ctx.fillStyle = '#6366f1';
        ctx.beginPath();
        ctx.arc(pxP, pyP, 6, 0, Math.PI * 2);
        ctx.fill();

        ctx.fillStyle = '#f59e0b';
        ctx.beginPath();
        ctx.arc(pxQ, pyQ, 5, 0, Math.PI * 2);
        ctx.fill();

        // Readout
        ctx.fillStyle = '#f8fafc';
        ctx.strokeStyle = '#e2e8f0';
        ctx.roundRect(20, 20, 240, 80, 8);
        ctx.fill();
        ctx.stroke();

        ctx.fillStyle = '#0f172a';
        ctx.font = 'bold 12px sans-serif';
        ctx.textAlign = 'left';
        ctx.fillText(`Point x: ${xVal.toFixed(2)}, f(x) = ${(xVal * xVal).toFixed(2)}`, 30, 40);
        ctx.fillText(`Δx interval: ${deltaX.toFixed(2)}`, 30, 58);
        ctx.fillStyle = '#10b981';
        ctx.fillText(`Instantaneous Tangent Slope: ${(2 * xVal).toFixed(2)}`, 30, 78);
      } else if (visual.id === 'sorting_algorithms') {
        // Sorting Bars
        const size = Number(params.arraySize ?? 8);
        const barWidth = Math.floor((width - 80) / size);
        const baseHeights = [30, 75, 45, 90, 60, 110, 80, 130, 50, 95, 40, 120];

        for (let i = 0; i < size; i++) {
          const h = (baseHeights[i % baseHeights.length] / 140) * (height - 100);
          const x = 40 + i * barWidth;
          const y = height - 40 - h;

          const isComparing = i === 2 || i === 3;
          ctx.fillStyle = isComparing ? '#f59e0b' : '#3b82f6';
          ctx.roundRect(x + 4, y, barWidth - 8, h, 4);
          ctx.fill();

          ctx.fillStyle = '#475569';
          ctx.font = '11px monospace';
          ctx.textAlign = 'center';
          ctx.fillText(`${Math.round(h)}`, x + barWidth / 2, height - 20);
        }

        ctx.fillStyle = '#0f172a';
        ctx.font = 'bold 13px sans-serif';
        ctx.textAlign = 'left';
        ctx.fillText("Active Step: Comparing adjacent elements A[2] and A[3]", 30, 35);
      } else if (visual.id === 'circuit_simulation') {
        // --- Interactive Ohm's Law & Circuit Simulation ---
        const voltage = Number(params.voltage ?? 12);
        const resistance = Number(params.resistance ?? 4);
        const current = voltage / Math.max(0.1, resistance);
        const power = voltage * current;

        // Circuit Loop dimensions
        const cLeft = 90;
        const cRight = width - 90;
        const cTop = 50;
        const cBottom = height - 50;

        // Draw circuit wires
        ctx.strokeStyle = '#334155';
        ctx.lineWidth = 4;
        ctx.beginPath();
        ctx.moveTo(cLeft, cTop);
        ctx.lineTo(cRight, cTop);
        ctx.lineTo(cRight, cBottom);
        ctx.lineTo(cLeft, cBottom);
        ctx.closePath();
        ctx.stroke();

        // Battery on left wire
        const batY = (cTop + cBottom) / 2;
        ctx.fillStyle = '#ffffff';
        ctx.fillRect(cLeft - 15, batY - 30, 30, 60);

        // Long plate (+)
        ctx.strokeStyle = '#dc2626';
        ctx.lineWidth = 4;
        ctx.beginPath();
        ctx.moveTo(cLeft - 18, batY - 15);
        ctx.lineTo(cLeft + 18, batY - 15);
        ctx.stroke();

        // Short plate (-)
        ctx.strokeStyle = '#1e293b';
        ctx.lineWidth = 6;
        ctx.beginPath();
        ctx.moveTo(cLeft - 10, batY + 15);
        ctx.lineTo(cLeft + 10, batY + 15);
        ctx.stroke();

        ctx.fillStyle = '#dc2626';
        ctx.font = 'bold 12px sans-serif';
        ctx.textAlign = 'center';
        ctx.fillText(`+ ${voltage}V -`, cLeft - 30, batY + 5);

        // Resistor on right wire (Zigzag)
        const resY = (cTop + cBottom) / 2;
        ctx.fillStyle = '#ffffff';
        ctx.fillRect(cRight - 15, resY - 35, 30, 70);

        ctx.strokeStyle = '#d97706';
        ctx.lineWidth = 3;
        ctx.beginPath();
        ctx.moveTo(cRight, resY - 30);
        ctx.lineTo(cRight + 12, resY - 20);
        ctx.lineTo(cRight - 12, resY - 10);
        ctx.lineTo(cRight + 12, resY);
        ctx.lineTo(cRight - 12, resY + 10);
        ctx.lineTo(cRight + 12, resY + 20);
        ctx.lineTo(cRight, resY + 30);
        ctx.stroke();

        ctx.fillStyle = '#d97706';
        ctx.font = 'bold 12px sans-serif';
        ctx.textAlign = 'left';
        ctx.fillText(`R = ${resistance} Ω`, cRight + 18, resY + 5);

        // Flowing Electron Particles (animated)
        if (isPlaying) {
          t += current * 0.4;
        }
        const perimeter = 2 * (cRight - cLeft + cBottom - cTop);
        const particleCount = 14;

        ctx.fillStyle = '#38bdf8';
        for (let i = 0; i < particleCount; i++) {
          const dist = (t * 8 + (i * perimeter) / particleCount) % perimeter;
          let px = cLeft, py = cTop;

          if (dist < (cRight - cLeft)) {
            // Top wire (moving left to right)
            px = cLeft + dist;
            py = cTop;
          } else if (dist < (cRight - cLeft + cBottom - cTop)) {
            // Right wire (moving down)
            px = cRight;
            py = cTop + (dist - (cRight - cLeft));
          } else if (dist < (2 * (cRight - cLeft) + cBottom - cTop)) {
            // Bottom wire (moving right to left)
            px = cRight - (dist - (cRight - cLeft + cBottom - cTop));
            py = cBottom;
          } else {
            // Left wire (moving up)
            px = cLeft;
            py = cBottom - (dist - (2 * (cRight - cLeft) + cBottom - cTop));
          }

          ctx.beginPath();
          ctx.arc(px, py, 4.5, 0, Math.PI * 2);
          ctx.fill();
        }

        // Live calculation readout box in center
        const boxX = (cLeft + cRight) / 2 - 105;
        const boxY = (cTop + cBottom) / 2 - 42;
        ctx.fillStyle = '#f8fafc';
        ctx.strokeStyle = '#cbd5e1';
        ctx.lineWidth = 1;
        ctx.roundRect(boxX, boxY, 210, 84, 10);
        ctx.fill();
        ctx.stroke();

        ctx.fillStyle = '#0f172a';
        ctx.font = 'bold 12px sans-serif';
        ctx.textAlign = 'left';
        ctx.fillText(`⚡ Ohm's Law (V = I · R)`, boxX + 14, boxY + 22);
        ctx.fillStyle = '#0284c7';
        ctx.font = 'bold 14px sans-serif';
        ctx.fillText(`Current (I): ${current.toFixed(2)} A`, boxX + 14, boxY + 45);
        ctx.fillStyle = '#047857';
        ctx.font = 'bold 12px sans-serif';
        ctx.fillText(`Power Dissipated: ${power.toFixed(1)} W`, boxX + 14, boxY + 68);

      } else if (visual.id === 'photosynthesis_biology') {
        // --- Photosynthesis & Cell Biology Simulation ---
        const lightIntensity = Number(params.lightIntensity ?? 70);
        if (isPlaying) t += (lightIntensity / 100) * 0.8;

        // Background
        ctx.fillStyle = '#f0fdf4';
        ctx.fillRect(0, 0, width, height);

        // Chloroplast Organelle (Oval)
        const cx = width / 2;
        const cy = height / 2 + 10;
        ctx.fillStyle = '#22c55e';
        ctx.beginPath();
        ctx.ellipse(cx, cy, 170, 95, 0, 0, Math.PI * 2);
        ctx.fill();
        ctx.strokeStyle = '#15803d';
        ctx.lineWidth = 4;
        ctx.stroke();

        // Stroma inside
        ctx.fillStyle = '#86efac';
        ctx.beginPath();
        ctx.ellipse(cx, cy, 155, 80, 0, 0, Math.PI * 2);
        ctx.fill();

        // Thylakoid Stacks (Grana)
        const granaX = [cx - 80, cx - 10, cx + 60];
        granaX.forEach((gx) => {
          for (let layer = -2; layer <= 2; layer++) {
            ctx.fillStyle = '#166534';
            ctx.roundRect(gx - 22, cy + layer * 14 - 5, 44, 9, 3);
            ctx.fill();
          }
        });

        // Sunlight Photon Rays (Yellow)
        ctx.strokeStyle = '#eab308';
        ctx.lineWidth = 3;
        for (let ray = 0; ray < 5; ray++) {
          const rx = 50 + ray * 40 + (t * 12) % 30;
          ctx.beginPath();
          ctx.moveTo(rx - 20, 15);
          ctx.lineTo(rx + 20, cy - 60);
          ctx.stroke();
        }

        ctx.fillStyle = '#ca8a04';
        ctx.font = 'bold 12px sans-serif';
        ctx.textAlign = 'left';
        ctx.fillText(`☀️ Sunlight (${lightIntensity}%)`, 30, 30);

        // Chemical reactants and products
        ctx.fillStyle = '#0369a1';
        ctx.font = 'bold 12px sans-serif';
        ctx.textAlign = 'left';
        ctx.fillText(`Inputs: 6 CO₂ + 6 H₂O`, 30, height - 20);

        ctx.fillStyle = '#15803d';
        ctx.font = 'bold 12px sans-serif';
        ctx.textAlign = 'right';
        ctx.fillText(`Outputs: C₆H₁₂O₆ (Glucose) + 6 O₂`, width - 30, height - 20);

        // Animated Bubble O2 floating up
        ctx.fillStyle = 'rgba(56, 189, 248, 0.7)';
        for (let b = 0; b < 4; b++) {
          const bx = cx + 80 + b * 20;
          const by = (cy + 40 - (t * 15 + b * 40)) % 180 + 40;
          ctx.beginPath();
          ctx.arc(bx, by, 7, 0, Math.PI * 2);
          ctx.fill();
          ctx.fillStyle = '#0369a1';
          ctx.font = '9px sans-serif';
          ctx.fillText("O₂", bx - 4, by + 3);
          ctx.fillStyle = 'rgba(56, 189, 248, 0.7)';
        }

      } else if (visual.id === 'automata_dfa_minimization') {
        // --- Interactive DFA Minimization & State Graph Simulation ---
        const inputSym = Number(params.inputSymbol ?? 0);
        if (isPlaying) t += 0.04;

        // Dark clean background
        ctx.fillStyle = '#0f172a';
        ctx.fillRect(0, 0, width, height);

        // State positions
        const states = [
          { id: 'AG', label: '[A, G]', x: 90, y: 110, isStart: true, isAccept: false },
          { id: 'BF', label: '[B, F]', x: 240, y: 80, isStart: false, isAccept: false },
          { id: 'CE', label: '[C, E]', x: 150, y: 220, isStart: false, isAccept: false },
          { id: 'D',  label: '[D]',   x: 330, y: 220, isStart: false, isAccept: false },
          { id: 'H',  label: '[H]',   x: 450, y: 130, isStart: false, isAccept: true }
        ];

        // Draw transition lines and curves
        const transitions = [
          { from: states[0], to: states[1], sym: '0', curveY: -15 },
          { from: states[1], to: states[0], sym: '0', curveY: 15 },
          { from: states[1], to: states[2], sym: '1', curveY: 0 },
          { from: states[2], to: states[3], sym: '0', curveY: 10 },
          { from: states[2], to: states[1], sym: '1', curveY: -10 },
          { from: states[4], to: states[0], sym: '0', curveY: -40 },
          { from: states[4], to: states[3], sym: '1', curveY: 15 }
        ];

        ctx.strokeStyle = '#64748b';
        ctx.lineWidth = 2;
        transitions.forEach(tr => {
          ctx.beginPath();
          const midX = (tr.from.x + tr.to.x) / 2;
          const midY = (tr.from.y + tr.to.y) / 2 + tr.curveY;
          ctx.moveTo(tr.from.x, tr.from.y);
          ctx.quadraticCurveTo(midX, midY, tr.to.x, tr.to.y);
          ctx.stroke();

          // Label
          ctx.fillStyle = '#38bdf8';
          ctx.font = 'bold 11px sans-serif';
          ctx.fillText(tr.sym, midX, midY - 4);
        });

        // Draw State Circles
        states.forEach((st, idx) => {
          const isPulse = (Math.floor(t * 1.5) % 5 === idx);

          // Outer circle
          ctx.fillStyle = isPulse ? '#0284c7' : '#1e293b';
          ctx.strokeStyle = st.isAccept ? '#10b981' : (isPulse ? '#38bdf8' : '#0ea5e9');
          ctx.lineWidth = isPulse ? 3.5 : 2;
          ctx.beginPath();
          ctx.arc(st.x, st.y, 26, 0, Math.PI * 2);
          ctx.fill();
          ctx.stroke();

          // Double circle for accepting state [H]
          if (st.isAccept) {
            ctx.beginPath();
            ctx.arc(st.x, st.y, 20, 0, Math.PI * 2);
            ctx.stroke();
          }

          // Start state arrow
          if (st.isStart) {
            ctx.strokeStyle = '#10b981';
            ctx.fillStyle = '#10b981';
            ctx.lineWidth = 2.5;
            ctx.beginPath();
            ctx.moveTo(st.x - 50, st.y);
            ctx.lineTo(st.x - 28, st.y);
            ctx.stroke();
            ctx.beginPath();
            ctx.moveTo(st.x - 28, st.y);
            ctx.lineTo(st.x - 36, st.y - 5);
            ctx.lineTo(st.x - 36, st.y + 5);
            ctx.fill();
            ctx.font = 'bold 9px sans-serif';
            ctx.fillText("START", st.x - 52, st.y - 7);
          }

          // State text
          ctx.fillStyle = '#ffffff';
          ctx.font = 'bold 11px monospace';
          ctx.textAlign = 'center';
          ctx.fillText(st.label, st.x, st.y + 4);
        });

        // Banner info
        ctx.fillStyle = '#f8fafc';
        ctx.font = 'bold 13px sans-serif';
        ctx.textAlign = 'left';
        ctx.fillText("🔀 Minimized DFA State Diagram", 25, 26);
        ctx.fillStyle = '#10b981';
        ctx.font = '11px sans-serif';
        ctx.fillText("Table-Filling Equivalence: 8 states → 5 minimal classes [A,G], [B,F], [C,E], [D], [H (Accepting)]", 25, 42);

      } else if (visual.id === 'sepm_engineering_research') {
        // --- SEPM: Types of Engineering Research Methodology Visualization ---
        if (isPlaying) t += 0.03;

        ctx.fillStyle = '#f8fafc';
        ctx.fillRect(0, 0, width, height);

        // Header Title
        ctx.fillStyle = '#0f172a';
        ctx.font = 'bold 13px sans-serif';
        ctx.textAlign = 'left';
        ctx.fillText("📊 Types of Engineering Research & Methodology (SEPM)", 25, 26);
        ctx.fillStyle = '#0284c7';
        ctx.font = '11px sans-serif';
        ctx.fillText("Descriptive vs Analytical • Applied vs Fundamental • Quantitative vs Qualitative", 25, 42);

        // 3 Dimension Pillars
        const pillars = [
          {
            title: "1. Approach Type",
            itemA: "Descriptive Research",
            descA: "Presents facts, surveys, observational facts",
            itemB: "Analytical Research",
            descB: "Hypothesis testing, logical evaluation",
            colorA: "#0284c7", colorB: "#0f766e",
            y: 60
          },
          {
            title: "2. Application Purpose",
            itemA: "Applied Research",
            descA: "Immediate practical problems, industry focus",
            itemB: "Fundamental Research",
            descB: "Expands theory, long-term discoveries",
            colorA: "#d97706", colorB: "#7c3aed",
            y: 130
          },
          {
            title: "3. Data & Validation",
            itemA: "Quantitative Research",
            descA: "Numerical data, statistical benchmarks",
            itemB: "Qualitative Research",
            descB: "Interviews, usability, developer feedback",
            colorA: "#16a34a", colorB: "#e11d48",
            y: 200
          }
        ];

        pillars.forEach((p) => {
          const cardW = (width - 70) / 2;

          // Box A
          ctx.fillStyle = '#ffffff';
          ctx.strokeStyle = p.colorA;
          ctx.lineWidth = 1.8;
          ctx.roundRect(25, p.y, cardW - 10, 56, 8);
          ctx.fill();
          ctx.stroke();

          ctx.fillStyle = p.colorA;
          ctx.font = 'bold 11px sans-serif';
          ctx.textAlign = 'left';
          ctx.fillText(`• ${p.itemA}`, 35, p.y + 20);
          ctx.fillStyle = '#64748b';
          ctx.font = '10px sans-serif';
          ctx.fillText(p.descA, 35, p.y + 40);

          // Box B
          const bX = 35 + cardW;
          ctx.fillStyle = '#ffffff';
          ctx.strokeStyle = p.colorB;
          ctx.lineWidth = 1.8;
          ctx.roundRect(bX, p.y, cardW - 10, 56, 8);
          ctx.fill();
          ctx.stroke();

          ctx.fillStyle = p.colorB;
          ctx.font = 'bold 11px sans-serif';
          ctx.fillText(`• ${p.itemB}`, bX + 10, p.y + 20);
          ctx.fillStyle = '#64748b';
          ctx.font = '10px sans-serif';
          ctx.fillText(p.descB, bX + 10, p.y + 40);
        });

        // Pulsing Bottom Result Bar
        ctx.fillStyle = '#1e293b';
        ctx.roundRect(25, height - 26, width - 50, 22, 6);
        ctx.fill();
        ctx.fillStyle = '#38bdf8';
        ctx.font = 'bold 10px sans-serif';
        ctx.textAlign = 'center';
        ctx.fillText("⭐ Engineering Research Outcome: Verified Industrial Problem-Solving & Technical Feasibility", width / 2, height - 12);

      } else if (visual.id === 'wave_optics') {
        // --- Wave Motion & Optics ---
        const freq = Number(params.frequency ?? 2);
        const amp = Number(params.amplitude ?? 30);
        if (isPlaying) t += freq * 0.05;

        ctx.fillStyle = '#0f172a';
        ctx.fillRect(0, 0, width, height);

        // Center centerline
        ctx.strokeStyle = '#334155';
        ctx.setLineDash([4, 4]);
        ctx.beginPath();
        ctx.moveTo(30, height / 2);
        ctx.lineTo(width - 30, height / 2);
        ctx.stroke();
        ctx.setLineDash([]);

        // Animated Wave
        ctx.strokeStyle = '#38bdf8';
        ctx.lineWidth = 3;
        ctx.beginPath();
        for (let x = 30; x < width - 30; x++) {
          const y = height / 2 + Math.sin((x * 0.03) - t) * amp;
          if (x === 30) ctx.moveTo(x, y);
          else ctx.lineTo(x, y);
        }
        ctx.stroke();

        ctx.fillStyle = '#ffffff';
        ctx.font = 'bold 13px sans-serif';
        ctx.textAlign = 'left';
        ctx.fillText(`Wave Propagation: v = f · λ`, 30, 30);
        ctx.fillStyle = '#38bdf8';
        ctx.font = '12px sans-serif';
        ctx.fillText(`Frequency: ${freq} Hz | Amplitude: ${amp} px`, 30, 50);

      } else if (visual.id === 'projectile_motion') {
        const u = Number(params.velocity ?? 28);
        const deg = Number(params.angle ?? 45);
        const g = Number(params.gravity ?? 9.8);
        const rad = (deg * Math.PI) / 180;
        const tTotal = (2 * u * Math.sin(rad)) / g;
        const range = (u * u * Math.sin(2 * rad)) / g;
        const maxH = (u * u * Math.sin(rad) * Math.sin(rad)) / (2 * g);

        if (isPlaying) t += 0.025;
        const simT = (t % Math.max(0.5, tTotal + 0.6));
        const clampedT = Math.min(simT, tTotal);

        const padL = 45, padB = height - 40, usableW = width - 85, usableH = height - 80;
        const scaleX = usableW / Math.max(range, 20);
        const scaleY = usableH / Math.max(maxH * 1.25, 10);
        const scale = Math.min(scaleX, scaleY);

        ctx.fillStyle = '#0f172a';
        ctx.fillRect(0, 0, width, height);

        // Ground
        ctx.strokeStyle = '#334155';
        ctx.lineWidth = 2;
        ctx.beginPath();
        ctx.moveTo(20, padB);
        ctx.lineTo(width - 20, padB);
        ctx.stroke();

        // Full parabolic trajectory
        ctx.strokeStyle = 'rgba(56, 189, 248, 0.45)';
        ctx.setLineDash([5, 4]);
        ctx.lineWidth = 2;
        ctx.beginPath();
        for (let i = 0; i <= 40; i++) {
          const ti = (i / 40) * tTotal;
          const px = padL + u * Math.cos(rad) * ti * scale;
          const py = padB - (u * Math.sin(rad) * ti - 0.5 * g * ti * ti) * scale;
          if (i === 0) ctx.moveTo(px, py);
          else ctx.lineTo(px, py);
        }
        ctx.stroke();
        ctx.setLineDash([]);

        // Peak marker
        const peakX = padL + (range / 2) * scale;
        const peakY = padB - maxH * scale;
        ctx.strokeStyle = '#a855f7';
        ctx.setLineDash([3, 3]);
        ctx.beginPath();
        ctx.moveTo(peakX, padB);
        ctx.lineTo(peakX, peakY);
        ctx.stroke();
        ctx.setLineDash([]);
        ctx.fillStyle = '#e9d5ff';
        ctx.font = 'bold 10px sans-serif';
        ctx.fillText(`H = ${maxH.toFixed(1)}m`, peakX + 6, peakY + 4);

        // Moving projectile
        const bx = padL + u * Math.cos(rad) * clampedT * scale;
        const by = padB - Math.max(0, u * Math.sin(rad) * clampedT - 0.5 * g * clampedT * clampedT) * scale;
        ctx.fillStyle = '#f59e0b';
        ctx.beginPath();
        ctx.arc(bx, by, 8, 0, Math.PI * 2);
        ctx.fill();

        // Velocity vectors vx (green) & vy (pink)
        const vx = u * Math.cos(rad);
        const vy = u * Math.sin(rad) - g * clampedT;
        ctx.strokeStyle = '#10b981';
        ctx.lineWidth = 2.5;
        ctx.beginPath();
        ctx.moveTo(bx, by);
        ctx.lineTo(bx + vx * 0.9, by);
        ctx.stroke();

        ctx.strokeStyle = '#fb7185';
        ctx.beginPath();
        ctx.moveTo(bx, by);
        ctx.lineTo(bx, by - vy * 0.9);
        ctx.stroke();

        ctx.fillStyle = '#f8fafc';
        ctx.font = 'bold 12px sans-serif';
        ctx.textAlign = 'left';
        ctx.fillText(`Projectile Motion · R = ${range.toFixed(1)}m · T = ${tTotal.toFixed(2)}s`, 24, 26);

      } else if (visual.id === 'blood_circulation') {
        const bpm = Number(params.heartRate ?? 72);
        if (isPlaying) t += 0.012 * (bpm / 72);

        ctx.fillStyle = '#f8fafc';
        ctx.fillRect(0, 0, width, height);

        const cx = width / 2;
        const cy = height / 2 + 5;

        // Lungs box (top)
        ctx.fillStyle = '#e0f2fe';
        ctx.strokeStyle = '#0284c7';
        ctx.lineWidth = 2;
        ctx.beginPath();
        ctx.roundRect(cx - 85, 16, 170, 42, 12);
        ctx.fill();
        ctx.stroke();
        ctx.fillStyle = '#0369a1';
        ctx.font = 'bold 12px sans-serif';
        ctx.textAlign = 'center';
        ctx.fillText('LUNGS (O₂ In / CO₂ Out)', cx, 42);

        // Body Tissues box (bottom)
        ctx.fillStyle = '#fef2f2';
        ctx.strokeStyle = '#dc2626';
        ctx.beginPath();
        ctx.roundRect(cx - 95, height - 56, 190, 40, 12);
        ctx.fill();
        ctx.stroke();
        ctx.fillStyle = '#991b1b';
        ctx.fillText('BODY TISSUES (Systemic)', cx, height - 31);

        // 4-Chamber Heart Center
        const chambers = [
          { x: cx - 58, y: cy - 42, w: 54, h: 38, label: 'RA', fill: '#dbeafe', stroke: '#2563eb' },
          { x: cx - 58, y: cy + 2, w: 54, h: 40, label: 'RV', fill: '#bfdbfe', stroke: '#1d4ed8' },
          { x: cx + 4, y: cy - 42, w: 54, h: 38, label: 'LA', fill: '#fee2e2', stroke: '#dc2626' },
          { x: cx + 4, y: cy + 2, w: 54, h: 40, label: 'LV', fill: '#fecaca', stroke: '#b91c1c' }
        ];
        chambers.forEach((c, idx) => {
          const isHi = (activeStepState === 1 && idx < 2) || (activeStepState === 3 && idx >= 2);
          ctx.fillStyle = c.fill;
          ctx.strokeStyle = c.stroke;
          ctx.lineWidth = isHi ? 3 : 1.8;
          ctx.beginPath();
          ctx.roundRect(c.x, c.y, c.w, c.h, 8);
          ctx.fill();
          ctx.stroke();
          ctx.fillStyle = '#0f172a';
          ctx.font = 'bold 12px sans-serif';
          ctx.fillText(c.label, c.x + c.w / 2, c.y + c.h / 2 + 4);
        });

        // Pulmonary & Systemic Loops
        ctx.lineWidth = 4;
        // Right Heart -> Lungs (Deoxygenated blue)
        ctx.strokeStyle = '#3b82f6';
        ctx.beginPath();
        ctx.moveTo(cx - 58, cy + 20);
        ctx.lineTo(cx - 125, cy + 20);
        ctx.lineTo(cx - 125, 37);
        ctx.lineTo(cx - 85, 37);
        ctx.stroke();

        // Lungs -> Left Heart (Oxygenated red)
        ctx.strokeStyle = '#ef4444';
        ctx.beginPath();
        ctx.moveTo(cx + 85, 37);
        ctx.lineTo(cx + 125, 37);
        ctx.lineTo(cx + 125, cy - 22);
        ctx.lineTo(cx + 58, cy - 22);
        ctx.stroke();

        // LV -> Body (Aorta red)
        ctx.strokeStyle = '#ef4444';
        ctx.beginPath();
        ctx.moveTo(cx + 58, cy + 22);
        ctx.lineTo(cx + 135, cy + 22);
        ctx.lineTo(cx + 135, height - 36);
        ctx.lineTo(cx + 95, height - 36);
        ctx.stroke();

        // Body -> RA (Vena Cava blue)
        ctx.strokeStyle = '#3b82f6';
        ctx.beginPath();
        ctx.moveTo(cx - 95, height - 36);
        ctx.lineTo(cx - 135, height - 36);
        ctx.lineTo(cx - 135, cy - 22);
        ctx.lineTo(cx - 58, cy - 22);
        ctx.stroke();

        // Animated blood cells
        const phase = t % 1;
        const drawCell = (x: number, y: number, col: string) => {
          ctx.fillStyle = col;
          ctx.beginPath();
          ctx.arc(x, y, 5.5, 0, Math.PI * 2);
          ctx.fill();
        };
        drawCell(cx - 125, cy + 20 - phase * (cy - 17), '#1d4ed8');
        drawCell(cx + 125, 37 + phase * (cy - 59), '#dc2626');
        drawCell(cx + 135, cy + 22 + phase * (height - 58 - cy), '#dc2626');
        drawCell(cx - 135, height - 36 - phase * (height - 14 - cy), '#1d4ed8');

        ctx.fillStyle = '#334155';
        ctx.font = 'bold 11px sans-serif';
        ctx.textAlign = 'left';
        ctx.fillText(`Heart Rate: ${bpm} BPM`, 16, 24);
        ctx.fillStyle = '#dc2626';
        ctx.fillText('● Oxygenated', 16, 42);
        ctx.fillStyle = '#2563eb';
        ctx.fillText('● Deoxygenated', 16, 58);

      } else {
        // --- INTELLIGENT MULTI-FAMILY VISUALIZATION RENDERER ---
        const zoom = Number(params.zoom ?? 1.0);
        const activeStage = Number(params.activeStage ?? activeStepState ?? 1);
        if (isPlaying) t += 0.03;

        ctx.fillStyle = '#f8fafc';
        ctx.fillRect(0, 0, width, height);

        const family = visual.family || 'concept_mindmap';
        const vData = visual.visualData || { centerTopic: visual.title || 'Concept', nodes: [], comparisons: [] };
        const nodes = vData.nodes && vData.nodes.length > 0 ? vData.nodes : [visual.title || 'Core Concept', 'Key Mechanism', 'Outcome'];

        const drawLabel = (text: string, x: number, y: number, maxW: number, color = '#0f172a', font = 'bold 11px sans-serif') => {
          ctx.fillStyle = color;
          ctx.font = font;
          ctx.textAlign = 'center';
          const short = text.length > 26 ? text.slice(0, 24) + '..' : text;
          ctx.fillText(short, x, y, maxW);
        };

        ctx.save();
        ctx.translate(width / 2, height / 2);
        ctx.scale(zoom, zoom);
        ctx.translate(-width / 2, -height / 2);

        if (family === 'comparison_matrix' && vData.comparisons && vData.comparisons.length > 0) {
          const rows = vData.comparisons.slice(0, 4);
          const startY = 58;
          const rowH = 52;
          drawLabel('Concept Comparison Matrix', width / 2, 28, width - 40, '#0f766e', 'bold 13px sans-serif');
          rows.forEach((row, i) => {
            const y = startY + i * (rowH + 8);
            const isHi = activeStage === i + 1;
            ctx.fillStyle = isHi ? '#ecfdf5' : '#ffffff';
            ctx.strokeStyle = isHi ? '#0d9488' : '#cbd5e1';
            ctx.lineWidth = isHi ? 2.5 : 1.2;
            ctx.beginPath();
            ctx.roundRect(24, y, width / 2 - 34, rowH, 10);
            ctx.roundRect(width / 2 + 10, y, width / 2 - 34, rowH, 10);
            ctx.fill();
            ctx.stroke();

            drawLabel(row.left, 24 + (width / 2 - 34) / 2, y + 30, width / 2 - 48, '#0f766e', 'bold 11px sans-serif');
            drawLabel(row.right, width / 2 + 10 + (width / 2 - 34) / 2, y + 30, width / 2 - 48, '#334155', '11px sans-serif');
          });
        } else if (family === 'architecture_diagram') {
          drawLabel(`System Architecture: ${vData.centerTopic.slice(0, 32)}`, width / 2, 28, width - 40, '#1e3a8a', 'bold 13px sans-serif');
          const layers = nodes.slice(0, 4);
          const layerH = 44;
          const colorsArr = ['#eff6ff', '#ecfdf5', '#fefce8', '#f5f3ff'];
          const bordersArr = ['#2563eb', '#0d9488', '#d97706', '#7c3aed'];
          layers.forEach((lbl, i) => {
            const y = 52 + i * (layerH + 14);
            const isHi = activeStage === i + 1;
            ctx.fillStyle = colorsArr[i % colorsArr.length];
            ctx.strokeStyle = bordersArr[i % bordersArr.length];
            ctx.lineWidth = isHi ? 3 : 1.5;
            ctx.beginPath();
            ctx.roundRect(60, y, width - 120, layerH, 10);
            ctx.fill();
            ctx.stroke();
            drawLabel(`Layer ${i + 1}: ${lbl}`, width / 2, y + 26, width - 140, '#0f172a', 'bold 11px sans-serif');
            if (i < layers.length - 1) {
              ctx.strokeStyle = '#64748b';
              ctx.lineWidth = 2;
              ctx.beginPath();
              ctx.moveTo(width / 2, y + layerH);
              ctx.lineTo(width / 2, y + layerH + 14);
              ctx.stroke();
            }
          });
        } else if (family === 'flowchart_process') {
          drawLabel(`Process Flowchart: ${vData.centerTopic.slice(0, 32)}`, width / 2, 28, width - 40, '#0f766e', 'bold 13px sans-serif');
          const stepsArr = nodes.slice(0, 4);
          const boxW = 128;
          const gap = (width - 60 - stepsArr.length * boxW) / Math.max(1, stepsArr.length - 1);
          const cy = height / 2;
          stepsArr.forEach((st, i) => {
            const bx = 30 + i * (boxW + gap);
            const isHi = activeStage === i + 1;
            ctx.fillStyle = isHi ? '#0f766e' : '#ffffff';
            ctx.strokeStyle = isHi ? '#0f766e' : '#0284c7';
            ctx.lineWidth = isHi ? 3 : 2;
            ctx.beginPath();
            ctx.roundRect(bx, cy - 36, boxW, 72, 12);
            ctx.fill();
            ctx.stroke();
            drawLabel(`Step ${i + 1}`, bx + boxW / 2, cy - 10, boxW - 14, isHi ? '#ccfbf1' : '#0284c7', 'bold 10px sans-serif');
            drawLabel(st, bx + boxW / 2, cy + 12, boxW - 14, isHi ? '#ffffff' : '#0f172a', 'bold 11px sans-serif');

            if (i < stepsArr.length - 1) {
              const ax1 = bx + boxW + 2;
              const ax2 = bx + boxW + gap - 4;
              ctx.strokeStyle = '#0ea5e9';
              ctx.lineWidth = 2.5;
              ctx.beginPath();
              ctx.moveTo(ax1, cy);
              ctx.lineTo(ax2, cy);
              ctx.stroke();
              const pulseX = ax1 + ((t * 35) % Math.max(8, ax2 - ax1));
              ctx.fillStyle = '#0284c7';
              ctx.beginPath();
              ctx.arc(pulseX, cy, 3.5, 0, Math.PI * 2);
              ctx.fill();
            }
          });
        } else if (family === 'timeline_sequence') {
          drawLabel(`Sequence Timeline: ${vData.centerTopic.slice(0, 32)}`, width / 2, 28, width - 40, '#4338ca', 'bold 13px sans-serif');
          const items = nodes.slice(0, 4);
          const cy = height / 2 + 10;
          ctx.strokeStyle = '#6366f1';
          ctx.lineWidth = 4;
          ctx.beginPath();
          ctx.moveTo(50, cy);
          ctx.lineTo(width - 50, cy);
          ctx.stroke();
          items.forEach((it, i) => {
            const px = 70 + (i * (width - 140)) / Math.max(1, items.length - 1);
            const isHi = activeStage === i + 1;
            ctx.fillStyle = isHi ? '#4f46e5' : '#ffffff';
            ctx.strokeStyle = '#4f46e5';
            ctx.lineWidth = 3;
            ctx.beginPath();
            ctx.arc(px, cy, isHi ? 16 : 12, 0, Math.PI * 2);
            ctx.fill();
            ctx.stroke();
            drawLabel(`${i + 1}`, px, cy + 4, 24, isHi ? '#ffffff' : '#4f46e5', 'bold 11px sans-serif');
            drawLabel(it, px, i % 2 === 0 ? cy - 30 : cy + 36, 120, '#0f172a', 'bold 10px sans-serif');
          });
        } else if (family === 'math_function_plot') {
          drawLabel(`Quantitative Function Plot: ${vData.centerTopic.slice(0, 32)}`, width / 2, 26, width - 40, '#0f172a', 'bold 13px sans-serif');
          const ox = 70;
          const oy = height - 45;
          ctx.strokeStyle = '#64748b';
          ctx.lineWidth = 2;
          ctx.beginPath();
          ctx.moveTo(ox, 45);
          ctx.lineTo(ox, oy);
          ctx.lineTo(width - 40, oy);
          ctx.stroke();

          ctx.strokeStyle = '#0d9488';
          ctx.lineWidth = 3;
          ctx.beginPath();
          for (let px = 0; px <= width - 130; px += 4) {
            const xNorm = px / (width - 130);
            const yNorm = Math.pow(xNorm, 1.5);
            const cy = oy - yNorm * (oy - 60);
            if (px === 0) ctx.moveTo(ox + px, cy);
            else ctx.lineTo(ox + px, cy);
          }
          ctx.stroke();
          drawLabel('Input / Independent Variable', width / 2, height - 18, 220, '#475569', '11px sans-serif');
        } else if (visual.id === 'projectile_motion') {
        const u = Number(params.velocity ?? 28);
        const deg = Number(params.angle ?? 45);
        const g = Number(params.gravity ?? 9.8);
        const rad = (deg * Math.PI) / 180;
        const tTotal = (2 * u * Math.sin(rad)) / g;
        const range = (u * u * Math.sin(2 * rad)) / g;
        const maxH = (u * u * Math.sin(rad) * Math.sin(rad)) / (2 * g);

        if (isPlaying) t += 0.025;
        const simT = (t % Math.max(0.5, tTotal + 0.6));
        const clampedT = Math.min(simT, tTotal);

        const padL = 45, padB = height - 40, usableW = width - 85, usableH = height - 80;
        const scaleX = usableW / Math.max(range, 20);
        const scaleY = usableH / Math.max(maxH * 1.25, 10);
        const scale = Math.min(scaleX, scaleY);

        ctx.fillStyle = '#0f172a';
        ctx.fillRect(0, 0, width, height);

        // Ground
        ctx.strokeStyle = '#334155';
        ctx.lineWidth = 2;
        ctx.beginPath();
        ctx.moveTo(20, padB);
        ctx.lineTo(width - 20, padB);
        ctx.stroke();

        // Full parabolic trajectory
        ctx.strokeStyle = 'rgba(56, 189, 248, 0.45)';
        ctx.setLineDash([5, 4]);
        ctx.lineWidth = 2;
        ctx.beginPath();
        for (let i = 0; i <= 40; i++) {
          const ti = (i / 40) * tTotal;
          const px = padL + u * Math.cos(rad) * ti * scale;
          const py = padB - (u * Math.sin(rad) * ti - 0.5 * g * ti * ti) * scale;
          if (i === 0) ctx.moveTo(px, py);
          else ctx.lineTo(px, py);
        }
        ctx.stroke();
        ctx.setLineDash([]);

        // Peak marker
        const peakX = padL + (range / 2) * scale;
        const peakY = padB - maxH * scale;
        ctx.strokeStyle = '#a855f7';
        ctx.setLineDash([3, 3]);
        ctx.beginPath();
        ctx.moveTo(peakX, padB);
        ctx.lineTo(peakX, peakY);
        ctx.stroke();
        ctx.setLineDash([]);
        ctx.fillStyle = '#e9d5ff';
        ctx.font = 'bold 10px sans-serif';
        ctx.fillText(`H = ${maxH.toFixed(1)}m`, peakX + 6, peakY + 4);

        // Moving projectile
        const bx = padL + u * Math.cos(rad) * clampedT * scale;
        const by = padB - Math.max(0, u * Math.sin(rad) * clampedT - 0.5 * g * clampedT * clampedT) * scale;
        ctx.fillStyle = '#f59e0b';
        ctx.beginPath();
        ctx.arc(bx, by, 8, 0, Math.PI * 2);
        ctx.fill();

        // Velocity vectors vx (green) & vy (pink)
        const vx = u * Math.cos(rad);
        const vy = u * Math.sin(rad) - g * clampedT;
        ctx.strokeStyle = '#10b981';
        ctx.lineWidth = 2.5;
        ctx.beginPath();
        ctx.moveTo(bx, by);
        ctx.lineTo(bx + vx * 0.9, by);
        ctx.stroke();

        ctx.strokeStyle = '#fb7185';
        ctx.beginPath();
        ctx.moveTo(bx, by);
        ctx.lineTo(bx, by - vy * 0.9);
        ctx.stroke();

        ctx.fillStyle = '#f8fafc';
        ctx.font = 'bold 12px sans-serif';
        ctx.textAlign = 'left';
        ctx.fillText(`Projectile Motion · R = ${range.toFixed(1)}m · T = ${tTotal.toFixed(2)}s`, 24, 26);

      } else if (visual.id === 'blood_circulation') {
        const bpm = Number(params.heartRate ?? 72);
        if (isPlaying) t += 0.012 * (bpm / 72);

        ctx.fillStyle = '#f8fafc';
        ctx.fillRect(0, 0, width, height);

        const cx = width / 2;
        const cy = height / 2 + 5;

        // Lungs box (top)
        ctx.fillStyle = '#e0f2fe';
        ctx.strokeStyle = '#0284c7';
        ctx.lineWidth = 2;
        ctx.beginPath();
        ctx.roundRect(cx - 85, 16, 170, 42, 12);
        ctx.fill();
        ctx.stroke();
        ctx.fillStyle = '#0369a1';
        ctx.font = 'bold 12px sans-serif';
        ctx.textAlign = 'center';
        ctx.fillText('LUNGS (O₂ In / CO₂ Out)', cx, 42);

        // Body Tissues box (bottom)
        ctx.fillStyle = '#fef2f2';
        ctx.strokeStyle = '#dc2626';
        ctx.beginPath();
        ctx.roundRect(cx - 95, height - 56, 190, 40, 12);
        ctx.fill();
        ctx.stroke();
        ctx.fillStyle = '#991b1b';
        ctx.fillText('BODY TISSUES (Systemic)', cx, height - 31);

        // 4-Chamber Heart Center
        const chambers = [
          { x: cx - 58, y: cy - 42, w: 54, h: 38, label: 'RA', fill: '#dbeafe', stroke: '#2563eb' },
          { x: cx - 58, y: cy + 2, w: 54, h: 40, label: 'RV', fill: '#bfdbfe', stroke: '#1d4ed8' },
          { x: cx + 4, y: cy - 42, w: 54, h: 38, label: 'LA', fill: '#fee2e2', stroke: '#dc2626' },
          { x: cx + 4, y: cy + 2, w: 54, h: 40, label: 'LV', fill: '#fecaca', stroke: '#b91c1c' }
        ];
        chambers.forEach((c, idx) => {
          const isHi = (activeStepState === 1 && idx < 2) || (activeStepState === 3 && idx >= 2);
          ctx.fillStyle = c.fill;
          ctx.strokeStyle = c.stroke;
          ctx.lineWidth = isHi ? 3 : 1.8;
          ctx.beginPath();
          ctx.roundRect(c.x, c.y, c.w, c.h, 8);
          ctx.fill();
          ctx.stroke();
          ctx.fillStyle = '#0f172a';
          ctx.font = 'bold 12px sans-serif';
          ctx.fillText(c.label, c.x + c.w / 2, c.y + c.h / 2 + 4);
        });

        // Pulmonary & Systemic Loops
        ctx.lineWidth = 4;
        // Right Heart -> Lungs (Deoxygenated blue)
        ctx.strokeStyle = '#3b82f6';
        ctx.beginPath();
        ctx.moveTo(cx - 58, cy + 20);
        ctx.lineTo(cx - 125, cy + 20);
        ctx.lineTo(cx - 125, 37);
        ctx.lineTo(cx - 85, 37);
        ctx.stroke();

        // Lungs -> Left Heart (Oxygenated red)
        ctx.strokeStyle = '#ef4444';
        ctx.beginPath();
        ctx.moveTo(cx + 85, 37);
        ctx.lineTo(cx + 125, 37);
        ctx.lineTo(cx + 125, cy - 22);
        ctx.lineTo(cx + 58, cy - 22);
        ctx.stroke();

        // LV -> Body (Aorta red)
        ctx.strokeStyle = '#ef4444';
        ctx.beginPath();
        ctx.moveTo(cx + 58, cy + 22);
        ctx.lineTo(cx + 135, cy + 22);
        ctx.lineTo(cx + 135, height - 36);
        ctx.lineTo(cx + 95, height - 36);
        ctx.stroke();

        // Body -> RA (Vena Cava blue)
        ctx.strokeStyle = '#3b82f6';
        ctx.beginPath();
        ctx.moveTo(cx - 95, height - 36);
        ctx.lineTo(cx - 135, height - 36);
        ctx.lineTo(cx - 135, cy - 22);
        ctx.lineTo(cx - 58, cy - 22);
        ctx.stroke();

        // Animated blood cells
        const phase = t % 1;
        const drawCell = (x: number, y: number, col: string) => {
          ctx.fillStyle = col;
          ctx.beginPath();
          ctx.arc(x, y, 5.5, 0, Math.PI * 2);
          ctx.fill();
        };
        drawCell(cx - 125, cy + 20 - phase * (cy - 17), '#1d4ed8');
        drawCell(cx + 125, 37 + phase * (cy - 59), '#dc2626');
        drawCell(cx + 135, cy + 22 + phase * (height - 58 - cy), '#dc2626');
        drawCell(cx - 135, height - 36 - phase * (height - 14 - cy), '#1d4ed8');

        ctx.fillStyle = '#334155';
        ctx.font = 'bold 11px sans-serif';
        ctx.textAlign = 'left';
        ctx.fillText(`Heart Rate: ${bpm} BPM`, 16, 24);
        ctx.fillStyle = '#dc2626';
        ctx.fillText('● Oxygenated', 16, 42);
        ctx.fillStyle = '#2563eb';
        ctx.fillText('● Deoxygenated', 16, 58);

      } else {
          // CONCEPT MIND MAP (Radial Topic Overview)
          drawLabel(`Concept Map: ${vData.centerTopic.slice(0, 36)}`, width / 2, 26, width - 40, '#0f766e', 'bold 13px sans-serif');
          const cx = width / 2;
          const cy = height / 2 + 8;
          const branches = nodes.slice(0, 4);
          const positions = [
            { x: 115, y: 85 },
            { x: width - 115, y: 85 },
            { x: 115, y: height - 55 },
            { x: width - 115, y: height - 55 }
          ];
          branches.forEach((b, i) => {
            const pos = positions[i % positions.length];
            const isHi = activeStage === i + 1;
            ctx.strokeStyle = isHi ? '#0d9488' : '#94a3b8';
            ctx.lineWidth = isHi ? 3 : 2;
            ctx.beginPath();
            ctx.moveTo(cx, cy);
            ctx.lineTo(pos.x, pos.y);
            ctx.stroke();

            ctx.fillStyle = isHi ? '#ecfdf5' : '#ffffff';
            ctx.strokeStyle = isHi ? '#0d9488' : '#0284c7';
            ctx.lineWidth = 2;
            ctx.beginPath();
            ctx.roundRect(pos.x - 85, pos.y - 22, 170, 44, 10);
            ctx.fill();
            ctx.stroke();
            drawLabel(b, pos.x, pos.y + 4, 155, '#0f172a', 'bold 10.5px sans-serif');
          });

          // Center hub
          ctx.fillStyle = '#0f766e';
          ctx.strokeStyle = '#14b8a6';
          ctx.lineWidth = 3;
          ctx.beginPath();
          ctx.roundRect(cx - 88, cy - 26, 176, 52, 14);
          ctx.fill();
          ctx.stroke();
          drawLabel(vData.centerTopic, cx, cy + 4, 160, '#ffffff', 'bold 11.5px sans-serif');
        }

        ctx.restore();
      }

      if (isPlaying) {
        animId = requestAnimationFrame(render);
      }
    };

    render();
    return () => cancelAnimationFrame(animId);
  }, [visual, params, isPlaying, activeView, activeStepState]);

  const stepCount = visual.explanationSteps?.length || 1;
  const goToStep = (nextStep: number) => {
    const clamped = Math.max(1, Math.min(stepCount, nextStep));
    setActiveStepState(clamped);
    handleParamChange('activeStage', clamped);
    onStepSelect?.(clamped);
  };

  const viewIcon = (v: string) => {
    if (v === 'chart') return <BarChart3 className="w-3.5 h-3.5" />;
    if (v === 'algorithm') return <Cpu className="w-3.5 h-3.5" />;
    if (v === 'diagram') return <Layers className="w-3.5 h-3.5" />;
    return <Activity className="w-3.5 h-3.5" />;
  };

  return (
    <div className="glass-card overflow-hidden flex flex-col h-full">
      {/* Liquid Glass Visual Header */}
      <div className="px-5 py-4 border-b border-slate-200/70 flex flex-col gap-3 bg-white/60 backdrop-blur-md">
        <div className="flex items-start justify-between gap-2">
          <div>
            <div className="flex items-center gap-2 flex-wrap">
              <span className="text-[11px] font-extrabold px-2.5 py-0.5 rounded-full bg-indigo-50 text-primary-700 border border-indigo-200/80">
                {visual.subject}
              </span>
              <span className="text-[11px] font-semibold text-slate-500 flex items-center gap-1">
                <Compass className="w-3 h-3 text-teal-600" /> Spatial Visual Intelligence
              </span>
            </div>
            <h3 className="font-extrabold text-slate-900 text-base mt-1">{visual.title}</h3>
          </div>

          <div className="flex items-center gap-1 shrink-0">
            <button
              type="button"
              onClick={() => goToStep(activeStepState - 1)}
              disabled={activeStepState <= 1}
              className="p-2 rounded-xl bg-white/90 border border-slate-200 text-slate-700 hover:text-primary-600 disabled:opacity-40 transition-all shadow-2xs"
              title="Previous Visual Stage"
            >
              <SkipBack className="w-3.5 h-3.5" />
            </button>
            <button
              type="button"
              onClick={() => setIsPlaying(!isPlaying)}
              className="p-2 rounded-xl bg-white/90 border border-slate-200 text-slate-700 hover:text-primary-600 hover:border-primary-300 transition-all shadow-2xs"
              title={isPlaying ? "Pause" : "Play"}
            >
              {isPlaying ? <Pause className="w-4 h-4" /> : <Play className="w-4 h-4" />}
            </button>
            <button
              type="button"
              onClick={() => goToStep(activeStepState + 1)}
              disabled={activeStepState >= stepCount}
              className="p-2 rounded-xl bg-white/90 border border-slate-200 text-slate-700 hover:text-primary-600 disabled:opacity-40 transition-all shadow-2xs"
              title="Next Visual Stage"
            >
              <SkipForward className="w-3.5 h-3.5" />
            </button>
            <button
              type="button"
              onClick={() => {
                setParams(visual.defaultParams || {});
                setSpatialZoom(1.0);
                setTilt({ rx: 0, ry: 0 });
                goToStep(1);
              }}
              className="p-2 rounded-xl bg-white/90 border border-slate-200 text-slate-700 hover:text-primary-600 transition-all shadow-2xs"
              title="Reset Spatial View & Parameters"
            >
              <RotateCcw className="w-4 h-4" />
            </button>
          </div>
        </div>

        {/* Concept-Relevant View Mode Selector */}
        {availableViews.length > 1 && (
          <div className="flex items-center gap-1.5 flex-wrap">
            {availableViews.map((v) => (
              <button
                key={v}
                type="button"
                onClick={() => setActiveView(v)}
                className={`inline-flex items-center gap-1.5 px-3 py-1.5 rounded-xl text-xs font-bold capitalize transition-all ${
                  activeView === v
                    ? 'bg-indigo-600 text-white shadow-sm'
                    : 'bg-white/80 text-slate-600 border border-slate-200 hover:bg-indigo-50'
                }`}
              >
                {viewIcon(v)}
                {v} View
              </button>
            ))}
          </div>
        )}
      </div>

      {/* Main Visual Stage: Algorithm / Chart / Spatial Canvas */}
      {activeView === 'algorithm' && visual.algorithmMeta ? (
        <div className="p-4 bg-slate-50/60 flex-1">
          <AlgorithmVisualizerView visual={visual} onStepChange={(idx) => goToStep(idx + 1)} />
        </div>
      ) : activeView === 'chart' ? (
        <div className="p-4 bg-slate-50/60 flex-1">
          <AdvancedChartView visual={visual} params={params} />
        </div>
      ) : (
        <div
          className="relative spatial-stage flex-1 min-h-[290px] flex items-center justify-center p-4 overflow-hidden"
          onMouseMove={(e) => {
            if (prefersReducedMotion) return;
            const rect = e.currentTarget.getBoundingClientRect();
            const nx = (e.clientX - rect.left) / rect.width - 0.5;
            const ny = (e.clientY - rect.top) / rect.height - 0.5;
            setTilt({ rx: -ny * 4, ry: nx * 5 });
          }}
          onMouseLeave={() => setTilt({ rx: 0, ry: 0 })}
        >
          <div
            className="w-full flex items-center justify-center transition-transform duration-200 ease-out"
            style={{
              transform: `perspective(1000px) rotateX(${tilt.rx}deg) rotateY(${tilt.ry}deg) scale(${spatialZoom})`
            }}
          >
            <canvas
              ref={canvasRef}
              width={540}
              height={280}
              className="w-full h-full max-h-[300px] rounded-2xl bg-white/95 shadow-2xl border border-white/30 object-contain"
            />
          </div>

          {visual.formula && (
            <div className="absolute top-3 right-3 spatial-dock px-3 py-1.5 text-xs font-mono font-bold text-cyan-200 max-w-[220px] truncate">
              {visual.formula}
            </div>
          )}

          {/* Floating Spatial Zoom & Exploration Dock */}
          <div className="absolute bottom-3 left-1/2 -translate-x-1/2 spatial-dock px-3 py-1.5 flex items-center gap-2 text-[11px] font-semibold">
            <button
              type="button"
              onClick={() => setSpatialZoom(z => Math.max(0.85, Number((z - 0.1).toFixed(2))))}
              className="p-1 rounded-lg hover:bg-white/15 text-slate-200 transition-colors"
              title="Zoom Out"
            >
              <ZoomOut className="w-3.5 h-3.5" />
            </button>
            <span className="text-cyan-200 font-mono min-w-[40px] text-center">{Math.round(spatialZoom * 100)}%</span>
            <button
              type="button"
              onClick={() => setSpatialZoom(z => Math.min(1.25, Number((z + 0.1).toFixed(2))))}
              className="p-1 rounded-lg hover:bg-white/15 text-slate-200 transition-colors"
              title="Zoom In"
            >
              <ZoomIn className="w-3.5 h-3.5" />
            </button>
          </div>
        </div>
      )}

      {/* Interactive Parameter Controls */}
      {visual.paramControls && visual.paramControls.length > 0 && (
        <div className="p-4 bg-slate-50/70 backdrop-blur border-t border-slate-200/70">
          <div className="text-[11px] font-extrabold text-slate-500 uppercase tracking-wider mb-2.5 flex items-center gap-1.5">
            <Info className="w-3.5 h-3.5 text-primary-600" />
            Interactive Spatial Parameters
          </div>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
            {visual.paramControls.map(ctrl => (
              <div key={ctrl.name} className="bg-white/95 p-3 rounded-2xl border border-slate-200/80 shadow-2xs">
                <div className="flex justify-between text-xs font-semibold text-slate-700 mb-1.5">
                  <span>{ctrl.label}</span>
                  <span className="font-bold text-primary-700">
                    {params[ctrl.name] ?? ctrl.min} {ctrl.unit}
                  </span>
                </div>
                <input
                  type="range"
                  min={ctrl.min ?? 0}
                  max={ctrl.max ?? 100}
                  step={ctrl.step ?? 1}
                  value={params[ctrl.name] ?? ctrl.min ?? 0}
                  onChange={(e) => handleParamChange(ctrl.name, parseFloat(e.target.value))}
                  className="w-full accent-primary-600 cursor-pointer h-1.5 bg-slate-200 rounded-lg"
                />
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Step-by-Step Synchronized Walkthrough (High Contrast Study Surface) */}
      {visual.explanationSteps && visual.explanationSteps.length > 0 && (
        <div className="p-4 border-t border-slate-200/70 bg-white/95">
          <div className="text-[11px] font-extrabold text-slate-500 uppercase tracking-wider mb-2.5">
            Synchronized Visual Stages
          </div>
          <div className="space-y-1.5">
            {visual.explanationSteps.map(step => (
              <div
                key={step.step}
                onClick={() => {
                  setActiveStepState(step.step);
                  handleParamChange('activeStage', step.step);
                }}
                className={`p-2.5 rounded-2xl text-xs transition-all cursor-pointer flex items-start gap-2.5 ${
                  activeStepState === step.step
                    ? 'bg-indigo-50/90 border border-indigo-200 text-slate-900 font-semibold shadow-2xs'
                    : 'hover:bg-slate-50 text-slate-600 border border-transparent'
                }`}
              >
                <span className={`w-5 h-5 rounded-full flex items-center justify-center shrink-0 text-[11px] font-bold ${
                  activeStepState === step.step ? 'bg-primary-600 text-white' : 'bg-slate-200 text-slate-600'
                }`}>
                  {step.step}
                </span>
                <span className="leading-relaxed">{step.text}</span>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Verified Educational Videos */}
      {visual.educationalVideos && visual.educationalVideos.length > 0 && (
        <div className="px-4 py-3 bg-slate-50/80 border-t border-slate-200/70 flex items-center justify-between text-xs">
          <span className="text-slate-500 font-semibold">Curated Learning Videos:</span>
          <div className="flex items-center gap-2 flex-wrap">
            {visual.educationalVideos.map((vid, idx) => (
              <a
                key={idx}
                href={vid.url}
                target="_blank"
                rel="noreferrer"
                className="inline-flex items-center gap-1 px-2.5 py-1 rounded-xl bg-white border border-slate-200 hover:border-primary-400 hover:text-primary-700 transition-colors font-semibold text-slate-700"
              >
                <span>{vid.source}</span>
                <ExternalLink className="w-3 h-3 text-slate-400" />
              </a>
            ))}
          </div>
        </div>
      )}
    </div>
  );
};
