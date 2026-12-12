import React, { useState, useEffect } from 'react';
import { TeachBackResult, LanguageCode } from '../../types';
import { api } from '../../api';
import {
  Mic,
  MicOff,
  Sparkles,
  Award,
  CheckCircle2,
  AlertCircle,
  Lightbulb,
  ArrowRight,
  RotateCcw,
  BookOpen
} from 'lucide-react';

interface TeachMeBackViewProps {
  initialTopic: string;
  initialSubject?: string;
  initialDocId?: string | null;
  userId?: string;
  language?: LanguageCode;
  onReturnToWorkspace: (topic: string, subject: string) => void;
}

export const TeachMeBackView: React.FC<TeachMeBackViewProps> = ({
  initialTopic,
  initialSubject = 'General Academics',
  initialDocId = null,
  userId = 'guest',
  language = 'en',
  onReturnToWorkspace
}) => {
  const [topic, setTopic] = useState<string>(initialTopic || "");
  const [subject, setSubject] = useState<string>(initialSubject);
  const [explanationText, setExplanationText] = useState<string>('');
  const [isListening, setIsListening] = useState<boolean>(false);
  const [isEvaluating, setIsEvaluating] = useState<boolean>(false);
  const [result, setResult] = useState<TeachBackResult | null>(null);

  useEffect(() => {
    setTopic(initialTopic || "");
    setSubject(initialSubject || "General Academics");
  }, [initialTopic, initialSubject, initialDocId]);

  const handleVoiceToggle = () => {
    const SpeechRecognition = (window as any).SpeechRecognition || (window as any).webkitSpeechRecognition;
    if (!SpeechRecognition) {
      alert("Voice recognition is not supported in this browser. Please type your explanation below.");
      return;
    }

    if (isListening) {
      setIsListening(false);
      return;
    }

    const rec = new SpeechRecognition();
    rec.lang = language === 'kn' ? 'kn-IN' : language === 'te' ? 'te-IN' : language === 'hi' ? 'hi-IN' : 'en-IN';
    rec.interimResults = true;

    rec.onstart = () => setIsListening(true);
    rec.onresult = (e: any) => {
      let t = '';
      for (let i = 0; i < e.results.length; i++) {
        t += e.results[i][0].transcript;
      }
      setExplanationText(prev => prev ? `${prev} ${t}` : t);
    };
    rec.onerror = () => setIsListening(false);
    rec.onend = () => setIsListening(false);
    rec.start();
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!explanationText.trim()) return;

    setIsEvaluating(true);
    try {
      const res = await api.evaluateTeachBack({
        user_id: userId,
        topic: topic || "Study Concept",
        subject,
        student_explanation: explanationText,
        input_language: language,
        document_id: initialDocId
      });
      setResult(res);
    } catch (err) {
      console.error("Teach back err:", err);
    } finally {
      setIsEvaluating(false);
    }
  };

  return (
    <div className="max-w-4xl mx-auto px-4 sm:px-6 py-8 space-y-6">
      {/* Header */}
      <div className="bg-white rounded-3xl p-6 sm:p-8 border border-slate-200 shadow-sm">
        <span className="text-xs font-bold text-purple-700 uppercase tracking-wider bg-purple-50 px-2.5 py-0.5 rounded-full border border-purple-200">
          Teach Me Back Studio
        </span>
        <h1 className="text-2xl sm:text-3xl font-extrabold text-slate-900 mt-2">
          Explain "{topic}" in Your Own Words
        </h1>
        <p className="text-xs sm:text-sm text-slate-600 mt-1 leading-relaxed">
          The best way to know if you truly understand a concept is to teach it! Use voice or text in any comfortable language.
        </p>
        <div className="mt-3 inline-flex items-center gap-2 px-3 py-1.5 rounded-xl bg-purple-50/70 border border-purple-100 text-[11px] font-semibold text-purple-900">
          <Sparkles className="w-3.5 h-3.5 text-purple-600" />
          <span>Fair Grading Rule: Conceptual understanding is evaluated completely separately from English grammar.</span>
        </div>
      </div>

      {!result ? (
        <form onSubmit={handleSubmit} className="study-surface p-6 sm:p-8 space-y-5">
          <div className="flex items-center justify-between">
            <label className="text-xs font-bold text-slate-700 uppercase tracking-wider">
              Your Explanation:
            </label>
            <button
              type="button"
              onClick={handleVoiceToggle}
              className={`flex items-center gap-1.5 px-3 py-1.5 rounded-full text-xs font-semibold transition-all shadow-xs ${
                isListening
                  ? 'bg-rose-500 text-white animate-pulse'
                  : 'bg-purple-50 text-purple-700 border border-purple-200 hover:bg-purple-100'
              }`}
            >
              <Mic className="w-3.5 h-3.5" />
              <span>{isListening ? 'Listening (Speak now)...' : 'Record Voice Explanation'}</span>
            </button>
          </div>

          <textarea
            value={explanationText}
            onChange={(e) => setExplanationText(e.target.value)}
            rows={6}
            placeholder="For example: When you push a shopping cart with more force it speeds up faster, but if it is full of heavy items, the same push produces much less acceleration because of greater mass..."
            className="w-full p-4 rounded-2xl border border-slate-300 focus:border-purple-500 focus:ring-2 focus:ring-purple-200 text-sm outline-none leading-relaxed"
            required
          />

          <div className="flex items-center justify-between pt-2">
            <span className="text-xs text-slate-400">
              {explanationText.split(/\s+/).filter(Boolean).length} words entered
            </span>
            <button
              type="submit"
              disabled={!explanationText.trim() || isEvaluating}
              className="px-8 py-3 rounded-xl bg-purple-600 hover:bg-purple-700 disabled:opacity-50 text-white font-bold text-xs sm:text-sm shadow-md transition-all flex items-center gap-2"
            >
              <span>{isEvaluating ? 'Evaluating understanding...' : 'Evaluate My Teaching'}</span>
              <Award className="w-4 h-4" />
            </button>
          </div>
        </form>
      ) : (
        /* Evaluation Results Card */
        <div className="bg-white rounded-3xl p-6 sm:p-8 border border-slate-200 shadow-sm space-y-6">
          {/* Dual Score Cards */}
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div className="p-5 rounded-2xl bg-teal-50 border border-teal-200 text-center">
              <span className="text-[11px] font-bold text-teal-800 uppercase tracking-wider">
                1. Conceptual Understanding
              </span>
              <div className="text-3xl font-black text-teal-700 mt-1">
                {result.conceptualScore} <span className="text-base font-normal text-teal-600">/ 100</span>
              </div>
              <p className="text-[11px] text-teal-800 mt-1">
                Scientific logic, cause & effect, physical intuition
              </p>
            </div>

            <div className="p-5 rounded-2xl bg-indigo-50 border border-indigo-200 text-center">
              <span className="text-[11px] font-bold text-indigo-800 uppercase tracking-wider">
                2. Communication / Academic English
              </span>
              <div className="text-3xl font-black text-indigo-700 mt-1">
                {result.fluencyScore} <span className="text-base font-normal text-indigo-600">/ 100</span>
              </div>
              <p className="text-[11px] text-indigo-800 mt-1">
                Vocabulary clarity (Evaluated independently!)
              </p>
            </div>
          </div>

          {/* Feedback */}
          <div className="p-4 rounded-2xl bg-slate-50 border border-slate-200 text-xs sm:text-sm text-slate-700 leading-relaxed font-medium">
            <span className="font-bold text-slate-900">LEARNMATE AI Feedback: </span>
            {result.feedback}
          </div>

          {/* Key Points Covered */}
          <div className="space-y-2">
            <div className="text-xs font-bold text-emerald-800 uppercase tracking-wider flex items-center gap-1.5">
              <CheckCircle2 className="w-4 h-4 text-emerald-600" />
              Concepts You Explained Accurately:
            </div>
            <div className="space-y-1.5">
              {result.keyPointsCovered.map((kp, idx) => (
                <div key={idx} className="p-2.5 rounded-xl bg-emerald-50 text-emerald-950 text-xs font-medium border border-emerald-100 flex items-center gap-2">
                  <span className="w-1.5 h-1.5 rounded-full bg-emerald-600"></span>
                  <span>{kp}</span>
                </div>
              ))}
            </div>
          </div>

          {/* Missing Points / Tips for next time */}
          {result.missingPoints && result.missingPoints.length > 0 && (
            <div className="space-y-2">
              <div className="text-xs font-bold text-amber-800 uppercase tracking-wider flex items-center gap-1.5">
                <AlertCircle className="w-4 h-4 text-amber-600" />
                Things You Can Add Next Time:
              </div>
              <div className="space-y-1.5">
                {result.missingPoints.map((mp, idx) => (
                  <div key={idx} className="p-2.5 rounded-xl bg-amber-50 text-amber-950 text-xs font-medium border border-amber-100 flex items-center gap-2">
                    <span className="w-1.5 h-1.5 rounded-full bg-amber-600"></span>
                    <span>{mp}</span>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Academic English Tip */}
          {result.academicEnglishTip && (
            <div className="p-4 rounded-2xl bg-brand-50 border border-brand-200 text-xs space-y-1.5">
              <div className="font-bold text-brand-900 flex items-center gap-1.5">
                <Lightbulb className="w-4 h-4 text-brand-600" />
                How to phrase this in Academic English:
              </div>
              <p className="text-slate-800 italic leading-relaxed">
                "{result.academicEnglishTip}"
              </p>
            </div>
          )}

          {/* Action buttons */}
          <div className="pt-2 flex flex-wrap items-center justify-between gap-3">
            <button
              onClick={() => {
                setResult(null);
                setExplanationText('');
              }}
              className="px-5 py-2.5 rounded-xl border border-slate-200 hover:bg-slate-50 text-xs font-bold text-slate-700 transition-colors flex items-center gap-1.5"
            >
              <RotateCcw className="w-3.5 h-3.5" />
              <span>Teach Again</span>
            </button>

            <button
              onClick={() => onReturnToWorkspace(topic, subject)}
              className="px-6 py-2.5 rounded-xl bg-brand-600 hover:bg-brand-700 text-white text-xs font-bold transition-colors flex items-center gap-1.5 shadow-sm"
            >
              <span>Back to Split-Screen Workspace</span>
              <ArrowRight className="w-3.5 h-3.5" />
            </button>
          </div>
        </div>
      )}
    </div>
  );
};
