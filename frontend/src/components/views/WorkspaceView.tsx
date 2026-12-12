import React, { useState, useEffect, useRef } from 'react';
import {
  LessonData,
  LanguageCode,
  ExplanationModeId,
  StudentProfile,
  ExamMarksGuide
} from '../../types';
import { api } from '../../api';
import { VisualSimulation } from '../visuals/VisualSimulation';
import { VoiceInteractionBar } from '../voice/VoiceInteractionBar';
import {
  Sparkles,
  BookOpen,
  Send,
  HelpCircle,
  Award,
  Mic,
  Languages,
  CheckCircle,
  RefreshCw,
  Lightbulb,
  FileText,
  Target,
  Clock,
  FileCheck,
  ChevronRight,
  Bookmark
} from 'lucide-react';

interface WorkspaceViewProps {
  initialTopic: string;
  initialSubject?: string;
  initialDocId?: string | null;
  profile: StudentProfile;
  onChangeLanguage?: (lang: LanguageCode) => void;
  onOpenAssessments: (topic: string, subject: string) => void;
  onOpenTeachBack: (topic: string, subject: string) => void;
  onOpenLanguageBridge: (topic: string, lang: LanguageCode) => void;
}

export const WorkspaceView: React.FC<WorkspaceViewProps> = ({
  initialTopic,
  initialSubject = 'Physics',
  initialDocId = null,
  profile,
  onChangeLanguage,
  onOpenAssessments,
  onOpenTeachBack,
  onOpenLanguageBridge
}) => {
  const [topic, setTopic] = useState<string>(initialTopic || "");
  const [subject, setSubject] = useState<string>(initialSubject || "General Academics");
  const [language, setLanguage] = useState<LanguageCode>(profile.preferred_language || 'en');
  const [explanationMode, setExplanationMode] = useState<ExplanationModeId>('simple');

  // Sync state if initial props change
  useEffect(() => {
    setTopic(initialTopic || "");
    setSubject(initialSubject || "General Academics");
  }, [initialTopic, initialSubject, initialDocId]);

  // Active View Tab: 'lesson' vs 'marks_guide'
  const [activeWorkspaceTab, setActiveWorkspaceTab] = useState<'lesson' | 'marks_guide'>('lesson');

  const [lesson, setLesson] = useState<LessonData | null>(null);
  const [isLoading, setIsLoading] = useState<boolean>(true);

  // Doubts / Conversations
  const [conversation, setConversation] = useState<Array<{ id: string; role: 'student' | 'assistant'; text: string }>>([]);
  const [doubtInput, setDoubtInput] = useState<string>('');
  const [isAnsweringDoubt, setIsAnsweringDoubt] = useState<boolean>(false);

  // Active step highlight
  const [activeVisualStep, setActiveVisualStep] = useState<number>(1);

  // Exam Marks Content Guide Feature State
  const [selectedMarks, setSelectedMarks] = useState<number>(5);
  const [marksGuide, setMarksGuide] = useState<ExamMarksGuide | null>(null);
  const [isLoadingMarksGuide, setIsLoadingMarksGuide] = useState<boolean>(false);
  const lessonReqIdRef = useRef<number>(0);

  const explanationModes: Array<{ id: ExplanationModeId; label: string; icon: string }> = [
    { id: 'simple', label: 'Simple', icon: '🌱' },
    { id: 'detailed', label: 'Detailed', icon: '🔍' },
    { id: 'realworld', label: 'Real-World', icon: '🌍' },
    { id: 'technical', label: 'Technical', icon: '📐' },
    { id: 'exam', label: 'Exam Prep', icon: '📝' },
    { id: 'mathematical', label: 'Derivations', icon: '∑' }
  ];

  // Load lesson
  const loadLesson = async (overrideMode?: ExplanationModeId, overrideLang?: LanguageCode, targetTopic?: string, targetSubject?: string) => {
    const reqId = ++lessonReqIdRef.current;
    setIsLoading(true);
    try {
      const mode = overrideMode || explanationMode;
      const lang = overrideLang || language;
      const t = targetTopic !== undefined ? targetTopic : topic;
      const s = targetSubject !== undefined ? targetSubject : subject;
      const data = await api.generateLesson({
        topic: t,
        subject: s,
        academic_level: profile.academic_level,
        language: lang,
        explanation_mode: mode,
        document_id: initialDocId,
        user_id: profile.id
      });
      if (reqId !== lessonReqIdRef.current) return;
      setLesson(data);
      if (data.topic && data.topic !== t) {
        setTopic(data.topic);
      }
      if (data.subject && data.subject !== s) {
        setSubject(data.subject);
      }
      setConversation([]);
    } catch (err) {
      console.error("Error loading lesson:", err);
    } finally {
      if (reqId === lessonReqIdRef.current) {
        setIsLoading(false);
      }
    }
  };

  useEffect(() => {
    if (initialTopic || initialDocId) {
      loadLesson(explanationMode, language, initialTopic, initialSubject || "General Academics");
      if (initialTopic) fetchMarksGuide(selectedMarks, language);
    } else {
      setLesson(null);
      setIsLoading(false);
    }
  }, [initialTopic, initialSubject, initialDocId]);

  // Sync Workspace language whenever user switches language from top Navigation bar
  useEffect(() => {
    if (profile.preferred_language && profile.preferred_language !== language) {
      const nextLang = profile.preferred_language;
      setLanguage(nextLang);
      if (topic || initialDocId) {
        loadLesson(explanationMode, nextLang);
        if (topic) fetchMarksGuide(selectedMarks, nextLang);
      }
    }
  }, [profile.preferred_language]);

  const handleModeChange = (newMode: ExplanationModeId) => {
    setExplanationMode(newMode);
    loadLesson(newMode, language);
  };

  const handleLanguageChange = (newLang: LanguageCode) => {
    setLanguage(newLang);
    onChangeLanguage?.(newLang);
    loadLesson(explanationMode, newLang);
    if (topic) fetchMarksGuide(selectedMarks, newLang);
  };

  const handleSendDoubt = async (e?: React.FormEvent) => {
    if (e) e.preventDefault();
    if (!doubtInput.trim() || !lesson) return;

    const query = doubtInput.trim();
    const studentMsg = { id: `s-${Date.now()}`, role: 'student' as const, text: query };
    setConversation(prev => [...prev, studentMsg]);
    setDoubtInput('');
    setIsAnsweringDoubt(true);

    try {
      const resp = await api.askDoubt({
        lesson_id: lesson.id,
        question: query,
        language,
        explanation_mode: explanationMode,
        user_id: profile.id
      });
      setConversation(prev => [...prev, { id: resp.id, role: 'assistant', text: resp.text }]);
    } catch (err) {
      console.error("Doubt error:", err);
    } finally {
      setIsAnsweringDoubt(false);
    }
  };

  const handleVoiceTranscript = (transcript: string) => {
    setDoubtInput(transcript);
  };

  // Fetch Marks Content Guide
  const fetchMarksGuide = async (m: number, overrideLang?: LanguageCode) => {
    setSelectedMarks(m);
    setIsLoadingMarksGuide(true);
    try {
      const res = await api.getExamMarksGuide(topic, m, subject, overrideLang || language);
      setMarksGuide(res);
    } catch (err) {
      console.error("Marks guide error:", err);
    } finally {
      setIsLoadingMarksGuide(false);
    }
  };

  return (
    <div className="max-w-7xl mx-auto px-3 sm:px-6 py-5 animate-in fade-in duration-300">
      {/* Top Workspace Liquid Glass Header Bar */}
      <div className="glass-card p-5 mb-5 flex flex-wrap items-center justify-between gap-4">
        <div>
          <div className="flex items-center gap-2 flex-wrap">
            <span className="text-xs font-black px-3 py-1 rounded-full bg-indigo-50 text-primary-700 border border-indigo-200/80 shadow-2xs">
              {subject}
            </span>
            <span className="text-xs text-slate-500 font-semibold">• {profile.academic_level?.toUpperCase()} Track</span>
            {lesson?.documentId && (
              <span className="text-[11px] font-bold text-teal-800 bg-teal-50/90 px-2.5 py-0.5 rounded-full border border-teal-200 flex items-center gap-1 shadow-2xs">
                <FileText className="w-3 h-3 text-teal-600" /> Grounded in Uploaded Material
              </span>
            )}
          </div>
          <h1 className="text-2xl sm:text-3xl font-black text-slate-900 mt-1.5 tracking-tight">
            {topic || "Select a Study Material or Topic"}
          </h1>
        </div>

        {/* Feature Action Buttons */}
        <div className="flex items-center gap-2 flex-wrap">
          <button
            onClick={() => setActiveWorkspaceTab(activeWorkspaceTab === 'marks_guide' ? 'lesson' : 'marks_guide')}
            className={`px-4 py-2.5 rounded-2xl font-black text-xs transition-all flex items-center gap-2 shadow-sm ${
              activeWorkspaceTab === 'marks_guide'
                ? 'bg-amber-600 text-white ring-2 ring-amber-300'
                : 'bg-gradient-to-r from-amber-500 to-orange-500 hover:opacity-95 text-white shadow-md'
            }`}
          >
            <Target className="w-4 h-4" />
            <span>{activeWorkspaceTab === 'marks_guide' ? 'Back to Lesson View' : 'Exam Marks Predictor (2, 5, 10 Marks)'}</span>
          </button>

          <button
            onClick={() => onOpenTeachBack(topic, subject)}
            className="px-3.5 py-2.5 rounded-2xl bg-violet-50/90 text-violet-800 hover:bg-violet-100 border border-violet-200 font-extrabold text-xs transition-colors flex items-center gap-1.5"
            title="Explain concept in your own words"
          >
            <Mic className="w-3.5 h-3.5 text-violet-600" />
            <span>Teach Me Back</span>
          </button>

          <button
            onClick={() => onOpenLanguageBridge(topic, language)}
            className="px-3.5 py-2.5 rounded-2xl bg-indigo-50/90 text-primary-700 hover:bg-indigo-100 border border-indigo-200 font-extrabold text-xs transition-colors flex items-center gap-1.5"
            title="Bridge regional understanding to academic English"
          >
            <Languages className="w-3.5 h-3.5 text-primary-600" />
            <span>Language Bridge</span>
          </button>

          <button
            onClick={() => onOpenAssessments(topic, subject)}
            className="px-3.5 py-2.5 rounded-2xl bg-gradient-to-r from-teal-600 to-emerald-600 hover:opacity-95 text-white font-extrabold text-xs transition-all flex items-center gap-1.5 shadow-sm"
          >
            <Award className="w-3.5 h-3.5" />
            <span>Voice Assessment</span>
          </button>
        </div>
      </div>

      {/* SPLIT-SCREEN WORKSPACE CONTAINER */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6 items-start">
        {/* ================= LEFT SIDE: HIGH-READABILITY STUDY SURFACE ================= */}
        <div className="lg:col-span-7 study-surface flex flex-col overflow-hidden min-h-[700px]">
          {/* Main View Mode Tabs (Lesson vs Marks Guide) */}
          <div className="p-3 bg-slate-50/80 backdrop-blur border-b border-slate-200/70 flex items-center justify-between gap-2 overflow-x-auto scrollbar-none">
            <div className="flex items-center gap-2">
              <button
                onClick={() => setActiveWorkspaceTab('lesson')}
                className={`px-3.5 py-1.5 rounded-xl text-xs font-black transition-all flex items-center gap-1.5 ${
                  activeWorkspaceTab === 'lesson'
                    ? 'bg-primary-600 text-white shadow-xs'
                    : 'bg-white text-slate-600 hover:bg-slate-100 border border-slate-200'
                }`}
              >
                <BookOpen className="w-3.5 h-3.5" />
                <span>AI Lesson & Teaching</span>
              </button>

              <button
                onClick={() => setActiveWorkspaceTab('marks_guide')}
                className={`px-3.5 py-1.5 rounded-xl text-xs font-black transition-all flex items-center gap-1.5 ${
                  activeWorkspaceTab === 'marks_guide'
                    ? 'bg-amber-600 text-white shadow-xs'
                    : 'bg-amber-50 text-amber-900 hover:bg-amber-100 border border-amber-200'
                }`}
              >
                <Target className="w-3.5 h-3.5 text-amber-600" />
                <span>Exam Marks Content Predictor</span>
              </button>
            </div>

            {/* Language Quick Toggle */}
            <div className="flex items-center gap-1 shrink-0 bg-white/90 p-1 rounded-xl border border-slate-200 text-xs font-medium">
              {(['kn', 'en', 'hi', 'te'] as LanguageCode[]).map(lc => (
                <button
                  key={lc}
                  onClick={() => handleLanguageChange(lc)}
                  className={`px-2 py-0.5 rounded-lg text-[11px] font-black uppercase transition-all ${
                    language === lc ? 'bg-primary-600 text-white shadow-xs' : 'text-slate-500 hover:text-slate-900'
                  }`}
                >
                  {lc}
                </button>
              ))}
            </div>
          </div>

          {/* TAB 1: AI LESSON & DOUBTS VIEW */}
          {activeWorkspaceTab === 'lesson' && (
            <>
              {/* Explanation Mode Selector Strip */}
              <div className="px-4 py-2 bg-slate-100/60 border-b border-slate-100 flex items-center gap-1.5 overflow-x-auto scrollbar-none">
                <span className="text-[11px] font-bold text-slate-400 shrink-0 uppercase tracking-wider mr-1">Modes:</span>
                {explanationModes.map(m => (
                  <button
                    key={m.id}
                    onClick={() => handleModeChange(m.id)}
                    className={`px-2.5 py-1 rounded-lg text-xs font-bold whitespace-nowrap transition-all flex items-center gap-1 ${
                      explanationMode === m.id
                        ? 'bg-white text-brand-800 shadow-2xs border border-brand-200 font-extrabold'
                        : 'text-slate-600 hover:bg-white/80'
                    }`}
                  >
                    <span>{m.icon}</span>
                    <span>{m.label}</span>
                  </button>
                ))}
              </div>

              {/* Voice Interaction Bar */}
              <VoiceInteractionBar
                language={language}
                textToSpeak={lesson?.content || ""}
                onTranscript={handleVoiceTranscript}
                voiceSpeed={profile.voice_speed || 1.0}
              />

              {/* Lesson Content Area */}
              <div className="p-6 overflow-y-auto max-h-[500px] space-y-6">
                {isLoading ? (
                  <div className="flex flex-col items-center justify-center py-20 text-center">
                    <RefreshCw className="w-8 h-8 text-brand-600 animate-spin mb-3" />
                    <p className="text-sm font-bold text-slate-700">Formulating your personalized lesson...</p>
                    <p className="text-xs text-slate-500 mt-1">Grounding concepts and syncing visual models</p>
                  </div>
                ) : lesson ? (
                  <>
                    {lesson.translationWarning && (
                      <div className="p-3 rounded-2xl bg-amber-50 border border-amber-200 text-xs text-amber-900 flex items-center justify-between gap-2">
                        <span>{lesson.translationWarning}</span>
                        <button
                          type="button"
                          onClick={() => loadLesson(explanationMode, language)}
                          className="px-2.5 py-1 rounded-lg bg-amber-600 text-white font-bold shrink-0"
                        >
                          Retry
                        </button>
                      </div>
                    )}

                    {/* Summary Card */}
                    <div className="p-4 rounded-2xl bg-gradient-to-r from-teal-50 to-brand-50 border border-teal-200/80 text-xs leading-relaxed text-slate-800 font-medium flex items-start gap-3 shadow-2xs">
                      <Lightbulb className="w-5 h-5 text-brand-600 shrink-0 mt-0.5" />
                      <div>
                        <div className="font-black text-brand-900 text-sm mb-1">{lesson.title}</div>
                        <div>{lesson.summary}</div>
                      </div>
                    </div>

                    {/* Traceable RAG Source Citations */}
                    {lesson.sources && lesson.sources.length > 0 && (
                      <div className="p-3 rounded-2xl bg-indigo-50/70 border border-indigo-200/70 space-y-1.5">
                        <div className="text-[10px] font-extrabold uppercase tracking-wider text-primary-700 flex items-center gap-1.5">
                          <Bookmark className="w-3 h-3" />
                          <span>Grounded Source References</span>
                        </div>
                        <div className="flex flex-wrap gap-1.5">
                          {lesson.sources.slice(0, 4).map((src, idx) => (
                            <span
                              key={idx}
                              className="text-[11px] font-semibold px-2.5 py-1 rounded-xl bg-white border border-indigo-200/80 text-slate-700 shadow-2xs"
                            >
                              Source: {src.label}
                            </span>
                          ))}
                        </div>
                      </div>
                    )}

                    {/* Main Markdown Lesson Body */}
                    <div className="prose prose-slate prose-sm max-w-none text-slate-800 leading-relaxed space-y-4">
                      {lesson.content.split('\n\n').map((paragraph, pIdx) => {
                        if (paragraph.startsWith('### ')) {
                          const totalSteps = Math.max(1, lesson.visual?.explanationSteps?.length || 1);
                          const mappedStep = ((pIdx % totalSteps) + 1);
                          const isSynced = activeVisualStep === mappedStep;
                          return (
                            <h3
                              key={pIdx}
                              onClick={() => setActiveVisualStep(mappedStep)}
                              title="Click to synchronize with visual stage"
                              className={`text-base font-black border-b pb-1.5 pt-2 cursor-pointer transition-colors flex items-center justify-between gap-2 ${
                                isSynced ? 'text-indigo-700 border-indigo-200' : 'text-slate-900 border-slate-100 hover:text-indigo-600'
                              }`}
                            >
                              <span>{paragraph.replace('### ', '')}</span>
                              <span className={`text-[10px] font-bold px-2 py-0.5 rounded-full ${isSynced ? 'bg-indigo-100 text-indigo-700' : 'bg-slate-100 text-slate-500'}`}>
                                Visual Stage {mappedStep}
                              </span>
                            </h3>
                          );
                        }
                        if (paragraph.startsWith('> ')) {
                          return (
                            <blockquote key={pIdx} className="border-l-4 border-brand-500 pl-4 py-1.5 text-xs italic bg-slate-50 text-slate-700 rounded-r-xl my-2 font-medium">
                              {paragraph.replace('> ', '')}
                            </blockquote>
                          );
                        }
                        if (paragraph.startsWith('$$') && paragraph.endsWith('$$')) {
                          return (
                            <div key={pIdx} className="p-3.5 my-2 bg-slate-900 text-amber-300 font-mono text-center rounded-2xl overflow-x-auto text-sm shadow-inner">
                              {paragraph.replace(/\$\$/g, '')}
                            </div>
                          );
                        }
                        return (
                          <p key={pIdx} className="text-xs sm:text-sm text-slate-700 leading-relaxed font-normal">
                            {paragraph}
                          </p>
                        );
                      })}
                    </div>

                    {/* Supportive Encouragement Note */}
                    <div className="p-3.5 rounded-2xl bg-teal-50 border border-teal-200 text-xs text-teal-900 font-semibold flex items-center gap-2.5">
                      <Sparkles className="w-4 h-4 text-teal-600 shrink-0" />
                      <span>{lesson.encouragement}</span>
                    </div>

                    {/* Check Understanding Question */}
                    {lesson.checkQuestion && (
                      <div className="p-4 rounded-2xl bg-amber-50/90 border border-amber-200 text-xs space-y-2">
                        <div className="font-extrabold text-amber-900 flex items-center gap-1.5">
                          <HelpCircle className="w-4 h-4 text-amber-700" />
                          Check for Understanding:
                        </div>
                        <p className="text-slate-800 font-medium">{lesson.checkQuestion}</p>
                        <button
                          onClick={() => setDoubtInput(`Regarding: ${lesson.checkQuestion}`)}
                          className="text-[11px] font-extrabold text-amber-800 hover:underline"
                        >
                          Answer this in the chat below &rarr;
                        </button>
                      </div>
                    )}

                    {/* Conversation History (Doubts & Responses) */}
                    {conversation.length > 0 && (
                      <div className="pt-4 border-t border-slate-200 space-y-3">
                        <div className="text-xs font-black text-slate-400 uppercase tracking-wider">
                          Follow-up Doubts & Questions (Learn Without Fear)
                        </div>
                        {conversation.map(msg => (
                          <div
                            key={msg.id}
                            className={`p-4 rounded-2xl text-xs sm:text-sm leading-relaxed ${
                              msg.role === 'student'
                                ? 'bg-brand-50 text-brand-900 ml-8 border border-brand-200 font-medium shadow-2xs'
                                : 'bg-slate-100 text-slate-800 mr-6 border border-slate-200'
                            }`}
                          >
                            <div className="text-[10px] font-extrabold uppercase mb-1 opacity-70">
                              {msg.role === 'student' ? 'You asked:' : 'LEARNMATE AI:'}
                            </div>
                            {msg.text}
                          </div>
                        ))}
                        {isAnsweringDoubt && (
                          <div className="p-3.5 rounded-2xl bg-slate-100 text-xs text-slate-500 italic animate-pulse">
                            LEARNMATE AI is thinking of a supportive explanation...
                          </div>
                        )}
                      </div>
                    )}
                  </>
                ) : null}
              </div>

              {/* Follow-up Questions Suggestions */}
              {lesson?.followUpSuggestions && lesson.followUpSuggestions.length > 0 && (
                <div className="px-5 py-2.5 bg-slate-50/80 border-t border-slate-100 flex items-center gap-2 overflow-x-auto scrollbar-none">
                  <span className="text-[11px] font-bold text-slate-400 shrink-0">Try asking:</span>
                  {lesson.followUpSuggestions.map((sug, sIdx) => (
                    <button
                      key={sIdx}
                      onClick={() => setDoubtInput(sug)}
                      className="whitespace-nowrap px-3 py-1 rounded-xl bg-white border border-slate-200 hover:border-brand-300 text-[11px] text-slate-700 hover:text-brand-700 transition-colors shadow-2xs font-semibold"
                    >
                      "{sug}"
                    </button>
                  ))}
                </div>
              )}

              {/* Chat / Doubt Input Bar */}
              <form onSubmit={handleSendDoubt} className="p-3.5 bg-white border-t border-slate-200 flex items-center gap-2">
                <input
                  type="text"
                  value={doubtInput}
                  onChange={(e) => setDoubtInput(e.target.value)}
                  placeholder="Ask any doubt or repeat questions without fear (in Kannada, English, Hindi, Telugu)..."
                  className="flex-1 px-4 py-2.5 rounded-2xl border border-slate-300 focus:border-brand-500 focus:ring-2 focus:ring-brand-200 text-xs sm:text-sm outline-none font-medium"
                />
                <button
                  type="submit"
                  disabled={!doubtInput.trim() || isAnsweringDoubt}
                  className="px-5 py-2.5 rounded-2xl bg-brand-600 hover:bg-brand-700 disabled:opacity-50 text-white font-extrabold text-xs transition-colors flex items-center gap-1.5 shadow-sm shrink-0"
                >
                  <span>Ask AI</span>
                  <Send className="w-3.5 h-3.5" />
                </button>
              </form>
            </>
          )}

          {/* TAB 2: EXAM MARKS CONTENT PREDICTOR (PROMINENT INLINE FEATURE!) */}
          {activeWorkspaceTab === 'marks_guide' && (
            <div className="p-6 overflow-y-auto max-h-[640px] space-y-6 animate-in fade-in duration-200">
              {/* Header Box */}
              <div className="p-5 rounded-3xl bg-gradient-to-r from-amber-50 to-orange-50 border border-amber-200 shadow-xs">
                <div className="flex items-center gap-3">
                  <div className="w-10 h-10 rounded-2xl bg-amber-500 text-white flex items-center justify-center font-black shadow-md">
                    <Target className="w-5 h-5" />
                  </div>
                  <div>
                    <h2 className="text-lg font-black text-slate-900">
                      Exam Marks Content Estimator
                    </h2>
                    <p className="text-xs text-amber-900 font-medium">
                      Select or enter target marks for "{topic}" to see how much content to write to get full marks.
                    </p>
                  </div>
                </div>

                {/* Marks Selector Buttons */}
                <div className="mt-4 pt-3 border-t border-amber-200/60 flex flex-wrap items-center gap-2">
                  <span className="text-xs font-black text-amber-950 uppercase tracking-wider mr-1">
                    Select Target Marks:
                  </span>
                  {[2, 3, 5, 8, 10].map(m => (
                    <button
                      key={m}
                      onClick={() => fetchMarksGuide(m)}
                      className={`px-4 py-2 rounded-xl text-xs font-black transition-all ${
                        selectedMarks === m
                          ? 'bg-amber-600 text-white shadow-md scale-105'
                          : 'bg-white text-slate-700 hover:bg-amber-100 border border-amber-200'
                      }`}
                    >
                      {m} Marks
                    </button>
                  ))}
                </div>
              </div>

              {isLoadingMarksGuide ? (
                <div className="py-16 text-center text-slate-500 text-xs flex flex-col items-center gap-2">
                  <RefreshCw className="w-6 h-6 text-amber-600 animate-spin" />
                  <span className="font-bold">Analyzing exam structure for {selectedMarks} marks...</span>
                </div>
              ) : marksGuide ? (
                <div className="space-y-6">
                  {/* Expected Metrics Cards */}
                  <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
                    <div className="p-4 rounded-2xl bg-amber-50 border border-amber-200 text-center shadow-2xs">
                      <span className="text-[10px] font-bold text-amber-800 uppercase tracking-wider">Expected Word Count</span>
                      <div className="text-sm font-black text-amber-950 mt-1">{marksGuide.recommendedWordCount}</div>
                    </div>
                    <div className="p-4 rounded-2xl bg-teal-50 border border-teal-200 text-center shadow-2xs">
                      <span className="text-[10px] font-bold text-teal-800 uppercase tracking-wider">Answer Sheet Length</span>
                      <div className="text-sm font-black text-teal-950 mt-1">{marksGuide.expectedPages}</div>
                    </div>
                    <div className="p-4 rounded-2xl bg-indigo-50 border border-indigo-200 text-center shadow-2xs">
                      <span className="text-[10px] font-bold text-indigo-800 uppercase tracking-wider">Recommended Exam Time</span>
                      <div className="text-sm font-black text-indigo-950 mt-1">~{marksGuide.recommendedTimeMinutes} mins</div>
                    </div>
                  </div>

                  {/* Marking Rubric Breakdown */}
                  <div className="p-5 rounded-3xl bg-slate-50 border border-slate-200 space-y-3">
                    <span className="text-xs font-black text-slate-800 uppercase tracking-wider flex items-center gap-2">
                      <FileCheck className="w-4 h-4 text-emerald-600" />
                      Examiner's Mark Allocation Rubric ({selectedMarks} Marks):
                    </span>
                    <div className="space-y-2">
                      {marksGuide.markingRubric.map((r, rIdx) => (
                        <div key={rIdx} className="flex justify-between items-center text-xs py-1.5 px-3 rounded-xl bg-white border border-slate-200/80">
                          <span className="text-slate-700 font-semibold">{r.component}</span>
                          <span className="font-extrabold text-amber-800 bg-amber-50 px-2.5 py-0.5 rounded-lg border border-amber-200">
                            {r.marks} Mark{r.marks > 1 ? 's' : ''}
                          </span>
                        </div>
                      ))}
                    </div>
                  </div>

                  {/* Must-Include Checklist */}
                  <div className="p-5 rounded-3xl bg-white border border-slate-200 space-y-3">
                    <span className="text-xs font-black text-slate-800 uppercase tracking-wider block">
                      Must-Include Checklist for Full Marks:
                    </span>
                    <div className="space-y-1.5">
                      {marksGuide.keyChecklist.map((item, idx) => (
                        <div key={idx} className="flex items-center gap-2 text-xs text-slate-700 font-medium">
                          <CheckCircle className="w-4 h-4 text-teal-600 shrink-0" />
                          <span>{item}</span>
                        </div>
                      ))}
                    </div>
                  </div>

                  {/* Model Answer Structure */}
                  <div className="p-5 rounded-3xl bg-slate-900 text-slate-100 shadow-md space-y-3">
                    <span className="text-xs font-black text-amber-300 uppercase tracking-wider block">
                      Formatted High-Scoring Model Answer Structure:
                    </span>
                    <div className="text-xs text-slate-200 leading-relaxed font-sans whitespace-pre-line bg-slate-800/80 p-4 rounded-2xl border border-slate-700 font-medium">
                      {marksGuide.modelAnswer}
                    </div>
                  </div>
                </div>
              ) : null}
            </div>
          )}
        </div>

        {/* ================= RIGHT SIDE: VISUAL INTELLIGENCE ENGINE ================= */}
        <div className="lg:col-span-5 h-full">
          {lesson?.visual ? (
            <VisualSimulation
              visual={lesson.visual}
              activeStep={activeVisualStep}
              onStepSelect={setActiveVisualStep}
            />
          ) : (
            <div className="bg-white rounded-3xl p-8 border border-slate-200 text-center text-slate-400">
              Visual simulation loading...
            </div>
          )}
        </div>
      </div>
    </div>
  );
};
