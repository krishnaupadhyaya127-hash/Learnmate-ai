import React, { useState, useEffect, useRef } from 'react';
import { VisualConcept } from '../../types';
import { Play, Pause, RotateCcw, Info, ExternalLink } from 'lucide-react';

interface VisualSimulationProps {
  visual: VisualConcept;
  activeStep?: number;
}

export const VisualSimulation: React.FC<VisualSimulationProps> = ({ visual, activeStep = 1 }) => {
  const [params, setParams] = useState<Record<string, any>>(visual.defaultParams || {});
  const [isPlaying, setIsPlaying] = useState<boolean>(true);
  const [activeStepState, setActiveStepState] = useState<number>(activeStep);
  const canvasRef = useRef<HTMLCanvasElement | null>(null);

  useEffect(() => {
    setParams(visual.defaultParams || {});
    setActiveStepState(activeStep || 1);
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

      } else {
        // --- DYNAMIC CONCEPT & PROCESS FLOW FOR USER NOTES / CUSTOM TOPICS ---
        const intensity = Number(params.intensity ?? 60);
        const flowSpeed = Number(params.flowSpeed ?? 1.5);
        if (isPlaying) t += flowSpeed * 0.03;

        // Background
        ctx.fillStyle = '#f8fafc';
        ctx.fillRect(0, 0, width, height);

        const nodeY = height / 2;
        const n1X = 110;
        const n2X = width / 2;
        const n3X = width - 110;

        // Connecting paths
        ctx.strokeStyle = '#94a3b8';
        ctx.lineWidth = 3;
        ctx.beginPath();
        ctx.moveTo(n1X, nodeY);
        ctx.lineTo(n2X, nodeY);
        ctx.lineTo(n3X, nodeY);
        ctx.stroke();

        // Flowing particles along the concept path
        const pCycle = 180;
        ctx.fillStyle = '#0ea5e9';
        for (let p = 0; p < 6; p++) {
          const pDist = ((t * 40 + p * 30) % pCycle) / pCycle;
          let px = 0;
          if (pDist < 0.5) {
            px = n1X + (pDist / 0.5) * (n2X - n1X);
          } else {
            px = n2X + ((pDist - 0.5) / 0.5) * (n3X - n2X);
          }
          ctx.beginPath();
          ctx.arc(px, nodeY, 4, 0, Math.PI * 2);
          ctx.fill();
        }

        // Node 1: Input / State
        ctx.fillStyle = '#ffffff';
        ctx.strokeStyle = '#0284c7';
        ctx.lineWidth = 3;
        ctx.beginPath();
        ctx.arc(n1X, nodeY, 38, 0, Math.PI * 2);
        ctx.fill();
        ctx.stroke();

        ctx.fillStyle = '#0369a1';
        ctx.font = 'bold 11px sans-serif';
        ctx.textAlign = 'center';
        ctx.fillText("Stage 1", n1X, nodeY - 6);
        ctx.fillText("Foundation", n1X, nodeY + 12);

        // Node 2: Central Transformation / Concept Core
        const pulse = Math.sin(t * 3) * 4;
        ctx.fillStyle = '#0f766e';
        ctx.strokeStyle = '#14b8a6';
        ctx.lineWidth = 3 + pulse / 2;
        ctx.beginPath();
        ctx.arc(n2X, nodeY, 48 + pulse, 0, Math.PI * 2);
        ctx.fill();
        ctx.stroke();

        ctx.fillStyle = '#ffffff';
        ctx.font = 'bold 12px sans-serif';
        ctx.textAlign = 'center';
        ctx.fillText("Stage 2: Core", n2X, nodeY - 6);
        ctx.fillText(`${intensity}% Active`, n2X, nodeY + 12);

        // Node 3: Result / Output Principle
        ctx.fillStyle = '#ffffff';
        ctx.strokeStyle = '#16a34a';
        ctx.lineWidth = 3;
        ctx.beginPath();
        ctx.arc(n3X, nodeY, 38, 0, Math.PI * 2);
        ctx.fill();
        ctx.stroke();

        ctx.fillStyle = '#15803d';
        ctx.font = 'bold 11px sans-serif';
        ctx.textAlign = 'center';
        ctx.fillText("Stage 3", n3X, nodeY - 6);
        ctx.fillText("Equilibrium", n3X, nodeY + 12);

        // Top banner with user's topic
        ctx.fillStyle = '#0f172a';
        ctx.font = 'bold 13px sans-serif';
        ctx.textAlign = 'center';
        ctx.fillText(`Interactive Dynamic Visual: ${visual.title || "User Material"}`, width / 2, 28);
      }

      if (isPlaying) {
        animId = requestAnimationFrame(render);
      }
    };

    render();
    return () => cancelAnimationFrame(animId);
  }, [visual, params, isPlaying]);

  return (
    <div className="bg-white rounded-2xl border border-slate-200/80 shadow-sm overflow-hidden flex flex-col h-full">
      {/* Visual Header */}
      <div className="px-5 py-4 border-b border-slate-100 flex items-center justify-between bg-slate-50/50">
        <div>
          <div className="flex items-center gap-2">
            <span className="text-xs font-semibold px-2 py-0.5 rounded-full bg-brand-100 text-brand-800">
              {visual.subject}
            </span>
            <span className="text-xs text-slate-500">Visual Intelligence Engine</span>
          </div>
          <h3 className="font-bold text-slate-800 text-base mt-0.5">{visual.title}</h3>
        </div>

        <div className="flex items-center gap-2">
          <button
            onClick={() => setIsPlaying(!isPlaying)}
            className="p-2 rounded-lg bg-white border border-slate-200 text-slate-600 hover:text-brand-600 hover:border-brand-300 transition-colors shadow-sm"
            title={isPlaying ? "Pause" : "Play"}
          >
            {isPlaying ? <Pause className="w-4 h-4" /> : <Play className="w-4 h-4" />}
          </button>
          <button
            onClick={() => setParams(visual.defaultParams || {})}
            className="p-2 rounded-lg bg-white border border-slate-200 text-slate-600 hover:text-brand-600 transition-colors shadow-sm"
            title="Reset Parameters"
          >
            <RotateCcw className="w-4 h-4" />
          </button>
        </div>
      </div>

      {/* Canvas Area */}
      <div className="relative bg-slate-900/5 flex-1 min-h-[260px] flex items-center justify-center p-3">
        <canvas
          ref={canvasRef}
          width={540}
          height={280}
          className="w-full h-full max-h-[300px] rounded-xl bg-white shadow-inner border border-slate-200/60 object-contain"
        />

        {visual.formula && (
          <div className="absolute top-5 right-5 bg-white/95 backdrop-blur px-3 py-1.5 rounded-lg border border-slate-200 shadow-sm text-xs font-mono font-bold text-slate-700">
            {visual.formula}
          </div>
        )}
      </div>

      {/* Interactive Parameter Controls */}
      {visual.paramControls && visual.paramControls.length > 0 && (
        <div className="p-4 bg-slate-50/80 border-t border-slate-100">
          <div className="text-xs font-semibold text-slate-500 uppercase tracking-wider mb-2 flex items-center gap-1.5">
            <Info className="w-3.5 h-3.5 text-brand-600" />
            Interactive Parameters
          </div>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
            {visual.paramControls.map(ctrl => (
              <div key={ctrl.name} className="bg-white p-2.5 rounded-xl border border-slate-200 shadow-2xs">
                <div className="flex justify-between text-xs font-medium text-slate-700 mb-1">
                  <span>{ctrl.label}</span>
                  <span className="font-bold text-brand-700">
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
                  className="w-full accent-brand-600 cursor-pointer h-1.5 bg-slate-200 rounded-lg"
                />
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Step-by-Step Synchronized Walkthrough */}
      {visual.explanationSteps && visual.explanationSteps.length > 0 && (
        <div className="p-4 border-t border-slate-100 bg-white">
          <div className="text-xs font-semibold text-slate-500 uppercase tracking-wider mb-2">
            Step-by-step Visual Insight
          </div>
          <div className="space-y-1.5">
            {visual.explanationSteps.map(step => (
              <div
                key={step.step}
                onClick={() => setActiveStepState(step.step)}
                className={`p-2.5 rounded-xl text-xs transition-all cursor-pointer flex items-start gap-2.5 ${
                  activeStepState === step.step
                    ? 'bg-brand-50 border border-brand-200 text-brand-900 font-medium shadow-2xs'
                    : 'hover:bg-slate-50 text-slate-600 border border-transparent'
                }`}
              >
                <span className={`w-5 h-5 rounded-full flex items-center justify-center shrink-0 text-[11px] font-bold ${
                  activeStepState === step.step ? 'bg-brand-600 text-white' : 'bg-slate-200 text-slate-600'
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
        <div className="px-4 py-3 bg-slate-50 border-t border-slate-100 flex items-center justify-between text-xs">
          <span className="text-slate-500 font-medium">Curated Learning Videos:</span>
          <div className="flex items-center gap-2">
            {visual.educationalVideos.map((vid, idx) => (
              <a
                key={idx}
                href={vid.url}
                target="_blank"
                rel="noreferrer"
                className="inline-flex items-center gap-1 px-2.5 py-1 rounded-md bg-white border border-slate-200 hover:border-brand-400 hover:text-brand-700 transition-colors font-medium text-slate-700"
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
