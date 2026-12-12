import React, { useEffect, useMemo, useState } from 'react';
import { VisualConcept } from '../../types';
import { Play, Pause, SkipBack, SkipForward, RotateCcw, Code2, Gauge } from 'lucide-react';

interface AlgorithmVisualizerViewProps {
  visual: VisualConcept;
  onStepChange?: (stepIdx: number) => void;
}

interface AlgoFrame {
  array: number[];
  comparing: number[];
  swapped: number[];
  sorted: number[];
  discarded?: number[];
  mid?: number;
  pivot?: number;
  visitedNodes?: number[];
  frontierNodes?: number[];
  activeNode?: number;
  line: number;
  message: string;
}

function generateSortingFrames(algoKey: string, initial: number[]): AlgoFrame[] {
  const arr = [...initial];
  const n = arr.length;
  const frames: AlgoFrame[] = [
    { array: [...arr], comparing: [], swapped: [], sorted: [], line: 0, message: `Initial input array: [${arr.join(', ')}]` }
  ];

  if (algoKey === 'selection_sort') {
    const sorted: number[] = [];
    for (let i = 0; i < n - 1; i++) {
      let minIdx = i;
      frames.push({ array: [...arr], comparing: [i], swapped: [], sorted: [...sorted], line: 1, message: `Assume minimum at index ${i} (${arr[i]})` });
      for (let j = i + 1; j < n; j++) {
        frames.push({ array: [...arr], comparing: [minIdx, j], swapped: [], sorted: [...sorted], line: 3, message: `Compare A[${j}]=${arr[j]} with current min A[${minIdx}]=${arr[minIdx]}` });
        if (arr[j] < arr[minIdx]) minIdx = j;
      }
      if (minIdx !== i) {
        [arr[i], arr[minIdx]] = [arr[minIdx], arr[i]];
        frames.push({ array: [...arr], comparing: [], swapped: [i, minIdx], sorted: [...sorted], line: 4, message: `Swap minimum ${arr[i]} into sorted position ${i}` });
      }
      sorted.push(i);
    }
    sorted.push(n - 1);
    frames.push({ array: [...arr], comparing: [], swapped: [], sorted, line: 4, message: `Sorted complete: [${arr.join(', ')}]` });
    return frames;
  }

  if (algoKey === 'insertion_sort') {
    const sorted: number[] = [0];
    for (let i = 1; i < n; i++) {
      const key = arr[i];
      let j = i - 1;
      frames.push({ array: [...arr], comparing: [i], swapped: [], sorted: [...sorted], line: 1, message: `Pick key = A[${i}] (${key})` });
      while (j >= 0 && arr[j] > key) {
        frames.push({ array: [...arr], comparing: [j, j + 1], swapped: [], sorted: [...sorted], line: 2, message: `A[${j}]=${arr[j]} > ${key}, shift right` });
        arr[j + 1] = arr[j];
        arr[j] = key;
        frames.push({ array: [...arr], comparing: [], swapped: [j, j + 1], sorted: [...sorted], line: 3, message: `Moved ${arr[j + 1]} to index ${j + 1}` });
        j--;
      }
      arr[j + 1] = key;
      sorted.push(i);
      frames.push({ array: [...arr], comparing: [], swapped: [], sorted: [...sorted], line: 4, message: `Inserted key ${key} at index ${j + 1}` });
    }
    frames.push({ array: [...arr], comparing: [], swapped: [], sorted: Array.from({ length: n }, (_, k) => k), line: 4, message: `Sorted complete: [${arr.join(', ')}]` });
    return frames;
  }

  if (algoKey === 'quick_sort') {
    const sortedSet = new Set<number>();
    const qs = (low: number, high: number) => {
      if (low < high) {
        const pivot = arr[high];
        frames.push({ array: [...arr], comparing: [], swapped: [], sorted: [...sortedSet], pivot: high, line: 2, message: `Partition [${low}..${high}] around pivot ${pivot}` });
        let i = low - 1;
        for (let j = low; j < high; j++) {
          frames.push({ array: [...arr], comparing: [j, high], swapped: [], sorted: [...sortedSet], pivot: high, line: 2, message: `Compare A[${j}]=${arr[j]} <= pivot ${pivot}` });
          if (arr[j] <= pivot) {
            i++;
            if (i !== j) {
              [arr[i], arr[j]] = [arr[j], arr[i]];
              frames.push({ array: [...arr], comparing: [], swapped: [i, j], sorted: [...sortedSet], pivot: high, line: 2, message: `Swap A[${i}] and A[${j}]` });
            }
          }
        }
        [arr[i + 1], arr[high]] = [arr[high], arr[i + 1]];
        const p = i + 1;
        sortedSet.add(p);
        frames.push({ array: [...arr], comparing: [], swapped: [p, high], sorted: [...sortedSet], pivot: p, line: 2, message: `Pivot ${pivot} placed at final index ${p}` });
        qs(low, p - 1);
        qs(p + 1, high);
      } else if (low === high) {
        sortedSet.add(low);
      }
    };
    qs(0, n - 1);
    frames.push({ array: [...arr], comparing: [], swapped: [], sorted: Array.from({ length: n }, (_, k) => k), line: 4, message: `Quick Sort complete: [${arr.join(', ')}]` });
    return frames;
  }

  if (algoKey === 'merge_sort') {
    const ms = (l: number, r: number) => {
      if (l >= r) return;
      const mid = Math.floor((l + r) / 2);
      frames.push({ array: [...arr], comparing: [l, r], swapped: [], sorted: [], mid, line: 2, message: `Divide subarray [${l}..${r}] at mid=${mid}` });
      ms(l, mid);
      ms(mid + 1, r);
      const left = arr.slice(l, mid + 1);
      const right = arr.slice(mid + 1, r + 1);
      let i = 0, j = 0, k = l;
      while (i < left.length && j < right.length) {
        if (left[i] <= right[j]) arr[k++] = left[i++];
        else arr[k++] = right[j++];
      }
      while (i < left.length) arr[k++] = left[i++];
      while (j < right.length) arr[k++] = right[j++];
      const mergedIdxs = Array.from({ length: r - l + 1 }, (_, idx) => l + idx);
      frames.push({ array: [...arr], comparing: [], swapped: mergedIdxs, sorted: [], line: 5, message: `Merged [${l}..${r}] -> [${arr.slice(l, r + 1).join(', ')}]` });
    };
    ms(0, n - 1);
    frames.push({ array: [...arr], comparing: [], swapped: [], sorted: Array.from({ length: n }, (_, k) => k), line: 5, message: `Merge Sort complete: [${arr.join(', ')}]` });
    return frames;
  }

  // Default: Bubble Sort
  const sorted: number[] = [];
  for (let i = 0; i < n - 1; i++) {
    let swappedAny = false;
    for (let j = 0; j < n - i - 1; j++) {
      frames.push({ array: [...arr], comparing: [j, j + 1], swapped: [], sorted: [...sorted], line: 3, message: `Compare A[${j}]=${arr[j]} and A[${j + 1}]=${arr[j + 1]}` });
      if (arr[j] > arr[j + 1]) {
        [arr[j], arr[j + 1]] = [arr[j + 1], arr[j]];
        swappedAny = true;
        frames.push({ array: [...arr], comparing: [], swapped: [j, j + 1], sorted: [...sorted], line: 4, message: `Swap ${arr[j + 1]} and ${arr[j]}` });
      }
    }
    sorted.push(n - 1 - i);
    if (!swappedAny) {
      frames.push({ array: [...arr], comparing: [], swapped: [], sorted: Array.from({ length: n }, (_, k) => k), line: 5, message: `No swaps in pass ${i + 1} — early exit! Sorted: [${arr.join(', ')}]` });
      return frames;
    }
  }
  frames.push({ array: [...arr], comparing: [], swapped: [], sorted: Array.from({ length: n }, (_, k) => k), line: 5, message: `Bubble Sort complete: [${arr.join(', ')}]` });
  return frames;
}

