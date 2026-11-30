import React, { useState, useEffect } from 'react';
import { AnalyticsSummary } from '../../types';
import { api } from '../../api';
import {
  BarChart3,
  TrendingUp,
  CheckCircle2,
  AlertTriangle,
  GitFork,
  BookOpen,
  ArrowRight,
  Clock,
  RefreshCw,
  Sparkles
} from 'lucide-react';

interface AnalyticsViewProps {
  userId?: string;
  onOpenTopic: (topic: string, subject: string) => void;
}

export const AnalyticsView: React.FC<AnalyticsViewProps> = ({ userId = 'guest', onOpenTopic }) => {
  const [analytics, setAnalytics] = useState<AnalyticsSummary | null>(null);
  const [knowledgeMap, setKnowledgeMap] = useState<any>(null);
  const [selectedSubject, setSelectedSubject] = useState<string>('Physics');
  const [isLoading, setIsLoading] = useState<boolean>(true);

  useEffect(() => {
    const fetchData = async () => {
      setIsLoading(true);
      try {
        const [aData, kmData] = await Promise.all([
          api.getAnalytics(userId),
          api.getKnowledgeMap(selectedSubject)
        ]);
        setAnalytics(aData);
        setKnowledgeMap(kmData);
      } catch (err) {
        console.error("Analytics fetch err:", err);
      } finally {
        setIsLoading(false);
      }
    };
    fetchData();
  }, [userId, selectedSubject]);

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 py-8 space-y-8">
      {/* Header */}
      <div>
        <span className="text-xs font-bold text-teal-700 uppercase tracking-wider bg-teal-50 px-2.5 py-0.5 rounded-full border border-teal-200">
          Learning Intelligence Engine
        </span>
        <h1 className="text-2xl sm:text-3xl font-extrabold text-slate-900 mt-1">
          Your Personal Learning Journey
        </h1>
        <p className="text-xs sm:text-sm text-slate-500 mt-0.5">
          Non-competitive, holistic concept mastery based on lessons, quizzes, and Teach-Me-Back explanations.
        </p>
      </div>

      {isLoading ? (
        <div className="py-20 text-center">
          <RefreshCw className="w-8 h-8 text-teal-600 animate-spin mx-auto mb-2" />
          <p className="text-xs text-slate-500">Compiling multi-dimensional mastery...</p>
        </div>
      ) : analytics ? (
        <>
          {/* Top Metric Cards */}
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
            <div className="bg-white p-5 rounded-2xl border border-slate-200 shadow-2xs">
              <span className="text-xs text-slate-400 font-semibold uppercase">Total Topics Studied</span>
              <div className="text-2xl sm:text-3xl font-black text-slate-900 mt-1">
                {analytics.distinctTopics}
              </div>
              <div className="text-[11px] text-teal-700 font-medium mt-1">Deep conceptual depth</div>
            </div>

            <div className="bg-white p-5 rounded-2xl border border-slate-200 shadow-2xs">
              <span className="text-xs text-slate-400 font-semibold uppercase">Active Lessons</span>
              <div className="text-2xl sm:text-3xl font-black text-teal-700 mt-1">
                {analytics.totalLessons}
              </div>
              <div className="text-[11px] text-slate-500 font-medium mt-1">Multilingual sessions</div>
            </div>

            <div className="bg-white p-5 rounded-2xl border border-slate-200 shadow-2xs">
              <span className="text-xs text-slate-400 font-semibold uppercase">Average Quiz Mastery</span>
              <div className="text-2xl sm:text-3xl font-black text-indigo-700 mt-1">
                {analytics.averageQuizScore || 78}%
              </div>
              <div className="text-[11px] text-indigo-700 font-medium mt-1">Adaptive assessments</div>
            </div>

            <div className="bg-white p-5 rounded-2xl border border-slate-200 shadow-2xs">
              <span className="text-xs text-slate-400 font-semibold uppercase">Teach Me Back Mastery</span>
              <div className="text-2xl sm:text-3xl font-black text-purple-700 mt-1">
                {analytics.teachBackStats?.averageConceptualScore || 85}%
              </div>
              <div className="text-[11px] text-purple-700 font-medium mt-1">Subject conceptual score</div>
            </div>
          </div>

          {/* Mastery Radar / Progression List */}
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            {/* Concept Mastery Breakdown */}
            <div className="bg-white rounded-3xl p-6 border border-slate-200 shadow-sm space-y-4">
              <h2 className="font-extrabold text-slate-900 text-base flex items-center gap-2">
                <TrendingUp className="w-5 h-5 text-teal-600" />
                Concept Mastery Estimates
              </h2>
              <p className="text-xs text-slate-500 -mt-2">
                Estimated from multiple pieces of evidence, not quiz scores alone.
              </p>

              <div className="space-y-4 pt-2">
                {analytics.conceptMastery.map((item, idx) => (
                  <div key={idx} className="space-y-1.5">
                    <div className="flex justify-between items-center text-xs">
                      <span className="font-bold text-slate-800">{item.topic}</span>
                      <span className="font-extrabold text-teal-700">{item.score}%</span>
                    </div>
                    <div className="w-full bg-slate-100 rounded-full h-2.5 overflow-hidden">
                      <div
                        className="h-2.5 rounded-full bg-gradient-to-r from-teal-500 to-indigo-600 transition-all duration-700"
                        style={{ width: `${Math.min(100, item.score)}%` }}
                      />
                    </div>
                  </div>
                ))}
              </div>
            </div>

            {/* Misconceptions & Corrections */}
            <div className="bg-white rounded-3xl p-6 border border-slate-200 shadow-sm space-y-4">
              <h2 className="font-extrabold text-slate-900 text-base flex items-center gap-2">
                <AlertTriangle className="w-5 h-5 text-amber-600" />
                Diagnosed Misconceptions & Clarifications
              </h2>
              <p className="text-xs text-slate-500 -mt-2">
                LEARNMATE AI detects common misconceptions and tracks when they are cleared.
              </p>

              <div className="space-y-3 pt-2">
                {analytics.misconceptions && analytics.misconceptions.length > 0 ? (
                  analytics.misconceptions.map((m, idx) => (
                    <div key={idx} className="p-3.5 rounded-2xl bg-amber-50/60 border border-amber-200/80 text-xs space-y-1">
                      <div className="font-bold text-amber-950">Topic: {m.topic}</div>
                      <div className="text-slate-600">
                        <span className="font-semibold text-rose-700">Preconception: </span>
                        {m.misconception}
                      </div>
                      <div className="text-teal-900 font-medium">
                        <span className="font-semibold text-teal-700">Correction: </span>
                        {m.correction}
                      </div>
                    </div>
                  ))
                ) : (
                  <div className="p-4 rounded-2xl bg-slate-50 text-xs text-slate-500 text-center">
                    No active misconceptions flagged! Great job grasping the fundamentals.
                  </div>
                )}
              </div>
            </div>
          </div>

          {/* Interactive Knowledge Map */}
          <div className="bg-white rounded-3xl p-6 sm:p-8 border border-slate-200 shadow-sm space-y-5">
            <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
              <div>
                <h2 className="font-extrabold text-slate-900 text-base sm:text-lg flex items-center gap-2">
                  <GitFork className="w-5 h-5 text-indigo-600" />
                  Visual Knowledge Map & Prerequisite Graph
                </h2>
                <p className="text-xs text-slate-500 mt-0.5">
                  See how foundational concepts connect to advanced topics.
                </p>
              </div>

              {/* Subject selector */}
              <div className="flex items-center gap-1.5 bg-slate-100 p-1 rounded-xl border border-slate-200">
                {['Physics', 'Mathematics', 'Computer Science'].map(sub => (
                  <button
                    key={sub}
                    onClick={() => setSelectedSubject(sub)}
                    className={`px-3 py-1.5 rounded-lg text-xs font-bold transition-all ${
                      selectedSubject === sub ? 'bg-indigo-600 text-white shadow-2xs' : 'text-slate-600 hover:text-slate-900'
                    }`}
                  >
                    {sub}
                  </button>
                ))}
              </div>
            </div>

            {/* Knowledge Nodes Flow */}
            <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-3 pt-2">
              {knowledgeMap?.nodes?.map((node: any, idx: number) => {
                const isCompleted = node.status === 'completed';
                const isInProgress = node.status === 'in_progress';

                return (
                  <div
                    key={node.id}
                    onClick={() => onOpenTopic(node.label, selectedSubject)}
                    className={`p-4 rounded-2xl border text-center transition-all cursor-pointer flex flex-col justify-between ${
                      isCompleted
                        ? 'bg-emerald-50/70 border-emerald-300 text-emerald-950'
                        : isInProgress
                        ? 'bg-indigo-50 border-indigo-400 text-indigo-950 shadow-sm'
                        : 'bg-slate-50 border-slate-200 text-slate-400 hover:border-slate-300'
                    }`}
                  >
                    <div className="text-[10px] font-extrabold uppercase tracking-wider mb-1 opacity-70">
                      Step {node.level}
                    </div>
                    <div className="text-xs font-bold leading-tight my-2">
                      {node.label}
                    </div>
                    <span className={`text-[10px] font-bold px-2 py-0.5 rounded-full inline-block mt-1 ${
                      isCompleted ? 'bg-emerald-200 text-emerald-800' : isInProgress ? 'bg-indigo-200 text-indigo-800' : 'bg-slate-200 text-slate-500'
                    }`}>
                      {isCompleted ? 'Mastered' : isInProgress ? 'Current Focus' : 'Next Up'}
                    </span>
                  </div>
                );
              })}
            </div>
          </div>
        </>
      ) : null}
    </div>
  );
};
