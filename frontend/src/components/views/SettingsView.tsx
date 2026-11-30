import React, { useState } from 'react';
import { StudentProfile, LanguageCode, AcademicLevel, ExplanationModeId } from '../../types';
import { api } from '../../api';
import {
  Settings,
  Key,
  Languages,
  Volume2,
  CheckCircle2,
  Sparkles,
  ShieldCheck,
  AlertCircle
} from 'lucide-react';

interface SettingsViewProps {
  profile: StudentProfile;
  onUpdateProfile: (updated: Partial<StudentProfile>) => void;
  aiProvider: string;
}

export const SettingsView: React.FC<SettingsViewProps> = ({
  profile,
  onUpdateProfile,
  aiProvider
}) => {
  const [name, setName] = useState(profile.name);
  const [language, setLanguage] = useState<LanguageCode>(profile.preferred_language);
  const [academicLevel, setAcademicLevel] = useState<AcademicLevel>(profile.academic_level);
  const [voiceSpeed, setVoiceSpeed] = useState<number>(profile.voice_speed || 1.0);
  const [explanationStyle, setExplanationStyle] = useState<ExplanationModeId>(profile.explanation_style || 'simple');
  const [geminiKey, setGeminiKey] = useState<string>('');
  const [keyStatus, setKeyStatus] = useState<string | null>(null);
  const [saveSuccess, setSaveSuccess] = useState<boolean>(false);

  const handleSaveProfile = async (e: React.FormEvent) => {
    e.preventDefault();
    onUpdateProfile({
      name,
      preferred_language: language,
      academic_level: academicLevel,
      voice_speed: voiceSpeed,
      explanation_style: explanationStyle
    });
    setSaveSuccess(true);
    setTimeout(() => setSaveSuccess(false), 3000);
  };

  const handleSaveGeminiKey = async () => {
    if (!geminiKey.trim()) return;
    try {
      const res = await api.updateGeminiKey(geminiKey.trim());
      if (res.geminiActive) {
        setKeyStatus("Gemini API Key activated successfully! Live LLM is now connected.");
      } else {
        setKeyStatus("Key saved, but validation failed. Reverting to Built-in Pedagogical Intelligence.");
      }
    } catch (err) {
      setKeyStatus("Error saving key: " + String(err));
    }
  };

  return (
    <div className="max-w-3xl mx-auto px-4 sm:px-6 py-8 space-y-8">
      <div>
        <span className="text-xs font-bold text-slate-500 uppercase tracking-wider bg-slate-100 px-2.5 py-0.5 rounded-full border border-slate-200">
          Preferences
        </span>
        <h1 className="text-2xl sm:text-3xl font-extrabold text-slate-900 mt-1">
          Platform Settings
        </h1>
        <p className="text-xs sm:text-sm text-slate-500 mt-0.5">
          Customize your voice, language, AI model, and academic profile.
        </p>
      </div>

      {saveSuccess && (
        <div className="p-4 rounded-xl bg-teal-50 border border-teal-200 text-xs text-teal-800 font-medium flex items-center gap-2">
          <CheckCircle2 className="w-4 h-4 text-teal-600 shrink-0" />
          <span>Profile preferences saved successfully!</span>
        </div>
      )}

      {/* Main Settings Form */}
      <form onSubmit={handleSaveProfile} className="bg-white rounded-3xl p-6 sm:p-8 border border-slate-200 shadow-sm space-y-6">
        <div>
          <label className="block text-xs font-bold text-slate-700 uppercase tracking-wider mb-1.5">
            Student Name
          </label>
          <input
            type="text"
            value={name}
            onChange={(e) => setName(e.target.value)}
            className="w-full px-4 py-2.5 rounded-xl border border-slate-300 focus:border-brand-500 text-sm font-medium outline-none"
          />
        </div>

        <div>
          <label className="block text-xs font-bold text-slate-700 uppercase tracking-wider mb-1.5">
            Preferred Language
          </label>
          <div className="grid grid-cols-2 sm:grid-cols-4 gap-2">
            {[
              { code: 'kn', name: 'ಕನ್ನಡ', label: 'Kannada' },
              { code: 'en', name: 'English', label: 'English' },
              { code: 'hi', name: 'हिन्दी', label: 'Hindi' },
              { code: 'te', name: 'తెలుగు', label: 'Telugu' }
            ].map(l => (
              <button
                type="button"
                key={l.code}
                onClick={() => setLanguage(l.code as LanguageCode)}
                className={`py-2 px-3 rounded-xl border text-center transition-all ${
                  language === l.code ? 'bg-brand-600 border-brand-600 text-white font-bold' : 'border-slate-200 text-slate-700 hover:bg-slate-50'
                }`}
              >
                <div className="text-sm font-bold">{l.name}</div>
                <div className={`text-[10px] ${language === l.code ? 'text-brand-100' : 'text-slate-500'}`}>{l.label}</div>
              </button>
            ))}
          </div>
        </div>

        <div>
          <label className="block text-xs font-bold text-slate-700 uppercase tracking-wider mb-1.5">
            Voice Speech Speed ({voiceSpeed}x)
          </label>
          <input
            type="range"
            min={0.7}
            max={1.3}
            step={0.05}
            value={voiceSpeed}
            onChange={(e) => setVoiceSpeed(parseFloat(e.target.value))}
            className="w-full accent-brand-600 cursor-pointer h-2 bg-slate-200 rounded-lg"
          />
          <div className="flex justify-between text-[11px] text-slate-400 mt-1">
            <span>Slower (0.7x)</span>
            <span>Normal (1.0x)</span>
            <span>Faster (1.3x)</span>
          </div>
        </div>

        <div>
          <label className="block text-xs font-bold text-slate-700 uppercase tracking-wider mb-1.5">
            Default Explanation Mode
          </label>
          <select
            value={explanationStyle}
            onChange={(e) => setExplanationStyle(e.target.value as ExplanationModeId)}
            className="w-full px-4 py-2.5 rounded-xl border border-slate-300 focus:border-brand-500 text-sm font-medium outline-none bg-white"
          >
            <option value="simple">Simple Explanation (Intuition first)</option>
            <option value="detailed">Detailed Explanation (Step-by-step)</option>
            <option value="realworld">Real-World Examples (Analogies)</option>
            <option value="technical">Technical & Academic Definitions</option>
            <option value="exam">Exam Preparation Format</option>
            <option value="mathematical">Mathematical Derivations</option>
          </select>
        </div>

        <button
          type="submit"
          className="px-6 py-2.5 rounded-xl bg-brand-600 hover:bg-brand-700 text-white font-bold text-xs shadow-md transition-colors"
        >
          Save Preferences
        </button>
      </form>

      {/* AI Model Provider & Gemini API Key */}
      <div className="bg-white rounded-3xl p-6 sm:p-8 border border-slate-200 shadow-sm space-y-4">
        <div className="flex items-center gap-2">
          <Key className="w-5 h-5 text-amber-600" />
          <h2 className="text-lg font-bold text-slate-900">AI Intelligence Provider</h2>
        </div>

        <div className="p-4 rounded-2xl bg-slate-50 border border-slate-200 text-xs space-y-1">
          <div className="text-slate-500 font-semibold uppercase text-[10px]">Current Active Provider:</div>
          <div className="text-sm font-bold text-slate-900 flex items-center gap-1.5">
            <Sparkles className="w-4 h-4 text-amber-500" />
            {aiProvider}
          </div>
          <p className="text-slate-600 text-[11px] pt-1">
            When no external API key is entered, LEARNMATE AI seamlessly uses its high-quality built-in pedagogical intelligence engine across Kannada, Hindi, Telugu, and English.
          </p>
        </div>

        <div>
          <label className="block text-xs font-bold text-slate-700 uppercase tracking-wider mb-1.5">
            Google Gemini API Key (Optional)
          </label>
          <div className="flex gap-2">
            <input
              type="password"
              value={geminiKey}
              onChange={(e) => setGeminiKey(e.target.value)}
              placeholder="AIzaSy..."
              className="flex-1 px-4 py-2.5 rounded-xl border border-slate-300 focus:border-amber-500 text-xs sm:text-sm font-mono outline-none"
            />
            <button
              type="button"
              onClick={handleSaveGeminiKey}
              className="px-5 py-2.5 rounded-xl bg-amber-600 hover:bg-amber-700 text-white font-bold text-xs shadow-sm transition-colors"
            >
              Connect Key
            </button>
          </div>
          {keyStatus && (
            <p className="text-xs text-amber-800 font-medium mt-2 bg-amber-50 p-2 rounded-lg border border-amber-200">
              {keyStatus}
            </p>
          )}
        </div>
      </div>
    </div>
  );
};