function generateSearchFrames(algoKey: string, initial: number[], target: number): AlgoFrame[] {
  const arr = algoKey === 'binary_search' ? [...initial].sort((a, b) => a - b) : [...initial];
  const frames: AlgoFrame[] = [
    { array: arr, comparing: [], swapped: [], sorted: [], discarded: [], line: 0, message: `Searching for target = ${target} in [${arr.join(', ')}]` }
  ];

  if (algoKey === 'linear_search') {
    for (let i = 0; i < arr.length; i++) {
      frames.push({ array: arr, comparing: [i], swapped: [], sorted: [], line: 1, message: `Check index ${i}: is A[${i}]=${arr[i]} == ${target}?` });
      if (arr[i] === target) {
        frames.push({ array: arr, comparing: [], swapped: [], sorted: [i], line: 2, message: `Found target ${target} at index ${i}!` });
        return frames;
      }
    }
    frames.push({ array: arr, comparing: [], swapped: [], sorted: [], line: 3, message: `Target ${target} not found (returns -1).` });
    return frames;
  }

  // Binary Search
  let low = 0;
  let high = arr.length - 1;
  const discarded = new Set<number>();
  while (low <= high) {
    const mid = Math.floor((low + high) / 2);
    frames.push({ array: arr, comparing: [low, high], swapped: [], sorted: [], discarded: [...discarded], mid, line: 2, message: `low=${low}, high=${high} -> mid=${mid} (A[mid]=${arr[mid]})` });
    if (arr[mid] === target) {
      frames.push({ array: arr, comparing: [], swapped: [], sorted: [mid], discarded: [...discarded], mid, line: 3, message: `Match! A[${mid}] == ${target}. Found in O(log n) steps.` });
      return frames;
    } else if (arr[mid] < target) {
      for (let k = low; k <= mid; k++) discarded.add(k);
      low = mid + 1;
      frames.push({ array: arr, comparing: [], swapped: [], sorted: [], discarded: [...discarded], line: 4, message: `${arr[mid]} < ${target}: discard left half, move low = ${low}` });
    } else {
      for (let k = mid; k <= high; k++) discarded.add(k);
      high = mid - 1;
      frames.push({ array: arr, comparing: [], swapped: [], sorted: [], discarded: [...discarded], line: 5, message: `${arr[mid]} > ${target}: discard right half, move high = ${high}` });
    }
  }
  frames.push({ array: arr, comparing: [], swapped: [], sorted: [], discarded: [...discarded], line: 5, message: `low > high: Target ${target} is not in the array.` });
  return frames;
}

