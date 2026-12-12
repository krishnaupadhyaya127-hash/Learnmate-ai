import React, { useState, useEffect, useRef } from 'react';
import { Mic, MicOff, Volume2, VolumeX, Pause, Play, RotateCcw, AlertCircle } from 'lucide-react';
import { LanguageCode } from '../../types';
import { voiceEngine } from '../../utils/voiceEngine';

interface VoiceInteractionBarProps {
  language: LanguageCode;
  textToSpeak: string;
  onTranscript: (transcript: string) => void;
  voiceSpeed?: number;
}

export const VoiceInteractionBar: React.FC<VoiceInteractionBarProps> = ({
  language,
  textToSpeak,
  onTranscript,
  voiceSpeed = 1.0
}) => {
  const [isListening, setIsListening] = useState<boolean>(false);
  const [isSpeaking, setIsSpeaking] = useState<boolean>(false);
  const [isPaused, setIsPaused] = useState<boolean>(false);
  const [isLoadingAudio, setIsLoadingAudio] = useState<boolean>(false);
  const [transcriptPreview, setTranscriptPreview] = useState<string>('');
  const [errorMsg, setErrorMsg] = useState<string | null>(null);
  const [speed, setSpeed] = useState<number>(voiceSpeed || 1.0);

  const recognitionRef = useRef<any>(null);
  const audioRef = useRef<HTMLAudioElement | null>(null);
  const audioUrlRef = useRef<string | null>(null);
  const abortRef = useRef<AbortController | null>(null);
  const playGenRef = useRef<number>(0);

  const localeMap: Record<LanguageCode, string> = {
    kn: 'kn-IN',
    hi: 'hi-IN',
    te: 'te-IN',
    en: 'en-IN'
  };

  useEffect(() => {
    setSpeed(voiceSpeed || 1.0);
  }, [voiceSpeed]);

  // Initialize Speech Recognition
  useEffect(() => {
    const SpeechRecognition = (window as any).SpeechRecognition || (window as any).webkitSpeechRecognition;
    if (SpeechRecognition) {
      const recognition = new SpeechRecognition();
      recognition.continuous = false;
      recognition.interimResults = true;
      recognition.lang = localeMap[language] || 'en-IN';

      recognition.onstart = () => {
        setIsListening(true);
        setErrorMsg(null);
        setTranscriptPreview('');
      };

      recognition.onresult = (event: any) => {
        let currentTranscript = '';
        for (let i = event.resultIndex; i < event.results.length; i++) {
          currentTranscript += event.results[i][0].transcript;
        }
        setTranscriptPreview(currentTranscript);
        if (event.results[0].isFinal) {
          onTranscript(currentTranscript);
          setIsListening(false);
        }
      };

      recognition.onerror = (event: any) => {
        console.warn('Speech recognition error:', event.error);
        if (event.error !== 'no-speech') {
          setErrorMsg(`Voice input: ${event.error}. You can also type below.`);
        }
        setIsListening(false);
      };

      recognition.onend = () => {
        setIsListening(false);
      };

      recognitionRef.current = recognition;
    }

    return () => {
      if (recognitionRef.current) {
        recognitionRef.current.abort();
      }
      stopAllAudio();
    };
  }, [language, onTranscript]);

  const stopAllAudio = () => {
    playGenRef.current += 1;
    if (abortRef.current) {
      abortRef.current.abort();
      abortRef.current = null;
    }
    if (audioRef.current) {
      audioRef.current.onended = null;
      audioRef.current.onerror = null;
      audioRef.current.pause();
      audioRef.current = null;
    }
    if (audioUrlRef.current) {
      URL.revokeObjectURL(audioUrlRef.current);
      audioUrlRef.current = null;
    }
    voiceEngine.stop();
    if (typeof window !== 'undefined' && window.speechSynthesis) {
      window.speechSynthesis.cancel();
    }
    setIsSpeaking(false);
    setIsPaused(false);
    setIsLoadingAudio(false);
  };

  const toggleListening = () => {
    if (!recognitionRef.current) {
      setErrorMsg("Speech recognition is not supported in this browser. Please use Google Chrome or Edge, or type your question below.");
      return;
    }

    if (isListening) {
      recognitionRef.current.stop();
      setIsListening(false);
    } else {
      try {
        stopAllAudio();
        recognitionRef.current.lang = localeMap[language] || 'en-IN';
        recognitionRef.current.start();
      } catch (err) {
        console.error("Start speech err:", err);
      }
    }
  };

  const cleanTextForSpeech = (rawText: string) => {
    return rawText
      .replace(/[#*`_>~]/g, '')
      .replace(/\$\$[\s\S]*?\$\$/g, 'mathematical equation')
      .replace(/\$([^\$]+)\$/g, '$1')
      .slice(0, 2200);
  };

  const splitIntoSections = (text: string): string[] => {
    const clean = cleanTextForSpeech(text);
    const sentences = clean.split(/(?<=[.!?।])\s+/).filter(s => s.trim().length > 0);
    const chunks: string[] = [];
    let current = '';
    for (const s of sentences) {
      if (current.length + s.length + 1 <= 550) {
        current = (current + ' ' + s).trim();
      } else {
        if (current) chunks.push(current);
        current = s;
      }
    }
    if (current) chunks.push(current);
    return chunks.length > 0 ? chunks : [clean];
  };

  const playBrowserFallback = (text: string) => {
    window.speechSynthesis.cancel();
    const clean = cleanTextForSpeech(text);
    const utterance = new SpeechSynthesisUtterance(clean);
    const targetLocale = localeMap[language] || 'en-IN';
    utterance.lang = targetLocale;
    utterance.rate = speed;

    // Pick best matching regional voice if available
    const voices = window.speechSynthesis.getVoices();
    const exactVoice = voices.find(v => v.lang.toLowerCase() === targetLocale.toLowerCase()) ||
                       voices.find(v => v.lang.toLowerCase().startsWith(language));
    if (exactVoice) utterance.voice = exactVoice;

    utterance.onstart = () => {
      setIsSpeaking(true);
      setIsPaused(false);
    };
    utterance.onend = () => {
      setIsSpeaking(false);
      setIsPaused(false);
    };
    utterance.onerror = () => {
      setIsSpeaking(false);
      setIsPaused(false);
    };
    window.speechSynthesis.speak(utterance);
  };

  const startSpeaking = async () => {
    if (!textToSpeak) return;
    stopAllAudio();
    const myGen = playGenRef.current;
    const controller = new AbortController();
    abortRef.current = controller;
    setIsLoadingAudio(true);

    const sections = splitIntoSections(textToSpeak);

    try {
      for (let i = 0; i < sections.length; i++) {
        if (myGen !== playGenRef.current) return;

        const resp = await fetch('/api/speech/tts', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          signal: controller.signal,
          body: JSON.stringify({
            text: sections[i],
            language,
            speed,
            voice_gender: 'female'
          })
        });

        if (myGen !== playGenRef.current) return;
        if (!resp.ok) {
          throw new Error('Neural TTS unavailable');
        }

        const blob = await resp.blob();
        if (myGen !== playGenRef.current) return;

        const url = URL.createObjectURL(blob);
        audioUrlRef.current = url;

        await new Promise<void>((resolve, reject) => {
          if (myGen !== playGenRef.current) {
            URL.revokeObjectURL(url);
            resolve();
            return;
          }
          const audio = new Audio(url);
          audioRef.current = audio;
          setIsLoadingAudio(false);
          setIsSpeaking(true);
          setIsPaused(false);

          audio.onended = () => {
            if (audioUrlRef.current === url) audioUrlRef.current = null;
            if (audioRef.current === audio) audioRef.current = null;
            URL.revokeObjectURL(url);
            setTimeout(resolve, 300);
          };
          audio.onerror = () => {
            if (audioUrlRef.current === url) audioUrlRef.current = null;
            if (audioRef.current === audio) audioRef.current = null;
            URL.revokeObjectURL(url);
            reject(new Error('Audio playback failed'));
          };
          audio.play().catch(reject);
        });
      }

      if (myGen === playGenRef.current) {
        setIsSpeaking(false);
        setIsPaused(false);
      }
    } catch (err: any) {
      if (myGen !== playGenRef.current || err?.name === 'AbortError') return;
      setIsLoadingAudio(false);
      playBrowserFallback(textToSpeak);
    } finally {
      if (abortRef.current === controller) abortRef.current = null;
    }
  };

  const togglePauseResume = () => {
    if (audioRef.current) {
      if (isPaused) {
        audioRef.current.play();
        setIsPaused(false);
      } else {
        audioRef.current.pause();
        setIsPaused(true);
      }
      return;
    }
    if (window.speechSynthesis.speaking) {
      if (isPaused) {
        window.speechSynthesis.resume();
        setIsPaused(false);
      } else {
        window.speechSynthesis.pause();
        setIsPaused(true);
      }
    }
  };

  return (
    <div className="glass-toolbar border-x-0 px-4 py-2.5 flex flex-wrap items-center justify-between gap-3">
      <div className="flex items-center gap-2 flex-wrap">
        {/* Microphone Button */}
        <button
          onClick={toggleListening}
          className={`relative flex items-center gap-2 px-3.5 py-1.5 rounded-full text-xs font-semibold transition-all shadow-xs ${
            isListening
              ? 'bg-rose-500 text-white animate-pulse'
              : 'bg-brand-50 text-brand-800 hover:bg-brand-100 border border-brand-200'
          }`}
          title="Click to speak your doubt or answer in your language"
        >
          {isListening ? (
            <>
              <span className="w-2 h-2 rounded-full bg-white animate-ping"></span>
              <Mic className="w-3.5 h-3.5" />
              <span>Listening ({localeMap[language]})...</span>
            </>
          ) : (
            <>
              <MicOff className="w-3.5 h-3.5 text-brand-600" />
              <span>Ask by Voice</span>
            </>
          )}
        </button>

        {/* Speak / Stop Button */}
        <button
          onClick={isSpeaking || isLoadingAudio ? stopAllAudio : startSpeaking}
          disabled={!textToSpeak}
          className={`flex items-center gap-1.5 px-3.5 py-1.5 rounded-full text-xs font-semibold transition-all ${
            isSpeaking || isLoadingAudio
              ? 'bg-amber-500 text-white shadow-xs'
              : 'bg-slate-100 text-slate-700 hover:bg-slate-200 disabled:opacity-50'
          }`}
          title="Listen to natural AI teacher voice in your selected language"
        >
          {isSpeaking || isLoadingAudio ? (
            <>
              <VolumeX className="w-3.5 h-3.5" />
              <span>{isLoadingAudio ? 'Preparing Voice...' : 'Stop Voice'}</span>
            </>
          ) : (
            <>
              <Volume2 className="w-3.5 h-3.5 text-slate-600" />
              <span>Speak Lesson</span>
            </>
          )}
        </button>

        {/* Pause / Resume & Replay Controls when speaking */}
        {isSpeaking && (
          <>
            <button
              onClick={togglePauseResume}
              className="flex items-center gap-1 px-2.5 py-1.5 rounded-full bg-slate-100 hover:bg-slate-200 text-slate-700 text-xs font-semibold"
              title={isPaused ? 'Resume' : 'Pause'}
            >
              {isPaused ? <Play className="w-3 h-3" /> : <Pause className="w-3 h-3" />}
              <span>{isPaused ? 'Resume' : 'Pause'}</span>
            </button>
            <button
              onClick={startSpeaking}
              className="flex items-center gap-1 px-2.5 py-1.5 rounded-full bg-slate-100 hover:bg-slate-200 text-slate-700 text-xs font-semibold"
              title="Replay lesson from beginning"
            >
              <RotateCcw className="w-3 h-3" />
              <span>Replay</span>
            </button>
          </>
        )}
      </div>

      {/* Speed Control & Transcript Preview */}
      <div className="flex items-center gap-3">
        <div className="flex items-center gap-1 text-[11px] font-bold text-slate-500">
          <span>Speed:</span>
          <select
            value={speed}
            onChange={(e) => setSpeed(Number(e.target.value))}
            className="bg-slate-100 border border-slate-200 rounded-lg px-1.5 py-0.5 text-[11px] font-bold text-slate-700 outline-none"
          >
            <option value={0.85}>0.85x</option>
            <option value={1.0}>1.0x</option>
            <option value={1.15}>1.15x</option>
          </select>
        </div>

        {transcriptPreview && (
          <div className="text-xs text-slate-600 italic bg-slate-50 px-3 py-1 rounded-lg border border-slate-200 max-w-xs truncate">
            Heard: "{transcriptPreview}"
          </div>
        )}
        {errorMsg && (
          <div className="flex items-center gap-1 text-[11px] text-rose-600 font-medium">
            <AlertCircle className="w-3.5 h-3.5" />
            <span>{errorMsg}</span>
          </div>
        )}
      </div>
    </div>
  );
};
