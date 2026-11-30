import React, { useState, useEffect, useRef } from 'react';
import { Mic, MicOff, Volume2, VolumeX, AlertCircle } from 'lucide-react';
import { LanguageCode } from '../../types';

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
  const [transcriptPreview, setTranscriptPreview] = useState<string>('');
  const [errorMsg, setErrorMsg] = useState<string | null>(null);
  const recognitionRef = useRef<any>(null);

  const localeMap: Record<LanguageCode, string> = {
    kn: 'kn-IN',
    hi: 'hi-IN',
    te: 'te-IN',
    en: 'en-IN'
  };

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
      window.speechSynthesis.cancel();
    };
  }, [language, onTranscript]);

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
      .slice(0, 1000);
  };

  const toggleSpeaking = () => {
    if (isSpeaking) {
      window.speechSynthesis.cancel();
      setIsSpeaking(false);
      return;
    }

    if (!textToSpeak) return;

    window.speechSynthesis.cancel();
    const clean = cleanTextForSpeech(textToSpeak);
    const utterance = new SpeechSynthesisUtterance(clean);
    utterance.lang = localeMap[language] || 'en-IN';
    utterance.rate = voiceSpeed;

    utterance.onstart = () => setIsSpeaking(true);
    utterance.onend = () => setIsSpeaking(false);
    utterance.onerror = () => setIsSpeaking(false);

    window.speechSynthesis.speak(utterance);
  };

  return (
    <div className="bg-white border-y border-slate-100 px-4 py-2.5 flex flex-wrap items-center justify-between gap-3 shadow-2xs">
      <div className="flex items-center gap-2">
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
              <Mic className="w-3.5 h-3.5 text-brand-600" />
              <span>Ask by Voice</span>
            </>
          )}
        </button>

        {/* Text-to-Speech Button */}
        <button
          onClick={toggleSpeaking}
          className={`flex items-center gap-1.5 px-3 py-1.5 rounded-full text-xs font-medium transition-all ${
            isSpeaking
              ? 'bg-amber-100 text-amber-900 border border-amber-300'
              : 'bg-slate-100 text-slate-700 hover:bg-slate-200 border border-slate-200'
          }`}
          title="Listen to the AI explanation aloud"
        >
          {isSpeaking ? (
            <>
              <VolumeX className="w-3.5 h-3.5 text-amber-700" />
              <span>Stop Audio</span>
            </>
          ) : (
            <>
              <Volume2 className="w-3.5 h-3.5 text-slate-600" />
              <span>Speak Lesson</span>
            </>
          )}
        </button>
      </div>

      {/* Live Transcription Preview */}
      {isListening && transcriptPreview && (
        <div className="flex-1 min-w-[200px] text-xs text-slate-700 italic bg-amber-50 px-3 py-1 rounded-md border border-amber-200 truncate">
          "{transcriptPreview}"
        </div>
      )}

      {/* Error message fallback */}
      {errorMsg && (
        <div className="flex items-center gap-1.5 text-xs text-rose-600 bg-rose-50 px-2.5 py-1 rounded border border-rose-200">
          <AlertCircle className="w-3.5 h-3.5" />
          <span>{errorMsg}</span>
        </div>
      )}
    </div>
  );
};