function generateGraphFrames(algoKey: string): AlgoFrame[] {
  // 6 nodes (0..5 labeled A..F), adjacency list
  const adj: number[][] = [[1, 2], [0, 3, 4], [0, 5], [1], [1, 5], [2, 4]];
  const labels = ['A', 'B', 'C', 'D', 'E', 'F'];
  const frames: AlgoFrame[] = [
    { array: [0, 1, 2, 3, 4, 5], comparing: [], swapped: [], sorted: [], visitedNodes: [], frontierNodes: [0], line: 0, message: `Start traversal from node A` }
  ];

  if (algoKey === 'dfs') {
    const visited = new Set<number>();
    const dfs = (u: number) => {
      visited.add(u);
      frames.push({ array: [0, 1, 2, 3, 4, 5], comparing: [], swapped: [], sorted: [], visitedNodes: [...visited], activeNode: u, line: 1, message: `Visit node ${labels[u]} (push onto recursion stack)` });
      for (const v of adj[u]) {
        if (!visited.has(v)) {
          frames.push({ array: [0, 1, 2, 3, 4, 5], comparing: [], swapped: [], sorted: [], visitedNodes: [...visited], frontierNodes: [v], activeNode: u, line: 3, message: `Explore unvisited neighbor ${labels[v]} from ${labels[u]}` });
          dfs(v);
        }
      }
    };
    dfs(0);
    frames.push({ array: [0, 1, 2, 3, 4, 5], comparing: [], swapped: [], sorted: [], visitedNodes: [...visited], line: 3, message: `DFS traversal complete: ${[...visited].map((i) => labels[i]).join(' → ')}` });
    return frames;
  }

  // BFS
  const visited = new Set<number>([0]);
  const q: number[] = [0];
  const order: number[] = [];
  while (q.length > 0) {
    const u = q.shift()!;
    order.push(u);
    frames.push({ array: [0, 1, 2, 3, 4, 5], comparing: [], swapped: [], sorted: [], visitedNodes: [...order], frontierNodes: [...q], activeNode: u, line: 2, message: `Dequeue ${labels[u]}; Queue: [${q.map((i) => labels[i]).join(', ')}]` });
    for (const v of adj[u]) {
      if (!visited.has(v)) {
        visited.add(v);
        q.push(v);
        frames.push({ array: [0, 1, 2, 3, 4, 5], comparing: [], swapped: [], sorted: [], visitedNodes: [...order], frontierNodes: [...q], activeNode: u, line: 4, message: `Enqueue unvisited neighbor ${labels[v]} -> Queue: [${q.map((i) => labels[i]).join(', ')}]` });
      }
    }
  }
  frames.push({ array: [0, 1, 2, 3, 4, 5], comparing: [], swapped: [], sorted: [], visitedNodes: order, line: 4, message: `BFS level-order complete: ${order.map((i) => labels[i]).join(' → ')}` });
  return frames;
}

