import React, { useState } from 'react';
import { StudentProfile, AcademicLevel, LanguageCode } from '../../types';
import { Sparkles, Check, BookOpen } from 'lucide-react';

interface OnboardingModalProps {
  isOpen: boolean;
  onClose: () => void;
  onSaveProfile: (profile: Partial<StudentProfile>) => void;
  initialProfile: StudentProfile;
}

export const OnboardingModal: React.FC<OnboardingModalProps> = ({
  isOpen,
  onClose,
  onSaveProfile,
  initialProfile
}) => {
  const [name, setName] = useState(initialProfile.name || 'Arjun');
  const [level, setLevel] = useState<AcademicLevel>(initialProfile.academic_level || 'pu');
  const [stream, setStream] = useState(initialProfile.stream || 'Science (PCMB)');
  const [language, setLanguage] = useState<LanguageCode>(initialProfile.preferred_language || 'kn');
  const [subjects, setSubjects] = useState<string[]>(initialProfile.subjects || ['Physics', 'Mathematics']);

  if (!isOpen) return null;

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    onSaveProfile({
      name,
      academic_level: level,
      stream,
      preferred_language: language,
      subjects
    });
    onClose();
  };

  const handleToggleSubject = (sub: string) => {
    if (subjects.includes(sub)) {
      setSubjects(subjects.filter(s => s !== sub));
    } else {
      setSubjects([...subjects, sub]);
    }
  };

  const availableSubjects = level === 'school'
    ? ['Mathematics', 'General Science', 'Social Studies']
    : level === 'pu'
    ? ['Physics', 'Chemistry', 'Mathematics', 'Biology']
    : ['Computer Science', 'Engineering Mathematics', 'Data Structures', 'Operating Systems'];

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-900/60 backdrop-blur-xs animate-in fade-in">
      <div className="bg-white rounded-3xl max-w-lg w-full p-6 sm:p-8 shadow-2xl border border-slate-200 overflow-y-auto max-h-[90vh]">
        <div className="text-center mb-6">
          <div className="w-12 h-12 rounded-2xl bg-brand-100 text-brand-700 mx-auto flex items-center justify-center mb-3">
            <Sparkles className="w-6 h-6 text-brand-600" />
          </div>
          <h2 className="text-2xl font-extrabold text-slate-900">
            Welcome to LEARNMATE AI
          </h2>
          <p className="text-xs font-semibold text-brand-700 uppercase tracking-wider mt-0.5">
            LEARN WITHOUT FEAR
          </p>
          <p className="text-xs text-slate-500 mt-2">
            Let's customize your personal learning companion. You can always change these settings later.
          </p>
        </div>

        <form onSubmit={handleSubmit} className="space-y-5">
          {/* Student Name */}
          <div>
            <label className="block text-xs font-bold text-slate-700 uppercase tracking-wider mb-1.5">
              Your Name
            </label>
            <input
              type="text"
              value={name}
              onChange={(e) => setName(e.target.value)}
              className="w-full px-4 py-2.5 rounded-xl border border-slate-300 focus:border-brand-500 focus:ring-2 focus:ring-brand-200 outline-none text-sm font-medium"
              placeholder="e.g. Arjun / Priya"
              required
            />
          </div>

          {/* Academic Level */}
          <div>
            <label className="block text-xs font-bold text-slate-700 uppercase tracking-wider mb-1.5">
              Academic Level
            </label>
            <div className="grid grid-cols-3 gap-2">
              {[
                { id: 'school', label: 'School (8-10)' },
                { id: 'pu', label: 'PU / 11-12' },
                { id: 'degree', label: 'Degree / B.E.' }
              ].map(opt => (
                <button
                  type="button"
                  key={opt.id}
                  onClick={() => {
                    setLevel(opt.id as AcademicLevel);
                    setSubjects(opt.id === 'pu' ? ['Physics', 'Mathematics'] : opt.id === 'school' ? ['Mathematics', 'Science'] : ['Computer Science']);
                  }}
                  className={`py-2 px-3 rounded-xl text-xs font-semibold border transition-all ${
                    level === opt.id
                      ? 'bg-brand-50 border-brand-500 text-brand-800 shadow-2xs'
                      : 'border-slate-200 text-slate-600 hover:bg-slate-50'
                  }`}
                >
                  {opt.label}
                </button>
              ))}
            </div>
          </div>

          {/* Preferred Language */}
          <div>
            <label className="block text-xs font-bold text-slate-700 uppercase tracking-wider mb-1.5">
              Preferred Learning Language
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
                  className={`py-2 px-2 rounded-xl text-center border transition-all ${
                    language === l.code
                      ? 'bg-brand-600 border-brand-600 text-white font-bold shadow-xs'
                      : 'border-slate-200 text-slate-700 hover:bg-slate-50'
                  }`}
                >
                  <div className="text-sm font-bold">{l.name}</div>
                  <div className={`text-[10px] ${language === l.code ? 'text-brand-100' : 'text-slate-500'}`}>{l.label}</div>
                </button>
              ))}
            </div>
            <p className="text-[11px] text-slate-500 mt-1">
              You can switch languages anytime or mix regional terms with English.
            </p>
          </div>

          {/* Subjects */}
          <div>
            <label className="block text-xs font-bold text-slate-700 uppercase tracking-wider mb-1.5">
              Subjects of Interest
            </label>
            <div className="flex flex-wrap gap-2">
              {availableSubjects.map(sub => {
                const isSelected = subjects.includes(sub);
                return (
                  <button
                    type="button"
                    key={sub}
                    onClick={() => handleToggleSubject(sub)}
                    className={`px-3 py-1.5 rounded-lg text-xs font-medium border flex items-center gap-1.5 transition-all ${
                      isSelected
                        ? 'bg-teal-50 border-teal-500 text-teal-800 font-bold'
                        : 'border-slate-200 text-slate-600 hover:bg-slate-50'
                    }`}
                  >
                    {isSelected && <Check className="w-3.5 h-3.5 text-teal-600" />}
                    <span>{sub}</span>
                  </button>
                );
              })}
            </div>
          </div>

          {/* Submit */}
          <div className="pt-2">
            <button
              type="submit"
              className="w-full py-3 rounded-xl bg-brand-600 hover:bg-brand-700 text-white font-bold text-sm shadow-md transition-colors flex items-center justify-center gap-2"
            >
              <span>Save Profile & Start Learning</span>
            </button>
          </div>
        </form>
      </div>
    </div>
  );
};
