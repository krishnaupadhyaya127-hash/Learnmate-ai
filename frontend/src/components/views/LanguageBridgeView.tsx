import React, { useState, useEffect, useRef } from 'react';
import { LanguageBridgeData, LanguageCode } from '../../types';
import { api } from '../../api';
import {
  Languages,
  BookOpen,
  ArrowRight,
  Sparkles,
  Volume2,
  VolumeX,
  CheckCircle,
  HelpCircle,
  RefreshCw,
  Play,
  Square
} from 'lucide-react';

interface LanguageBridgeViewProps {
  initialTopic: string;
  regionalLanguage: LanguageCode;
  onStudyInWorkspace: (topic: string) => void;
}

export const LanguageBridgeView: React.FC<LanguageBridgeViewProps> = ({
  initialTopic,
  regionalLanguage = 'kn',
  onStudyInWorkspace
}) => {
  const [topic, setTopic] = useState<string>(initialTopic || "Newton's Laws of Motion");
  const [lang, setLang] = useState<LanguageCode>(regionalLanguage === 'en' ? 'kn' : regionalLanguage);
  const [bridgeData, setBridgeData] = useState<LanguageBridgeData | null>(null);
  const [isLoading, setIsLoading] = useState<boolean>(true);

  // Audio State: One single master player for the entire bilingual lesson
  const [isPlayingDualLesson, setIsPlayingDualLesson] = useState<boolean>(false);
  const [activeSpeechPhase, setActiveSpeechPhase] = useState<string>('');
  const stopRequestedRef = useRef<boolean>(false);

  const loadBridge = async () => {
    setIsLoading(true);
    stopAllAudio();
    try {
      const data = await api.getLanguageBridge(topic, lang);
      setBridgeData(data);
    } catch (err) {
      console.error("Bridge load err:", err);
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    loadBridge();
  }, [topic, lang]);

  const stopAllAudio = () => {
    stopRequestedRef.current = true;
    window.speechSynthesis.cancel();
    setIsPlayingDualLesson(false);
    setActiveSpeechPhase('');
  };

  // Play Complete Bilingual Lesson (Explains all words in both languages AND content below)
  const playCompleteBilingualLesson = () => {
    if (isPlayingDualLesson) {
      stopAllAudio();
      return;
    }

    if (!bridgeData) return;

    window.speechSynthesis.cancel();
    stopRequestedRef.current = false;
    setIsPlayingDualLesson(true);

    const regionalLocale = lang === 'kn' ? 'kn-IN' : lang === 'te' ? 'te-IN' : 'hi-IN';
    const terms = bridgeData.bilingualGlossary || [];
    const templates = bridgeData.sentenceTemplates || [];

    // Construct sequential speech queue
    const speechQueue: Array<{ text: string; lang: string; rate: number; label: string }> = [];

    // Intro
    speechQueue.push({
      text: `Welcome to the bilingual learning bridge for ${topic}. Let us explore the technical terms in both languages, followed by academic exam sentence structures.`,
      lang: 'en-IN',
      rate: 0.95,
      label: 'Introduction'
    });

    // All Terms in Both Languages
    terms.forEach((item, idx) => {
      // 1. Regional word
      const regionalClean = item.regional.replace(/\(.*?\)/g, '').trim();
      speechQueue.push({
        text: `Term ${idx + 1}: ${regionalClean}`,
        lang: regionalLocale,
        rate: 0.9,
        label: `Vocabulary: ${regionalClean}`
      });
      // 2. Academic English translation and definition
      speechQueue.push({
        text: `In Academic English, this is: ${item.english}. Meaning: ${item.definition}`,
        lang: 'en-IN',
        rate: 0.95,
        label: `English Conversion: ${item.english}`
      });
    });

    // Content Below: Sentence Templates
    speechQueue.push({
      text: `Now, let us examine the academic English sentence structures to use in your examinations.`,
      lang: 'en-IN',
      rate: 0.95,
      label: 'Exam Writing Structures'
    });

    templates.forEach((tmpl, tIdx) => {
      speechQueue.push({
        text: `Structure ${tIdx + 1}: ${tmpl.purpose}. The format is: ${tmpl.pattern}. For example: ${tmpl.example}`,
        lang: 'en-IN',
        rate: 0.95,
        label: `Exam Template: ${tmpl.purpose}`
      });
    });

    speechQueue.push({
      text: `You have completed the bilingual lesson. You are now ready to practice explaining this concept in your examinations!`,
      lang: 'en-IN',
      rate: 0.95,
      label: 'Lesson Completed'
    });

    // Execute sequential playback
    let currentIdx = 0;
    const playNext = () => {
      if (stopRequestedRef.current || currentIdx >= speechQueue.length) {
        setIsPlayingDualLesson(false);
        setActiveSpeechPhase('');
        return;
      }

      const item = speechQueue[currentIdx];
      setActiveSpeechPhase(item.label);

      const utterance = new SpeechSynthesisUtterance(item.text);
      utterance.lang = item.lang;
      utterance.rate = item.rate;

      utterance.onend = () => {
        if (!stopRequestedRef.current) {
          currentIdx++;
          setTimeout(playNext, 400);
        }
      };

      utterance.onerror = () => {
        setIsPlayingDualLesson(false);
        setActiveSpeechPhase('');
      };

      window.speechSynthesis.speak(utterance);
    };

    playNext();
  };

  return (
    <div className="max-w-4xl mx-auto px-4 sm:px-6 py-8 space-y-6 animate-in fade-in duration-300">
      {/* Top Banner / Master Audio Bar */}
      <div className="bg-gradient-to-r from-amber-600 via-orange-600 to-amber-700 rounded-3xl p-6 sm:p-8 text-white shadow-xl border border-amber-500/40">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-5">
          <div className="space-y-1 max-w-xl">
            <span className="text-[10px] font-black uppercase tracking-widest bg-black/20 px-3 py-1 rounded-full border border-white/20">
              Language Bridge Engine
            </span>
            <h1 className="text-2xl sm:text-3xl font-black tracking-tight mt-1">
              Bilingual Audio Lesson: {topic}
            </h1>
            <p className="text-xs sm:text-sm text-amber-100 font-medium">
              Understand comfortably in your mother tongue, then hear the full bilingual lesson in academic English.
            </p>
          </div>

          {/* Regional Language Switcher */}
          <div className="flex items-center gap-1 bg-black/25 p-1 rounded-2xl border border-white/20 self-start sm:self-auto shrink-0">
            {[
              { code: 'kn', label: 'ಕನ್ನಡ' },
              { code: 'hi', label: 'हिन्दी' },
              { code: 'te', label: 'తెలుగు' }
            ].map(l => (
              <button
                key={l.code}
                onClick={() => setLang(l.code as LanguageCode)}
                className={`px-3 py-1.5 rounded-xl text-xs font-black transition-all ${
                  lang === l.code ? 'bg-white text-amber-900 shadow-md scale-102' : 'text-white/80 hover:text-white'
                }`}
              >
                {l.label}
              </button>
            ))}
          </div>
        </div>

        {/* Master "Speak Bilingual Lesson" Action Button */}
        <div className="mt-6 pt-5 border-t border-white/20 flex flex-col sm:flex-row sm:items-center justify-between gap-4">
          <button
            onClick={playCompleteBilingualLesson}
            className={`px-8 py-3.5 rounded-2xl font-black text-xs sm:text-sm transition-all flex items-center justify-center gap-2.5 shadow-lg ${
              isPlayingDualLesson
                ? 'bg-rose-500 hover:bg-rose-600 text-white animate-pulse'
                : 'bg-white text-amber-900 hover:bg-amber-50 hover:scale-102 shadow-black/10'
            }`}
          >
            {isPlayingDualLesson ? <Square className="w-4 h-4 fill-current" /> : <Play className="w-4 h-4 fill-current" />}
            <span>{isPlayingDualLesson ? 'Stop Bilingual Lesson' : 'Speak Bilingual Lesson (Both Languages & Content)'}</span>
          </button>

          {/* Status Display when playing */}
          {isPlayingDualLesson && (
            <div className="flex items-center gap-2 text-xs font-bold text-amber-100 bg-black/20 px-4 py-2 rounded-xl border border-white/10 truncate">
              <span className="w-2.5 h-2.5 rounded-full bg-emerald-400 animate-ping"></span>
              <span>Currently Explaining: {activeSpeechPhase}</span>
            </div>
          )}
        </div>
      </div>

      {isLoading ? (
        <div className="py-20 text-center">
          <RefreshCw className="w-8 h-8 text-amber-600 animate-spin mx-auto mb-2" />
          <p className="text-xs text-slate-500 font-bold">Preparing bilingual technical mapping...</p>
        </div>
      ) : bridgeData ? (
        <div className="space-y-6">
          {/* Bilingual Glossary Cards (CLEAN: No individual speaker buttons!) */}
          <div className="bg-white rounded-3xl p-6 sm:p-8 border border-slate-200/90 shadow-sm">
            <div className="mb-4">
              <h2 className="text-lg font-black text-slate-900 flex items-center gap-2">
                <BookOpen className="w-5 h-5 text-amber-600" />
                Technical Vocabulary Mapping
              </h2>
              <p className="text-xs text-slate-500 mt-0.5">
                Regional terms alongside their formal academic English equivalents. Click the Speak Bilingual Lesson button above to hear all terms explained.
              </p>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
              {bridgeData.bilingualGlossary.map((term, idx) => (
                <div
                  key={idx}
                  className="p-5 rounded-3xl bg-amber-50/40 border border-amber-200/80 hover:border-amber-400 hover:shadow-xs transition-all flex flex-col justify-between"
                >
                  <div>
                    <div className="flex items-center justify-between">
                      <span className="text-base font-black text-amber-950">{term.regional}</span>
                      <span className="text-[10px] font-extrabold px-2 py-0.5 rounded-md bg-amber-200/60 text-amber-900">
                        Term {idx + 1}
                      </span>
                    </div>

                    <div className="text-lg font-black text-slate-900 mt-2">
                      {term.english}
                    </div>

                    <p className="text-xs text-slate-600 mt-2 leading-relaxed font-medium">
                      {term.definition}
                    </p>
                  </div>
                </div>
              ))}
            </div>
          </div>

          {/* Academic Sentence Building Templates (CLEAN: No individual speaker buttons!) */}
          <div className="bg-white rounded-3xl p-6 sm:p-8 border border-slate-200/90 shadow-sm space-y-4">
            <div>
              <h2 className="text-lg font-black text-slate-900 flex items-center gap-2">
                <Sparkles className="w-5 h-5 text-amber-600" />
                Academic English Sentence Structures for Exams
              </h2>
              <p className="text-xs text-slate-500 mt-0.5">
                Standard sentence patterns to structure high-scoring answers in examinations.
              </p>
            </div>

            <div className="space-y-4">
              {bridgeData.sentenceTemplates.map(template => (
                <div
                  key={template.id}
                  className="p-5 rounded-2xl bg-slate-50/90 border border-slate-200 space-y-2"
                >
                  <span className="text-xs font-black text-slate-500 uppercase tracking-wider block">
                    Purpose: {template.purpose}
                  </span>
                  <div className="p-3 bg-white rounded-xl border border-slate-200 text-xs font-mono text-slate-800">
                    {template.pattern}
                  </div>
                  <div className="text-xs text-slate-700 leading-relaxed font-medium">
                    <span className="font-extrabold text-amber-900">Exam Example: </span>
                    <span className="italic text-slate-800">"{template.example}"</span>
                  </div>
                </div>
              ))}
            </div>

            <div className="pt-2 flex justify-end">
              <button
                onClick={() => onStudyInWorkspace(topic)}
                className="px-6 py-2.5 rounded-xl bg-amber-600 hover:bg-amber-700 text-white font-black text-xs shadow-md transition-colors flex items-center gap-2 hover:scale-102"
              >
                <span>Practice this Topic in AI Workspace</span>
                <ArrowRight className="w-4 h-4" />
              </button>
            </div>
          </div>
        </div>
      ) : null}
    </div>
  );
};