export const AlgorithmVisualizerView: React.FC<AlgorithmVisualizerViewProps> = ({ visual, onStepChange }) => {
  const meta = visual.algorithmMeta!;
  const algoKey = meta.algorithmKey || 'bubble_sort';
  const [inputText, setInputText] = useState(meta.defaultInput.join(', '));
  const [targetVal, setTargetVal] = useState<number>(meta.defaultTarget ?? 25);
  const [parsedInput, setParsedInput] = useState<number[]>(meta.defaultInput);
  const [frameIdx, setFrameIdx] = useState(0);
  const [isPlaying, setIsPlaying] = useState(false);
  const [speed, setSpeed] = useState(1);

  useEffect(() => {
    setInputText(meta.defaultInput.join(', '));
    setParsedInput(meta.defaultInput);
    setTargetVal(meta.defaultTarget ?? 25);
    setFrameIdx(0);
    setIsPlaying(false);
  }, [algoKey]);

  const frames = useMemo(() => {
    if (algoKey === 'binary_search' || algoKey === 'linear_search') {
      return generateSearchFrames(algoKey, parsedInput, targetVal);
    }
    if (algoKey === 'bfs' || algoKey === 'dfs') {
      return generateGraphFrames(algoKey);
    }
    if (algoKey === 'stack_queue') {
      const f: AlgoFrame[] = [];
      for (let i = 1; i <= parsedInput.length; i++) {
        f.push({ array: parsedInput.slice(0, i), comparing: [], swapped: [i - 1], sorted: [], line: 0, message: `Push / Enqueue ${parsedInput[i - 1]} -> [${parsedInput.slice(0, i).join(', ')}]` });
      }
      f.push({ array: parsedInput.slice(0, -1), comparing: [], swapped: [], sorted: [parsedInput.length - 2], line: 1, message: `Stack.pop() removes ${parsedInput[parsedInput.length - 1]} (LIFO)` });
      f.push({ array: parsedInput.slice(1), comparing: [], swapped: [], sorted: [0], line: 3, message: `Queue.dequeue() removes ${parsedInput[0]} (FIFO)` });
      return f;
    }
    return generateSortingFrames(algoKey, parsedInput);
  }, [algoKey, parsedInput, targetVal]);

  const currentFrame = frames[Math.min(frameIdx, frames.length - 1)] || frames[0];

  useEffect(() => {
    if (!isPlaying) return;
    const reduced = typeof window !== 'undefined' && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    const delay = (reduced ? 1200 : 750) / speed;
    const timer = window.setInterval(() => {
      setFrameIdx((prev) => {
        if (prev >= frames.length - 1) {
          setIsPlaying(false);
          return prev;
        }
        return prev + 1;
      });
    }, delay);
    return () => window.clearInterval(timer);
  }, [isPlaying, speed, frames.length]);

  useEffect(() => {
    if (onStepChange && visual.explanationSteps.length > 0) {
      const ratio = frameIdx / Math.max(1, frames.length - 1);
      const mapped = Math.min(visual.explanationSteps.length - 1, Math.floor(ratio * visual.explanationSteps.length));
      onStepChange(mapped);
    }
  }, [frameIdx, frames.length]);

  const applyInput = () => {
    const nums = inputText
      .split(',')
      .map((s) => parseInt(s.trim(), 10))
      .filter((n) => !Number.isNaN(n))
      .slice(0, 12);
    if (nums.length >= 2) {
      setParsedInput(nums);
      setFrameIdx(0);
      setIsPlaying(false);
    }
  };

  const maxVal = Math.max(...currentFrame.array.map((v) => Math.abs(v)), 10);
  const isGraph = algoKey === 'bfs' || algoKey === 'dfs';
  const graphCoords = [
    { x: 200, y: 36, label: 'A' },
    { x: 105, y: 105, label: 'B' },
    { x: 295, y: 105, label: 'C' },
    { x: 55, y: 185, label: 'D' },
    { x: 155, y: 185, label: 'E' },
    { x: 295, y: 185, label: 'F' }
  ];
  const graphEdges: [number, number][] = [[0, 1], [0, 2], [1, 3], [1, 4], [2, 5], [4, 5]];

  return (
    <div className="space-y-3">
      {/* Editable Input Bar */}
      {!isGraph && (
        <div className="bg-slate-50 border border-slate-200 rounded-2xl p-3 flex flex-wrap items-center gap-2">
          <div className="flex-1 min-w-[160px]">
            <label className="block text-[10px] font-bold uppercase text-slate-500 mb-1">Input Array</label>
            <input
              type="text"
              value={inputText}
              onChange={(e) => setInputText(e.target.value)}
              className="w-full px-2.5 py-1.5 text-xs font-mono bg-white border border-slate-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-indigo-500"
            />
          </div>
          {(algoKey === 'binary_search' || algoKey === 'linear_search') && (
            <div className="w-20">
              <label className="block text-[10px] font-bold uppercase text-slate-500 mb-1">Target</label>
              <input
                type="number"
                value={targetVal}
                onChange={(e) => { setTargetVal(Number(e.target.value)); setFrameIdx(0); setIsPlaying(false); }}
                className="w-full px-2 py-1.5 text-xs font-mono bg-white border border-slate-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-indigo-500"
              />
            </div>
          )}
          <button
            type="button"
            onClick={applyInput}
            className="mt-4 px-3 py-1.5 rounded-lg bg-indigo-600 text-white text-xs font-bold hover:bg-indigo-700 transition"
          >
            Apply
          </button>
        </div>
      )}

      {/* Visualization Canvas */}
      <div className="bg-white rounded-2xl border border-slate-200 p-4 shadow-sm">
        {isGraph ? (
          <svg viewBox="0 0 400 225" className="w-full h-auto bg-slate-50/70 rounded-xl">
            {graphEdges.map(([u, v], idx) => (
              <line
                key={idx}
                x1={graphCoords[u].x}
                y1={graphCoords[u].y}
                x2={graphCoords[v].x}
                y2={graphCoords[v].y}
                stroke="#cbd5e1"
                strokeWidth="2.5"
              />
            ))}
            {graphCoords.map((node, idx) => {
              const isActive = currentFrame.activeNode === idx;
              const isVisited = currentFrame.visitedNodes?.includes(idx);
              const isFrontier = currentFrame.frontierNodes?.includes(idx);
              const fill = isActive ? '#f59e0b' : isVisited ? '#10b981' : isFrontier ? '#6366f1' : '#e2e8f0';
              const textFill = isActive || isVisited || isFrontier ? '#ffffff' : '#334155';
              return (
                <g key={idx}>
                  <circle cx={node.x} cy={node.y} r="22" fill={fill} stroke="#ffffff" strokeWidth="2.5" />
                  <text x={node.x} y={node.y + 5} textAnchor="middle" className="text-sm font-extrabold" fill={textFill}>
                    {node.label}
                  </text>
                </g>
              );
            })}
          </svg>
        ) : (
          <div className="flex items-end justify-center gap-1.5 h-44 pt-4 px-2 bg-slate-50/70 rounded-xl border border-slate-100">
            {currentFrame.array.map((val, idx) => {
              const isComparing = currentFrame.comparing.includes(idx);
              const isSwapped = currentFrame.swapped.includes(idx);
              const isSorted = currentFrame.sorted.includes(idx);
              const isMid = currentFrame.mid === idx;
              const isPivot = currentFrame.pivot === idx;
              const isDiscarded = currentFrame.discarded?.includes(idx);

              let barColor = 'bg-indigo-500';
              if (isSorted) barColor = 'bg-emerald-500';
              else if (isSwapped) barColor = 'bg-rose-500';
              else if (isMid || isPivot) barColor = 'bg-violet-600';
              else if (isComparing) barColor = 'bg-amber-500';
              else if (isDiscarded) barColor = 'bg-slate-300 opacity-45';

              const pct = Math.max(16, Math.round((Math.abs(val) / maxVal) * 100));
              return (
                <div key={idx} className="flex flex-col items-center flex-1 max-w-[44px]">
                  <span className="text-[11px] font-bold text-slate-700 mb-1">{val}</span>
                  <div
                    className={`w-full rounded-t-lg transition-all duration-200 ${barColor}`}
                    style={{ height: `${pct}px` }}
                  />
                  <span className="text-[9px] font-mono text-slate-400 mt-1">{idx}</span>
                </div>
              );
            })}
          </div>
        )}

        {/* Current Operation Banner */}
        <div className="mt-3 px-3 py-2 rounded-xl bg-indigo-50 border border-indigo-200 text-xs font-semibold text-indigo-900">
          Step {frameIdx + 1}/{frames.length}: {currentFrame.message}
        </div>

        {/* Playback Controls */}
        <div className="mt-3 flex flex-wrap items-center justify-between gap-2">
          <div className="flex items-center gap-1.5">
            <button
              type="button"
              onClick={() => { setIsPlaying(false); setFrameIdx((f) => Math.max(0, f - 1)); }}
              disabled={frameIdx === 0}
              className="p-2 rounded-lg border border-slate-200 bg-white hover:bg-slate-50 disabled:opacity-40"
              title="Step Backward"
            >
              <SkipBack className="w-3.5 h-3.5 text-slate-700" />
            </button>
            <button
              type="button"
              onClick={() => {
                if (frameIdx >= frames.length - 1) setFrameIdx(0);
                setIsPlaying((p) => !p);
              }}
              className="px-3.5 py-2 rounded-lg bg-indigo-600 hover:bg-indigo-700 text-white text-xs font-bold flex items-center gap-1.5"
            >
              {isPlaying ? <Pause className="w-3.5 h-3.5" /> : <Play className="w-3.5 h-3.5" />}
              {isPlaying ? 'Pause' : frameIdx >= frames.length - 1 ? 'Replay' : 'Play'}
            </button>
            <button
              type="button"
              onClick={() => { setIsPlaying(false); setFrameIdx((f) => Math.min(frames.length - 1, f + 1)); }}
              disabled={frameIdx >= frames.length - 1}
              className="p-2 rounded-lg border border-slate-200 bg-white hover:bg-slate-50 disabled:opacity-40"
              title="Step Forward"
            >
              <SkipForward className="w-3.5 h-3.5 text-slate-700" />
            </button>
            <button
              type="button"
              onClick={() => { setIsPlaying(false); setFrameIdx(0); }}
              className="p-2 rounded-lg border border-slate-200 bg-white hover:bg-slate-50"
              title="Reset"
            >
              <RotateCcw className="w-3.5 h-3.5 text-slate-700" />
            </button>
          </div>

          <div className="flex items-center gap-1.5 text-xs">
            <Gauge className="w-3.5 h-3.5 text-slate-500" />
            {[0.5, 1, 1.5, 2].map((sp) => (
              <button
                key={sp}
                type="button"
                onClick={() => setSpeed(sp)}
                className={`px-2 py-1 rounded-md font-bold text-[11px] ${
                  speed === sp ? 'bg-slate-900 text-white' : 'bg-slate-100 text-slate-600 hover:bg-slate-200'
                }`}
              >
                {sp}x
              </button>
            ))}
          </div>
        </div>
      </div>

      {/* Pseudocode & Complexity */}
      <div className="grid grid-cols-1 gap-3">
        <div className="bg-slate-900 text-slate-100 rounded-2xl p-3.5 font-mono text-[11px]">
          <div className="flex items-center gap-1.5 text-indigo-300 font-bold mb-2 text-[10px] uppercase tracking-wider">
            <Code2 className="w-3.5 h-3.5" /> Pseudocode Trace
          </div>
          {meta.pseudocode.map((line, i) => (
            <div
              key={i}
              className={`px-2 py-0.5 rounded ${
                currentFrame.line === i ? 'bg-indigo-600/80 text-white font-bold' : 'text-slate-300'
              }`}
            >
              {line}
            </div>
          ))}
        </div>

        <div className="grid grid-cols-4 gap-2 text-center">
          <div className="bg-emerald-50 border border-emerald-200 rounded-xl p-2">
            <div className="text-[10px] font-bold text-emerald-700 uppercase">Best</div>
            <div className="text-xs font-extrabold text-emerald-950 font-mono">{meta.complexity.best}</div>
          </div>
          <div className="bg-blue-50 border border-blue-200 rounded-xl p-2">
            <div className="text-[10px] font-bold text-blue-700 uppercase">Average</div>
            <div className="text-xs font-extrabold text-blue-950 font-mono">{meta.complexity.average}</div>
          </div>
          <div className="bg-rose-50 border border-rose-200 rounded-xl p-2">
            <div className="text-[10px] font-bold text-rose-700 uppercase">Worst</div>
            <div className="text-xs font-extrabold text-rose-950 font-mono">{meta.complexity.worst}</div>
          </div>
          <div className="bg-violet-50 border border-violet-200 rounded-xl p-2">
            <div className="text-[10px] font-bold text-violet-700 uppercase">Space</div>
            <div className="text-xs font-extrabold text-violet-950 font-mono">{meta.complexity.space}</div>
          </div>
        </div>
      </div>
    </div>
  );
};
