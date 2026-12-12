import React, { useState, useEffect, useRef } from 'react';
import { QuizData, QuizResult, LanguageCode } from '../../types';
import { api } from '../../api';
import { voiceEngine } from '../../utils/voiceEngine';
import {
  Award,
  CheckCircle2,
  XCircle,
  HelpCircle,
  AlertTriangle,
  RotateCcw,
  ArrowRight,
  Sparkles,
  RefreshCw,
  BookOpen,
  Mic,
  Volume2,
  VolumeX,
  Languages
} from 'lucide-react';

interface AssessmentViewProps {
  initialTopic: string;
  initialSubject?: string;
  initialDocId?: string | null;
  language?: LanguageCode;
  voiceSpeed?: number;
  userId?: string;
  onReteachInWorkspace: (topic: string, subject: string) => void;
}

export const AssessmentView: React.FC<AssessmentViewProps> = ({
  initialTopic,
  initialSubject = 'General Academics',
  initialDocId = null,
  language = 'en',
  voiceSpeed = 1.0,
  userId = 'guest',
  onReteachInWorkspace
}) => {
  const [topic, setTopic] = useState<string>(initialTopic || "");
  const [subject, setSubject] = useState<string>(initialSubject);
  const [quizLanguage, setQuizLanguage] = useState<LanguageCode>(language);
  const [quizData, setQuizData] = useState<QuizData | null>(null);
  const [selectedAnswers, setSelectedAnswers] = useState<Record<string, number>>({});
  const [quizResult, setQuizResult] = useState<QuizResult | null>(null);
  const [isLoading, setIsLoading] = useState<boolean>(true);
  const [isSubmitting, setIsSubmitting] = useState<boolean>(false);

  // Voice Interaction State
  const [isSpeakingQuestion, setIsSpeakingQuestion] = useState<boolean>(false);
  const [isVoiceListening, setIsVoiceListening] = useState<boolean>(false);
  const [activeVoiceQuestionId, setActiveVoiceQuestionId] = useState<string | null>(null);
  const [voiceHeardText, setVoiceHeardText] = useState<string>('');
  const [autoReadVoice, setAutoReadVoice] = useState<boolean>(true);
  const recognitionRef = useRef<any>(null);
  const quizReqIdRef = useRef<number>(0);

  const languagesList: Array<{ code: LanguageCode; label: string; native: string }> = [
    { code: 'kn', label: 'Kannada', native: 'ಕನ್ನಡ' },
    { code: 'en', label: 'English', native: 'English' },
    { code: 'hi', label: 'Hindi', native: 'हिन्दी' },
    { code: 'te', label: 'Telugu', native: 'తెలుగు' }
  ];

  const localeMap: Record<LanguageCode, string> = {
    kn: 'kn-IN',
    hi: 'hi-IN',
    te: 'te-IN',
    en: 'en-IN'
  };

  const loadQuiz = async (overrideLang?: LanguageCode) => {
    const reqId = ++quizReqIdRef.current;
    const targetLang = overrideLang || quizLanguage;
    setIsLoading(true);
    setQuizResult(null);
    setSelectedAnswers({});
    setVoiceHeardText('');
    voiceEngine.stop();
    setIsSpeakingQuestion(false);

    try {
      const data = await api.getQuiz(topic, subject, targetLang, initialDocId, userId);
      if (reqId !== quizReqIdRef.current) return;
      setQuizData(data);
    } catch (err) {
      console.error("Quiz load err:", err);
    } finally {
      if (reqId === quizReqIdRef.current) {
        setIsLoading(false);
      }
    }
  };

  useEffect(() => {
    setTopic(initialTopic || "");
    setSubject(initialSubject || "General Academics");
  }, [initialTopic, initialSubject, initialDocId]);

  useEffect(() => {
    if (language && language !== quizLanguage) {
      setQuizLanguage(language);
    }
  }, [language]);

  useEffect(() => {
    loadQuiz(quizLanguage);
  }, [topic, subject, quizLanguage, initialDocId, userId]);

  // Read first question aloud when quiz loads
  useEffect(() => {
    if (quizData && quizData.questions.length > 0 && autoReadVoice && !quizResult) {
      speakQuestion(quizData.questions[0], 1);
    }
    return () => {
      voiceEngine.stop();
    };
  }, [quizData]);

  const speakQuestion = (q: any, qNum: number) => {
    voiceEngine.stop();

    let cleanText = '';
    if (quizLanguage === 'kn') {
      cleanText = `ಪ್ರಶ್ನೆ ${qNum}: ${q.question}. ಆಯ್ಕೆ ಎ: ${q.options[0]}. ಆಯ್ಕೆ ಬಿ: ${q.options[1]}. ಆಯ್ಕೆ ಸಿ: ${q.options[2] || ''}. ಆಯ್ಕೆ ಡಿ: ${q.options[3] || ''}. ದಯವಿಟ್ಟು ನಿಮ್ಮ ಉತ್ತರವನ್ನು ಹೇಳಿ.`;
    } else if (quizLanguage === 'te') {
      cleanText = `ప్రశ్న ${qNum}: ${q.question}. ఆప్షన్ ఎ: ${q.options[0]}. ఆప్షన్ బి: ${q.options[1]}. ఆప్షన్ సి: ${q.options[2] || ''}. ఆప్షన్ డి: ${q.options[3] || ''}. దయచేసి సమాధానం చెప్పండి.`;
    } else if (quizLanguage === 'hi') {
      cleanText = `प्रश्न ${qNum}: ${q.question}. विकल्प ए: ${q.options[0]}. विकल्प बी: ${q.options[1]}. विकल्प सी: ${q.options[2] || ''}. विकल्प डी: ${q.options[3] || ''}. कृपया अपना उत्तर बोलें।`;
    } else {
      cleanText = `Question ${qNum}: ${q.question}. Option A: ${q.options[0]}. Option B: ${q.options[1]}. Option C: ${q.options[2] || ''}. Option D: ${q.options[3] || ''}. Please speak your answer.`;
    }

    voiceEngine.speakSegments(
      [{ text: cleanText, language: quizLanguage, speed: voiceSpeed || 0.95 }],
      {
        onStart: () => setIsSpeakingQuestion(true),
        onEnd: () => setIsSpeakingQuestion(false),
      }
    );
  };

  const stopAudio = () => {
    voiceEngine.stop();
    setIsSpeakingQuestion(false);
  };

  // Voice-First Answer Input in Chosen Language
  const startVoiceAnswer = (questionId: string) => {
    stopAudio();
    const SpeechRecognition = (window as any).SpeechRecognition || (window as any).webkitSpeechRecognition;
    if (!SpeechRecognition) {
      alert("Speech recognition is not supported in this browser. Please click the option directly.");
      return;
    }

    if (isVoiceListening) {
      if (recognitionRef.current) recognitionRef.current.stop();
      setIsVoiceListening(false);
      return;
    }

    const rec = new SpeechRecognition();
    rec.lang = localeMap[quizLanguage] || 'en-IN';
    rec.interimResults = true;

    setActiveVoiceQuestionId(questionId);
    setIsVoiceListening(true);
    setVoiceHeardText(
      quizLanguage === 'kn' ? 'ನಿಮ್ಮ ಉತ್ತರವನ್ನು ಆಲಿಸಲಾಗುತ್ತಿದೆ...' :
      quizLanguage === 'te' ? 'మీ సమాధానం వింటున్నాము...' :
      quizLanguage === 'hi' ? 'आपका उत्तर सुन रहे हैं...' :
      'Listening for your answer...'
    );

    rec.onresult = (e: any) => {
      let t = '';
      for (let i = 0; i < e.results.length; i++) {
        t += e.results[i][0].transcript;
      }
      setVoiceHeardText(t);

      const tLow = t.toLowerCase();
      let matchedIdx = -1;

      // Kannada recognition
      if (tLow.includes('ಆಯ್ಕೆ ಎ') || tLow.includes('ಮೊದಲ') || tLow === 'a' || tLow.includes('option a') || tLow.includes('first')) {
        matchedIdx = 0;
      } else if (tLow.includes('ಆಯ್ಕೆ ಬಿ') || tLow.includes('ಎರಡನೇ') || tLow === 'b' || tLow.includes('option b') || tLow.includes('second')) {
        matchedIdx = 1;
      } else if (tLow.includes('ಆಯ್ಕೆ ಸಿ') || tLow.includes('ಮೂರನೇ') || tLow === 'c' || tLow.includes('option c') || tLow.includes('third')) {
        matchedIdx = 2;
      } else if (tLow.includes('ಆಯ್ಕೆ ಡಿ') || tLow.includes('ನಾಲ್ಕನೇ') || tLow === 'd' || tLow.includes('option d') || tLow.includes('fourth')) {
        matchedIdx = 3;
      }
      // Telugu recognition
      else if (tLow.includes('ఆప్షన్ ఎ') || tLow.includes('మొదటి') || tLow.includes('ఆప్షన్ 1')) {
        matchedIdx = 0;
      } else if (tLow.includes('ఆప్షన్ బి') || tLow.includes('రెండవ') || tLow.includes('ఆప్షన్ 2')) {
        matchedIdx = 1;
      } else if (tLow.includes('ఆప్షన్ సి') || tLow.includes('మూడవ') || tLow.includes('ఆప్షన్ 3')) {
        matchedIdx = 2;
      } else if (tLow.includes('ఆప్షన్ డి') || tLow.includes('నాల్గవ') || tLow.includes('ఆప్షన్ 4')) {
        matchedIdx = 3;
      }
      // Hindi recognition
      else if (tLow.includes('विकल्प ए') || tLow.includes('पहला') || tLow.includes('विकल्प 1')) {
        matchedIdx = 0;
      } else if (tLow.includes('विकल्प बी') || tLow.includes('दूसरा') || tLow.includes('विकल्प 2')) {
        matchedIdx = 1;
      } else if (tLow.includes('विकल्प सी') || tLow.includes('तीसरा') || tLow.includes('विकल्प 3')) {
        matchedIdx = 2;
      } else if (tLow.includes('विकल्प डी') || tLow.includes('चौथा') || tLow.includes('विकल्प 4')) {
        matchedIdx = 3;
      } else {
        // Keyword match against options
        const currentQ = quizData?.questions.find(q => q.id === questionId);
        if (currentQ) {
          currentQ.options.forEach((opt, idx) => {
            const optWords = opt.toLowerCase().split(' ');
            if (optWords.some(w => w.length > 2 && tLow.includes(w))) {
              matchedIdx = idx;
            }
          });
        }
      }

      if (matchedIdx !== -1) {
        setSelectedAnswers(prev => ({ ...prev, [questionId]: matchedIdx }));
      }
    };

    rec.onerror = () => setIsVoiceListening(false);
    rec.onend = () => setIsVoiceListening(false);

    rec.start();
    recognitionRef.current = rec;
  };

  const handleSelectOption = (questionId: string, optionIdx: number) => {
    if (quizResult) return;
    setSelectedAnswers(prev => ({ ...prev, [questionId]: optionIdx }));
  };

  const handleSubmitQuiz = async () => {
    if (!quizData) return;
    setIsSubmitting(true);
    try {
      const res = await api.evaluateQuiz({
        user_id: userId,
        topic: quizData.topic,
        subject: quizData.subject,
        questions: quizData.questions,
        student_answers: selectedAnswers,
        language: quizLanguage
      });
      setQuizResult(res);

      // Speak feedback in the chosen language!
      const currentLocale = localeMap[quizLanguage] || 'en-IN';
      let spokenSummary = '';
      if (quizLanguage === 'kn') {
        spokenSummary = `ರಸಪ್ರಶ್ನೆ ಪೂರ್ಣಗೊಂಡಿದೆ! ನಿಮ್ಮ ಅಂಕ: ${res.totalQuestions} ರಲ್ಲಿ ${res.score}. ${res.feedback}`;
      } else if (quizLanguage === 'te') {
        spokenSummary = `క్విజ్ పూర్తయింది! మీ స్కోరు: ${res.totalQuestions} కి ${res.score}. ${res.feedback}`;
      } else if (quizLanguage === 'hi') {
        spokenSummary = `प्रश्नोत्तरी पूरी हुई! आपका स्कोर: ${res.totalQuestions} में से ${res.score}। ${res.feedback}`;
      } else {
        spokenSummary = `Quiz completed! Your score is ${res.score} out of ${res.totalQuestions}. ${res.feedback}`;
      }

      voiceEngine.speakSegments([
        { text: spokenSummary, language: quizLanguage, speed: voiceSpeed || 0.95 }
      ]);
    } catch (err) {
      console.error("Evaluation err:", err);
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <div className="max-w-4xl mx-auto px-4 sm:px-6 py-8 space-y-6 animate-in fade-in duration-300">
      {/* Assessment Liquid Glass Header */}
      <div className="glass-card p-6 sm:p-8 flex flex-col sm:flex-row sm:items-center justify-between gap-5">
        <div>
          <div className="flex items-center gap-2">
            <span className="text-xs font-black text-primary-700 uppercase tracking-wider bg-indigo-50 px-3 py-1 rounded-full border border-indigo-200 shadow-2xs">
              {quizLanguage === 'kn' ? 'ಧ್ವನಿ ಆಧಾರಿತ ಮೌಲ್ಯಮಾಪನ' : quizLanguage === 'te' ? 'వాయిస్ అసెస్‌మెంట్' : quizLanguage === 'hi' ? 'ध्वनि-आधारित मूल्यांकन' : 'Voice-First Assessment'}
            </span>
            <span className="text-xs text-slate-400 font-semibold">• {quizLanguage.toUpperCase()}</span>
          </div>
          <h1 className="text-2xl sm:text-3xl font-black text-slate-900 mt-1.5">
            {quizLanguage === 'kn' ? 'ಪರಿಕಲ್ಪನಾತ್ಮಕ ರಸಪ್ರಶ್ನೆ' : quizLanguage === 'te' ? 'కాన్సెప్ట్ క్విజ్' : quizLanguage === 'hi' ? 'संकल्पनात्मक प्रश्नोत्तरी' : 'Voice Conceptual Quiz'}
          </h1>
          <p className="text-xs sm:text-sm text-slate-500 mt-0.5">
            {topic || 'Select a lesson or study material first'} ({subject})
          </p>
        </div>

        <div className="flex items-center gap-3 flex-wrap">
          {/* Dedicated Language Selector for Assessment */}
          <div className="flex items-center bg-slate-100 p-1 rounded-2xl border border-slate-200 shadow-inner">
            {languagesList.map(l => (
              <button
                key={l.code}
                onClick={() => setQuizLanguage(l.code)}
                className={`px-3 py-1.5 rounded-xl text-xs font-black transition-all ${
                  quizLanguage === l.code
                    ? 'bg-teal-700 text-white shadow-xs scale-102'
                    : 'text-slate-600 hover:text-slate-900'
                }`}
                title={`Switch assessment to ${l.label}`}
              >
                {l.native}
              </button>
            ))}
          </div>

          {/* Auto Read Voice Toggle */}
          <button
            onClick={() => {
              if (autoReadVoice) stopAudio();
              setAutoReadVoice(!autoReadVoice);
            }}
            className={`px-3 py-1.5 rounded-xl text-xs font-bold transition-all flex items-center gap-1.5 border shadow-2xs ${
              autoReadVoice
                ? 'bg-emerald-50 text-emerald-800 border-emerald-300'
                : 'bg-slate-100 text-slate-500 border-slate-200'
            }`}
            title="Toggle automatic question voice read"
          >
            {autoReadVoice ? <Volume2 className="w-3.5 h-3.5 text-emerald-600" /> : <VolumeX className="w-3.5 h-3.5" />}
            <span>Voice: {autoReadVoice ? 'ON' : 'OFF'}</span>
          </button>

          <button
            onClick={() => loadQuiz(quizLanguage)}
            className="p-2 rounded-xl border border-slate-200 hover:bg-slate-50 text-slate-600 transition-colors"
            title="Refresh questions"
          >
            <RotateCcw className="w-4 h-4" />
          </button>
        </div>
      </div>

      {isLoading ? (
        <div className="py-20 text-center">
          <RefreshCw className="w-8 h-8 text-brand-600 animate-spin mx-auto mb-2" />
          <p className="text-xs text-slate-500 font-bold">
            {quizLanguage === 'kn' ? 'ಕನ್ನಡದಲ್ಲಿ ಪ್ರಶ್ನೆಗಳನ್ನು ಸಿದ್ಧಪಡಿಸಲಾಗುತ್ತಿದೆ...' :
             quizLanguage === 'te' ? 'తెలుగులో ప్రశ్నలు సిద్ధం చేస్తున్నాము...' :
             quizLanguage === 'hi' ? 'हिंदी में प्रश्न तैयार किए जा रहे हैं...' :
             'Synthesizing adaptive questions...'}
          </p>
        </div>
      ) : quizData ? (
        <div className="space-y-6">
          {/* Questions List */}
          {quizData.questions.map((q, qIdx) => {
            const resultItem = quizResult?.detailedResults?.find(r => r.questionId === q.id);
            const isThisListening = isVoiceListening && activeVoiceQuestionId === q.id;

            return (
              <div
                key={q.id}
                className={`bg-white rounded-3xl p-6 sm:p-8 border transition-all ${
                  resultItem
                    ? resultItem.isCorrect
                      ? 'border-emerald-400 bg-emerald-50/20 shadow-xs'
                      : 'border-rose-400 bg-rose-50/20 shadow-xs'
                    : 'border-slate-200/90 shadow-sm'
                }`}
              >
                {/* Question Header & Voice Speaker */}
                <div className="flex items-center justify-between gap-2 mb-3">
                  <div className="flex items-center gap-2">
                    <span className="text-xs font-black text-slate-400 uppercase tracking-wider">
                      {quizLanguage === 'kn' ? `ಪ್ರಶ್ನೆ ${qIdx + 1} / ${quizData.questions.length}` :
                       quizLanguage === 'te' ? `ప్రశ్న ${qIdx + 1} / ${quizData.questions.length}` :
                       quizLanguage === 'hi' ? `प्रश्न ${qIdx + 1} / ${quizData.questions.length}` :
                       `Question ${qIdx + 1} of ${quizData.questions.length}`}
                    </span>
                    {/* Speak Question Button */}
                    <button
                      onClick={() => isSpeakingQuestion ? stopAudio() : speakQuestion(q, qIdx + 1)}
                      className="p-1.5 rounded-lg bg-teal-50 hover:bg-teal-100 text-teal-800 transition-colors shadow-2xs"
                      title="Read question aloud in chosen language"
                    >
                      {isSpeakingQuestion ? <VolumeX className="w-3.5 h-3.5 text-teal-700" /> : <Volume2 className="w-3.5 h-3.5 text-teal-700" />}
                    </button>
                  </div>

                  {resultItem && (
                    <span className={`text-xs font-bold px-3 py-1 rounded-full flex items-center gap-1.5 ${
                      resultItem.isCorrect ? 'bg-emerald-100 text-emerald-800' : 'bg-rose-100 text-rose-800'
                    }`}>
                      {resultItem.isCorrect ? <CheckCircle2 className="w-3.5 h-3.5" /> : <XCircle className="w-3.5 h-3.5" />}
                      {resultItem.isCorrect ?
                        (quizLanguage === 'kn' ? 'ಸರಿಯಾದ ಉತ್ತರ' : quizLanguage === 'te' ? 'సరైన సమాధానం' : quizLanguage === 'hi' ? 'सही उत्तर' : 'Mastered') :
                        (quizLanguage === 'kn' ? 'ಪುನರಾವರ್ತನೆ ಅಗತ್ಯ' : quizLanguage === 'te' ? 'సమీక్ష అవసరం' : quizLanguage === 'hi' ? 'समीक्षा आवश्यक' : 'Needs Review')}
                    </span>
                  )}
                </div>

                <h3 className="text-base sm:text-lg font-black text-slate-900 leading-snug">
                  {q.question}
                </h3>

                {/* Voice Answering Bar */}
                {!quizResult && (
                  <div className="mt-4 p-3 bg-slate-50/90 rounded-2xl border border-slate-200 flex flex-wrap items-center justify-between gap-3">
                    <button
                      type="button"
                      onClick={() => startVoiceAnswer(q.id)}
                      className={`flex items-center gap-2 px-4 py-2 rounded-xl text-xs font-black transition-all shadow-xs ${
                        isThisListening
                          ? 'bg-rose-500 text-white animate-pulse'
                          : 'bg-white hover:bg-teal-50 text-teal-800 border border-teal-200'
                      }`}
                    >
                      <Mic className="w-4 h-4 text-teal-600" />
                      <span>
                        {isThisListening ?
                          (quizLanguage === 'kn' ? 'ಆಲಿಸಲಾಗುತ್ತಿದೆ (ಆಯ್ಕೆ ಎ / ಬಿ / ಸಿ / ಡಿ ಹೇಳಿ)...' :
                           quizLanguage === 'te' ? 'వింటున్నాము (ఆప్షన్ ఎ / బి చెప్పండి)...' :
                           quizLanguage === 'hi' ? 'सुन रहे हैं (विकल्प ए / बी बोलें)...' :
                           'Listening (Say Option A/B/C/D)...') :
                          (quizLanguage === 'kn' ? 'ಧ್ವನಿ ಮೂಲಕ ಉತ್ತರಿಸಿ (Voice Answer)' :
                           quizLanguage === 'te' ? 'వాయిస్ ద్వారా సమాధానం చెప్పండి' :
                           quizLanguage === 'hi' ? 'आवाज़ द्वारा उत्तर दें' :
                           'Answer by Voice')}
                      </span>
                    </button>

                    {isThisListening && voiceHeardText && (
                      <span className="text-xs italic text-teal-900 font-extrabold truncate max-w-xs">
                        "{voiceHeardText}"
                      </span>
                    )}

                    <span className="text-[11px] text-slate-400 font-semibold">
                      {quizLanguage === 'kn' ? 'ಧ್ವನಿಯ ಮೂಲಕ ಹೇಳಿ ಅಥವಾ ಕೆಳಗೆ ಆಯ್ಕೆಮಾಡಿ' :
                       quizLanguage === 'te' ? 'వాయిస్ ద్వారా చెప్పండి లేదా క్లిక్ చేయండి' :
                       quizLanguage === 'hi' ? 'आवाज़ से बोलें या नीचे क्लिक करें' :
                       'Speak answer or click option'}
                    </span>
                  </div>
                )}

                {/* Multiple Choice Options */}
                <div className="mt-4 space-y-2.5">
                  {q.options.map((opt, optIdx) => {
                    const isSelected = selectedAnswers[q.id] === optIdx;
                    const isCorrect = q.correctAnswerIndex === optIdx;

                    let optionStyle = 'border-slate-200 hover:border-slate-300 hover:bg-slate-50 text-slate-700';
                    if (isSelected && !quizResult) {
                      optionStyle = 'border-brand-500 bg-brand-50 text-brand-900 font-bold shadow-2xs';
                    } else if (quizResult) {
                      if (isCorrect) {
                        optionStyle = 'border-emerald-500 bg-emerald-50 text-emerald-900 font-bold';
                      } else if (isSelected && !isCorrect) {
                        optionStyle = 'border-rose-500 bg-rose-50 text-rose-900 font-medium line-through opacity-80';
                      } else {
                        optionStyle = 'border-slate-200 text-slate-400 opacity-60';
                      }
                    }

                    return (
                      <button
                        key={optIdx}
                        disabled={!!quizResult}
                        onClick={() => handleSelectOption(q.id, optIdx)}
                        className={`w-full p-3.5 rounded-2xl border text-left text-xs sm:text-sm transition-all flex items-start gap-3 ${optionStyle}`}
                      >
                        <span className={`w-5 h-5 rounded-full flex items-center justify-center shrink-0 text-xs font-black border ${
                          isSelected ? 'bg-brand-600 text-white border-brand-600' : 'border-slate-300 text-slate-500'
                        }`}>
                          {String.fromCharCode(65 + optIdx)}
                        </span>
                        <span className="leading-relaxed font-medium">{opt}</span>
                      </button>
                    );
                  })}
                </div>

                {/* Post-submission Conceptual Breakdown in Chosen Language */}
                {resultItem && (
                  <div className="mt-5 pt-4 border-t border-slate-200/80 space-y-2.5">
                    <div className="text-xs font-black text-slate-700 flex items-center gap-1.5">
                      <HelpCircle className="w-3.5 h-3.5 text-teal-600" />
                      <span>{quizLanguage === 'kn' ? 'ಪರಿಕಲ್ಪನಾತ್ಮಕ ವಿವರಣೆ:' : quizLanguage === 'te' ? 'కాన్సెప్ట్ వివరణ:' : quizLanguage === 'hi' ? 'संकल्पनात्मक विवरण:' : 'Conceptual Breakdown:'}</span>
                    </div>
                    <p className="text-xs sm:text-sm text-slate-600 leading-relaxed font-medium">
                      {resultItem.explanation}
                    </p>

                    {resultItem.misconception && (
                      <div className="p-3.5 rounded-2xl bg-amber-50 border border-amber-200 text-xs text-amber-950 font-medium flex items-start gap-2.5 mt-2 shadow-2xs">
                        <AlertTriangle className="w-4 h-4 text-amber-600 shrink-0 mt-0.5" />
                        <div>
                          <span className="font-black text-amber-900">
                            {quizLanguage === 'kn' ? 'ಪತ್ತೆಯಾದ ತಪ್ಪು ತಿಳುವಳಿಕೆ: ' : quizLanguage === 'te' ? 'తప్పు అవగాహన: ' : quizLanguage === 'hi' ? 'पहचानी गई भ्रांति: ' : 'Detected Misconception: '}
                          </span>
                          {resultItem.misconception}
                        </div>
                      </div>
                    )}
                  </div>
                )}
              </div>
            );
          })}

          {/* Submission / Results Card */}
          {!quizResult ? (
            <div className="pt-2 flex justify-end">
              <button
                onClick={handleSubmitQuiz}
                disabled={Object.keys(selectedAnswers).length < quizData.questions.length || isSubmitting}
                className="px-8 py-3.5 rounded-2xl bg-gradient-to-r from-teal-700 to-brand-600 hover:from-teal-800 hover:to-brand-700 disabled:opacity-50 text-white font-black text-sm shadow-md transition-all flex items-center gap-2 hover:scale-102"
              >
                <span>
                  {isSubmitting ?
                    (quizLanguage === 'kn' ? 'ಮೌಲ್ಯಮಾಪನ ಮಾಡಲಾಗುತ್ತಿದೆ...' : 'Evaluating...') :
                    (quizLanguage === 'kn' ? 'ಉತ್ತರ ಸಲ್ಲಿಸಿ ಪರಿಶೀಲಿಸಿ' : quizLanguage === 'te' ? 'సబ్మిట్ చేయండి' : quizLanguage === 'hi' ? 'उत्तर जमा करें' : 'Submit & Check Conceptual Understanding')}
                </span>
                <Award className="w-4 h-4" />
              </button>
            </div>
          ) : (
            <div className="bg-white rounded-3xl p-6 sm:p-8 border border-slate-200 shadow-sm text-center space-y-4">
              <div className="w-16 h-16 rounded-full bg-brand-100 text-brand-700 mx-auto flex items-center justify-center font-black text-2xl shadow-inner">
                {quizResult.percentage}%
              </div>
              <h2 className="text-2xl font-black text-slate-900">
                {quizLanguage === 'kn' ? `ಅಂಕ: ${quizResult.totalQuestions} ರಲ್ಲಿ ${quizResult.score}` :
                 quizLanguage === 'te' ? `స్కోరు: ${quizResult.totalQuestions} కి ${quizResult.score}` :
                 quizLanguage === 'hi' ? `स्कोर: ${quizResult.totalQuestions} में से ${quizResult.score}` :
                 `Score: ${quizResult.score} / ${quizResult.totalQuestions}`}
              </h2>
              <p className="text-xs sm:text-sm text-slate-600 max-w-lg mx-auto leading-relaxed font-semibold">
                {quizResult.feedback}
              </p>

              <div className="pt-4 flex flex-wrap items-center justify-center gap-3">
                <button
                  onClick={() => loadQuiz(quizLanguage)}
                  className="px-5 py-2.5 rounded-xl border border-slate-200 hover:bg-slate-50 font-bold text-xs text-slate-700 transition-colors"
                >
                  {quizLanguage === 'kn' ? 'ಮತ್ತೊಂದು ರಸಪ್ರಶ್ನೆ ತೆಗೆದುಕೊಳ್ಳಿ' : 'Try Another Quiz'}
                </button>
                <button
                  onClick={() => onReteachInWorkspace(topic, subject)}
                  className="px-6 py-2.5 rounded-xl bg-brand-600 hover:bg-brand-700 text-white font-black text-xs transition-colors flex items-center gap-1.5 shadow-sm"
                >
                  <BookOpen className="w-4 h-4" />
                  <span>{quizLanguage === 'kn' ? 'ಕಾರ್ಯಕ್ಷೇತ್ರದಲ್ಲಿ ಕಲಿಯಿರಿ' : 'Review in AI Workspace'}</span>
                </button>
              </div>
            </div>
          )}
        </div>
      ) : null}
    </div>
  );
};
