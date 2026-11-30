import React from 'react';
import {
  Sparkles,
  Split,
  Mic,
  BookOpen,
  Award,
  Languages,
  CheckCircle2,
  ArrowRight,
  ShieldCheck,
  BrainCircuit,
  Eye,
  Target,
  FileUp
} from 'lucide-react';
import { AcademicLevel } from '../../types';

interface LandingPageProps {
  onStartLearning: () => void;
  onSelectTrack: (track: AcademicLevel) => void;
  onUploadFirst: () => void;
}

export const LandingPage: React.FC<LandingPageProps> = ({ onStartLearning, onSelectTrack, onUploadFirst }) => {
  return (
    <div className="min-h-screen bg-gradient-to-b from-white via-slate-50 to-teal-50/20 animate-in fade-in duration-300">
      {/* Hero Section */}
      <section className="relative overflow-hidden pt-12 pb-16 px-4 sm:px-6 max-w-7xl mx-auto text-center">
        {/* Badge */}
        <div className="inline-flex items-center gap-2 px-4 py-1.5 rounded-full bg-gradient-to-r from-teal-50 to-brand-50 border border-teal-200 text-teal-900 text-xs font-black tracking-wide uppercase shadow-2xs mb-6">
          <Sparkles className="w-4 h-4 text-brand-600 animate-spin" />
          <span>Multilingual • Voice-First • Visual AI Personal Learning Platform</span>
        </div>

        {/* Central Tagline */}
        <h1 className="text-4xl sm:text-6xl lg:text-7xl font-black tracking-tight text-slate-900 max-w-5xl mx-auto leading-tight sm:leading-none">
          LEARN WITHOUT <span className="text-transparent bg-clip-text bg-gradient-to-r from-brand-600 via-teal-600 to-indigo-600">FEAR.</span>
        </h1>

        {/* Supporting Tagline */}
        <p className="mt-5 text-xl sm:text-3xl font-extrabold text-slate-700">
          "Your language. Your pace. Your understanding."
        </p>

        <p className="mt-4 text-base sm:text-lg text-slate-600 max-w-2xl mx-auto leading-relaxed font-medium">
          Upload any textbook or notes, ask unlimited questions, repeat doubts without embarrassment, hear explanations in your mother tongue, and explore interactive visual models.
        </p>

        {/* Primary Call to Actions */}
        <div className="mt-8 flex flex-wrap items-center justify-center gap-4">
          <button
            onClick={onUploadFirst}
            className="px-8 py-3.5 rounded-2xl bg-gradient-to-r from-brand-600 to-teal-700 text-white font-black text-sm sm:text-base shadow-xl shadow-brand-600/25 hover:shadow-2xl hover:scale-102 transition-all flex items-center gap-2.5"
          >
            <FileUp className="w-5 h-5" />
            <span>Upload Study Material (Step 1)</span>
          </button>

          <button
            onClick={onStartLearning}
            className="px-8 py-3.5 rounded-2xl bg-white hover:bg-slate-50 text-slate-800 font-extrabold text-sm sm:text-base shadow-sm border border-slate-200 hover:border-slate-300 transition-all flex items-center gap-2"
          >
            <span>Go to AI Learning Workspace</span>
            <ArrowRight className="w-4 h-4 text-brand-600" />
          </button>
        </div>

        {/* Supported Languages Strip */}
        <div className="mt-12 pt-6 border-t border-slate-200/60 flex flex-wrap items-center justify-center gap-4 sm:gap-6 text-sm text-slate-600">
          <span className="font-bold text-slate-400 uppercase text-xs tracking-wider">Available in:</span>
          <span className="font-extrabold text-brand-900 bg-brand-50 px-3.5 py-1 rounded-full border border-brand-200 shadow-2xs">ಕನ್ನಡ (Kannada)</span>
          <span className="font-extrabold text-indigo-900 bg-indigo-50 px-3.5 py-1 rounded-full border border-indigo-200 shadow-2xs">English</span>
          <span className="font-extrabold text-amber-900 bg-amber-50 px-3.5 py-1 rounded-full border border-amber-200 shadow-2xs">हिन्दी (Hindi)</span>
          <span className="font-extrabold text-teal-900 bg-teal-50 px-3.5 py-1 rounded-full border border-teal-200 shadow-2xs">తెలుగు (Telugu)</span>
        </div>
      </section>

      {/* Target Academic Tracks */}
      <section className="py-12 px-4 sm:px-6 max-w-7xl mx-auto">
        <div className="text-center mb-10">
          <h2 className="text-2xl sm:text-3xl font-black text-slate-900">
            Choose Your Educational Track
          </h2>
          <p className="text-slate-500 text-sm mt-1">
            Built for school, pre-university, and undergraduate engineering learners across India.
          </p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          {/* School Track */}
          <div
            onClick={() => onSelectTrack('school')}
            className="bg-white p-7 rounded-3xl border border-slate-200 hover:border-brand-500 hover:shadow-xl transition-all cursor-pointer group flex flex-col justify-between"
          >
            <div>
              <div className="w-12 h-12 rounded-2xl bg-amber-100 text-amber-700 flex items-center justify-center font-bold mb-4 group-hover:scale-110 transition-transform">
                🏫
              </div>
              <h3 className="text-xl font-black text-slate-900">School Education</h3>
              <p className="text-xs font-bold text-amber-700 mt-0.5">Classes 8 – 10</p>
              <p className="text-xs sm:text-sm text-slate-600 mt-3 leading-relaxed">
                Foundational Science and Mathematics. Real-world everyday analogies, step-by-step visual models, and exam answer length guides.
              </p>
            </div>
            <div className="mt-6 pt-4 border-t border-slate-100 flex items-center justify-between text-xs font-extrabold text-brand-700">
              <span>Mathematics & Science</span>
              <ArrowRight className="w-4 h-4 group-hover:translate-x-1 transition-transform" />
            </div>
          </div>

          {/* Pre-University Track */}
          <div
            onClick={() => onSelectTrack('pu')}
            className="bg-white p-7 rounded-3xl border-2 border-brand-500 shadow-md hover:shadow-2xl transition-all cursor-pointer group flex flex-col justify-between relative overflow-hidden"
          >
            <div className="absolute top-0 right-0 bg-brand-600 text-white text-[10px] font-black uppercase px-3.5 py-1 rounded-bl-xl shadow-xs">
              Popular Track
            </div>
            <div>
              <div className="w-12 h-12 rounded-2xl bg-teal-100 text-teal-700 flex items-center justify-center font-bold mb-4 group-hover:scale-110 transition-transform">
                🔬
              </div>
              <h3 className="text-xl font-black text-slate-900">Pre-University (PUC / 11-12)</h3>
              <p className="text-xs font-bold text-brand-700 mt-0.5">PU Science / Board & Competitive Prep</p>
              <p className="text-xs sm:text-sm text-slate-600 mt-3 leading-relaxed">
                Physics, Chemistry, and Mathematics. Deep conceptual clarity without fear or rote memorization, with voice Q&A and interactive graphs.
              </p>
            </div>
            <div className="mt-6 pt-4 border-t border-slate-100 flex items-center justify-between text-xs font-extrabold text-brand-700">
              <span>Physics • Chemistry • Mathematics</span>
              <ArrowRight className="w-4 h-4 group-hover:translate-x-1 transition-transform" />
            </div>
          </div>

          {/* Degree Track */}
          <div
            onClick={() => onSelectTrack('degree')}
            className="bg-white p-7 rounded-3xl border border-slate-200 hover:border-brand-500 hover:shadow-xl transition-all cursor-pointer group flex flex-col justify-between"
          >
            <div>
              <div className="w-12 h-12 rounded-2xl bg-indigo-100 text-indigo-700 flex items-center justify-center font-bold mb-4 group-hover:scale-110 transition-transform">
                🎓
              </div>
              <h3 className="text-xl font-black text-slate-900">Undergraduate & Degree</h3>
              <p className="text-xs font-bold text-indigo-700 mt-0.5">Engineering & CS</p>
              <p className="text-xs sm:text-sm text-slate-600 mt-3 leading-relaxed">
                Computer Science, Algorithms, Data Structures, and Engineering Mathematics. Complex principles simplified in regional languages.
              </p>
            </div>
            <div className="mt-6 pt-4 border-t border-slate-100 flex items-center justify-between text-xs font-extrabold text-brand-700">
              <span>Computer Science & Engineering Math</span>
              <ArrowRight className="w-4 h-4 group-hover:translate-x-1 transition-transform" />
            </div>
          </div>
        </div>
      </section>

      {/* Connected Intelligence Features */}
      <section className="py-16 px-4 sm:px-6 max-w-7xl mx-auto">
        <div className="text-center mb-12">
          <span className="text-xs font-black uppercase tracking-wider text-brand-700 bg-brand-50 px-3 py-1 rounded-full border border-brand-200">
            Connected Learning Features
          </span>
          <h2 className="text-3xl font-black text-slate-900 mt-3">
            Built for Real Conceptual Understanding
          </h2>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          <div className="bg-white p-6 rounded-3xl border border-slate-200 shadow-2xs">
            <div className="w-10 h-10 rounded-xl bg-teal-100 text-teal-800 flex items-center justify-center mb-4">
              <Split className="w-5 h-5" />
            </div>
            <h4 className="font-extrabold text-slate-900 text-base">Visual Split-Screen</h4>
            <p className="text-slate-600 text-xs mt-2 leading-relaxed">
              Every lesson synchronizes AI explanations and voice on the left with live interactive diagrams, graphs, and simulation controls on the right.
            </p>
          </div>

          <div className="bg-white p-6 rounded-3xl border border-slate-200 shadow-2xs">
            <div className="w-10 h-10 rounded-xl bg-indigo-100 text-indigo-800 flex items-center justify-center mb-4">
              <Mic className="w-5 h-5" />
            </div>
            <h4 className="font-extrabold text-slate-900 text-base">Voice-First Interaction</h4>
            <p className="text-slate-600 text-xs mt-2 leading-relaxed">
              Spoken questions, voice answers in assessments, and audio lessons in Kannada, Hindi, Telugu, and English.
            </p>
          </div>

          <div className="bg-white p-6 rounded-3xl border border-slate-200 shadow-2xs">
            <div className="w-10 h-10 rounded-xl bg-amber-100 text-amber-800 flex items-center justify-center mb-4">
              <Target className="w-5 h-5 text-amber-700" />
            </div>
            <h4 className="font-extrabold text-slate-900 text-base">Exam Marks Predictor</h4>
            <p className="text-slate-600 text-xs mt-2 leading-relaxed">
              Enter any mark value (2, 3, 5, 10 marks) and immediately see how much content, which equations, and what diagrams to include for full marks.
            </p>
          </div>

          <div className="bg-white p-6 rounded-3xl border border-slate-200 shadow-2xs">
            <div className="w-10 h-10 rounded-xl bg-purple-100 text-purple-800 flex items-center justify-center mb-4">
              <ShieldCheck className="w-5 h-5 text-purple-700" />
            </div>
            <h4 className="font-extrabold text-slate-900 text-base">Teach Me Back Studio</h4>
            <p className="text-slate-600 text-xs mt-2 leading-relaxed">
              Explain concepts in your own words. Subject understanding is evaluated completely separately from English grammar.
            </p>
          </div>

          <div className="bg-white p-6 rounded-3xl border border-slate-200 shadow-2xs">
            <div className="w-10 h-10 rounded-xl bg-emerald-100 text-emerald-800 flex items-center justify-center mb-4">
              <Languages className="w-5 h-5 text-emerald-700" />
            </div>
            <h4 className="font-extrabold text-slate-900 text-base">Language Bridge</h4>
            <p className="text-slate-600 text-xs mt-2 leading-relaxed">
              Learn in your mother tongue, then hear bilingual conversions to master standard academic English vocabulary for exams.
            </p>
          </div>

          <div className="bg-white p-6 rounded-3xl border border-slate-200 shadow-2xs">
            <div className="w-10 h-10 rounded-xl bg-sky-100 text-sky-800 flex items-center justify-center mb-4">
              <BrainCircuit className="w-5 h-5 text-sky-700" />
            </div>
            <h4 className="font-extrabold text-slate-900 text-base">Revision Coach</h4>
            <p className="text-slate-600 text-xs mt-2 leading-relaxed">
              Spaced repetition scheduler reminds you when to revisit struggling topics with fresh analogies before examinations.
            </p>
          </div>
        </div>
      </section>
    </div>
  );
};
