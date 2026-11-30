import React, { useState } from 'react';
import {
  StudentProfile,
  AnalyticsSummary,
  RevisionRecommendation
} from '../../types';
import {
  Sparkles,
  BookOpen,
  Upload,
  ArrowRight,
  Search,
  FolderArchive,
  Layers,
  Clock,
  CheckCircle2,
  BrainCircuit,
  Lightbulb,
  FileText
} from 'lucide-react';

interface DashboardViewProps {
  profile: StudentProfile;
  analytics: AnalyticsSummary | null;
  revisionRecommendations: RevisionRecommendation[];
  onOpenWorkspace: (topic: string, subject?: string) => void;
  onOpenUpload: () => void;
  onOpenAssessments: (topic: string) => void;
  onOpenTeachBack: (topic: string) => void;
}

export const DashboardView: React.FC<DashboardViewProps> = ({
  profile,
  analytics,
  revisionRecommendations,
  onOpenWorkspace,
  onOpenUpload,
  onOpenAssessments,
  onOpenTeachBack
}) => {
  const [customTopic, setCustomTopic] = useState<string>('');
  const [customSubject, setCustomSubject] = useState<string>('General');

  const handleStartCustomTopic = (e: React.FormEvent) => {
    e.preventDefault();
    if (!customTopic.trim()) return;
    onOpenWorkspace(customTopic.trim(), customSubject);
  };

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 py-8 space-y-8 animate-in fade-in duration-300">
      {/* Hero Welcome & Prompt */}
      <div className="relative overflow-hidden rounded-3xl bg-gradient-to-br from-teal-800 via-teal-700 to-indigo-900 text-white p-6 sm:p-10 shadow-xl border border-teal-600/30">
        <div className="relative z-10 max-w-3xl">
          <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-white/15 backdrop-blur text-white text-xs font-bold uppercase tracking-wider mb-4 border border-white/20">
            <Sparkles className="w-3.5 h-3.5 text-amber-300 animate-spin" />
            <span>LEARN WITHOUT FEAR</span>
          </div>

          <h1 className="text-3xl sm:text-5xl font-black tracking-tight leading-tight">
            Hi, {profile.name}! 🌟
          </h1>

          <p className="mt-2 text-base sm:text-lg text-teal-100 font-medium">
            "Your language. Your pace. Your understanding." Upload any material or type any topic you want to understand.
          </p>

          {/* Simple Search & Topic Input */}
          <form onSubmit={handleStartCustomTopic} className="mt-8">
            <div className="bg-white/95 backdrop-blur p-2 rounded-2xl shadow-xl flex flex-col sm:flex-row items-center gap-2 border border-white/40">
              <div className="flex items-center gap-2.5 px-3 flex-1 w-full text-slate-800">
                <Search className="w-5 h-5 text-brand-600 shrink-0" />
                <input
                  type="text"
                  value={customTopic}
                  onChange={(e) => setCustomTopic(e.target.value)}
                  placeholder="Enter ANY topic, chapter or question (e.g. Electric Circuits, Trigonometry, Sorting)..."
                  className="w-full py-2 bg-transparent text-sm sm:text-base font-semibold text-slate-900 placeholder:text-slate-400 outline-none"
                />
              </div>

              <div className="flex items-center gap-2 w-full sm:w-auto">
                <select
                  value={customSubject}
                  onChange={(e) => setCustomSubject(e.target.value)}
                  className="bg-slate-100 px-3 py-2.5 rounded-xl text-xs font-bold text-slate-700 outline-none border border-slate-200"
                >
                  <option value="Physics">Physics</option>
                  <option value="Mathematics">Mathematics</option>
                  <option value="Chemistry">Chemistry</option>
                  <option value="Computer Science">Computer Science</option>
                  <option value="General">General</option>
                </select>

                <button
                  type="submit"
                  disabled={!customTopic.trim()}
                  className="px-6 py-2.5 rounded-xl bg-gradient-to-r from-brand-600 to-teal-700 hover:from-brand-700 hover:to-teal-800 disabled:opacity-50 text-white font-extrabold text-xs sm:text-sm shadow-md transition-all flex items-center justify-center gap-2 shrink-0"
                >
                  <span>Learn Now</span>
                  <ArrowRight className="w-4 h-4" />
                </button>
              </div>
            </div>
          </form>
        </div>

        {/* Ambient background glow */}
        <div className="absolute right-0 top-0 -translate-y-12 translate-x-12 w-96 h-96 rounded-full bg-teal-400/20 blur-3xl pointer-events-none" />
      </div>

      {/* Two Essential Next Steps: 1. Upload Material (Primary) | 2. Open Workspace */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {/* Step 1: Upload Material First */}
        <div
          onClick={onOpenUpload}
          className="group relative overflow-hidden bg-white hover:bg-gradient-to-br hover:from-white hover:to-teal-50/40 rounded-3xl p-7 border-2 border-slate-200 hover:border-brand-500 shadow-sm hover:shadow-xl transition-all cursor-pointer flex flex-col justify-between"
        >
          <div>
            <div className="w-12 h-12 rounded-2xl bg-brand-100 text-brand-700 flex items-center justify-center font-bold mb-4 group-hover:scale-110 transition-transform shadow-xs">
              <Upload className="w-6 h-6 text-brand-600" />
            </div>

            <div className="inline-block text-[11px] font-extrabold uppercase tracking-wider text-brand-700 bg-brand-50 px-2.5 py-0.5 rounded-full mb-2">
              Recommended First Step
            </div>

            <h3 className="text-xl font-black text-slate-900 group-hover:text-brand-700 transition-colors">
              Upload Your Study Material
            </h3>

            <p className="text-xs sm:text-sm text-slate-600 mt-2 leading-relaxed">
              Upload any textbook PDF, handwritten notes, or textbook photo. Our Document Engine extracts chapters, headings, and equations, grounding explanations directly in your syllabus.
            </p>
          </div>

          <div className="mt-6 pt-4 border-t border-slate-100 flex items-center justify-between text-xs font-extrabold text-brand-700">
            <span>Browse Library & Upload &rarr;</span>
            <FolderArchive className="w-4 h-4 group-hover:translate-x-1 transition-transform" />
          </div>
        </div>

        {/* Step 2: AI Learning Workspace */}
        <div
          onClick={() => onOpenWorkspace(customTopic || "Newton's Second Law of Motion", customSubject)}
          className="group relative overflow-hidden bg-white hover:bg-gradient-to-br hover:from-white hover:to-indigo-50/40 rounded-3xl p-7 border-2 border-slate-200 hover:border-indigo-500 shadow-sm hover:shadow-xl transition-all cursor-pointer flex flex-col justify-between"
        >
          <div>
            <div className="w-12 h-12 rounded-2xl bg-indigo-100 text-indigo-700 flex items-center justify-center font-bold mb-4 group-hover:scale-110 transition-transform shadow-xs">
              <BookOpen className="w-6 h-6 text-indigo-600" />
            </div>

            <div className="inline-block text-[11px] font-extrabold uppercase tracking-wider text-indigo-700 bg-indigo-50 px-2.5 py-0.5 rounded-full mb-2">
              Split-Screen Learning
            </div>

            <h3 className="text-xl font-black text-slate-900 group-hover:text-indigo-700 transition-colors">
              AI Learning Workspace
            </h3>

            <p className="text-xs sm:text-sm text-slate-600 mt-2 leading-relaxed">
              Explore concepts with AI teaching on the left (voice interaction, simple/detailed/exam modes) and interactive visual diagrams and simulations on the right.
            </p>
          </div>

          <div className="mt-6 pt-4 border-t border-slate-100 flex items-center justify-between text-xs font-extrabold text-indigo-700">
            <span>Open Split-Screen Workspace &rarr;</span>
            <ArrowRight className="w-4 h-4 group-hover:translate-x-1 transition-transform" />
          </div>
        </div>
      </div>

      {/* Revision Recommendations & Mastery Overview */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Personal Revision Coach */}
        <div className="lg:col-span-2 bg-white rounded-3xl p-6 sm:p-7 border border-slate-200/90 shadow-sm space-y-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-3">
              <div className="w-9 h-9 rounded-xl bg-purple-100 text-purple-700 flex items-center justify-center font-bold shadow-2xs">
                <Clock className="w-5 h-5 text-purple-700" />
              </div>
              <div>
                <h2 className="font-black text-slate-900 text-base">Personal Revision Coach</h2>
                <p className="text-xs text-slate-500">Spaced-repetition alerts to cement your memory</p>
              </div>
            </div>
            <span className="text-[10px] font-bold px-2.5 py-1 rounded-full bg-purple-50 text-purple-700 border border-purple-200 uppercase">
              Encouraging
            </span>
          </div>

          <div className="space-y-3">
            {revisionRecommendations.map(rev => (
              <div
                key={rev.id}
                className="p-4 rounded-2xl bg-slate-50/80 border border-slate-200/80 hover:border-purple-300 transition-all flex flex-col sm:flex-row sm:items-center justify-between gap-3"
              >
                <div className="space-y-1">
                  <div className="flex items-center gap-2">
                    <span className="text-xs font-extrabold text-slate-900">{rev.topic}</span>
                    <span className="text-[10px] font-bold px-2 py-0.5 rounded-md bg-amber-100 text-amber-900">
                      {rev.subject}
                    </span>
                  </div>
                  <p className="text-xs text-slate-600 leading-relaxed">
                    {rev.encouragingMessage}
                  </p>
                </div>

                <button
                  onClick={() => onOpenWorkspace(rev.topic, rev.subject)}
                  className="shrink-0 px-4 py-2 rounded-xl bg-white border border-slate-200 hover:border-purple-400 text-xs font-bold text-purple-700 shadow-2xs hover:bg-purple-50 transition-colors flex items-center gap-1.5 self-start sm:self-auto"
                >
                  <span>Revise Now</span>
                  <ArrowRight className="w-3.5 h-3.5" />
                </button>
              </div>
            ))}
          </div>
        </div>

        {/* Concept Mastery Summary */}
        <div className="bg-white rounded-3xl p-6 sm:p-7 border border-slate-200/90 shadow-sm flex flex-col justify-between">
          <div>
            <div className="flex items-center gap-3 mb-4">
              <div className="w-9 h-9 rounded-xl bg-teal-100 text-teal-700 flex items-center justify-center font-bold shadow-2xs">
                <CheckCircle2 className="w-5 h-5 text-teal-700" />
              </div>
              <div>
                <h2 className="font-black text-slate-900 text-base">Progress & Mastery</h2>
                <p className="text-xs text-slate-500">Continuous holistic evaluation</p>
              </div>
            </div>

            <div className="space-y-3">
              {analytics?.conceptMastery.slice(0, 3).map((item, idx) => (
                <div key={idx} className="space-y-1">
                  <div className="flex justify-between text-xs font-semibold text-slate-700">
                    <span className="truncate max-w-[170px]">{item.topic}</span>
                    <span className="text-teal-700 font-bold">{item.score}%</span>
                  </div>
                  <div className="w-full bg-slate-100 rounded-full h-2 overflow-hidden">
                    <div
                      className="bg-gradient-to-r from-teal-500 to-indigo-600 h-2 rounded-full transition-all duration-500"
                      style={{ width: `${Math.min(100, item.score)}%` }}
                    />
                  </div>
                </div>
              ))}
            </div>
          </div>

          <div className="mt-6 pt-4 border-t border-slate-100 grid grid-cols-2 gap-2 text-center">
            <div className="bg-slate-50 p-2.5 rounded-2xl border border-slate-100">
              <div className="text-xl font-black text-slate-900">
                {analytics?.distinctTopics || 1}
              </div>
              <div className="text-[10px] font-bold text-slate-400 uppercase">Topics</div>
            </div>
            <div className="bg-slate-50 p-2.5 rounded-2xl border border-slate-100">
              <div className="text-xl font-black text-teal-700">
                {analytics?.totalLessons || 2}
              </div>
              <div className="text-[10px] font-bold text-slate-400 uppercase">Lessons</div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};
