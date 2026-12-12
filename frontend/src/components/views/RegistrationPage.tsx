import React, { useState } from 'react';
import { AcademicLevel, LanguageCode, StudentProfile } from '../../types';
import { api } from '../../api';
import { BookOpen, Sparkles, Phone, User, ArrowRight, ShieldCheck, AlertCircle, Layers, Mic, Languages } from 'lucide-react';

interface RegistrationPageProps {
  onAuthenticated: (profile: StudentProfile) => void;
}

export const RegistrationPage: React.FC<RegistrationPageProps> = ({ onAuthenticated }) => {
  const [mode, setMode] = useState<'register' | 'login'>('register');
  const [fullName, setFullName] = useState<string>('');
  const [mobileNumber, setMobileNumber] = useState<string>('');
  const [academicLevel, setAcademicLevel] = useState<AcademicLevel>('pu');
  const [preferredLanguage, setPreferredLanguage] = useState<LanguageCode>('en');
  const [isSubmitting, setIsSubmitting] = useState<boolean>(false);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);

  const validateMobileClient = (raw: string): string | null => {
    let digits = raw.replace(/\D/g, '');
    if (digits.length === 12 && digits.startsWith('91')) digits = digits.slice(2);
    if (digits.length === 11 && digits.startsWith('0')) digits = digits.slice(1);
    if (digits.length !== 10 || !/^[6-9]/.test(digits)) {
      return 'Please enter a valid 10-digit mobile number (starting with 6, 7, 8, or 9).';
    }
    return null;
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setErrorMsg(null);

    if (mode === 'register' && fullName.trim().length < 2) {
      setErrorMsg('Please enter your full name (at least 2 characters).');
      return;
    }

    const mobileErr = validateMobileClient(mobileNumber);
    if (mobileErr) {
      setErrorMsg(mobileErr);
      return;
    }

    setIsSubmitting(true);
    try {
      if (mode === 'register') {
        const res = await api.registerStudent({
          name: fullName.trim(),
          mobile_number: mobileNumber.trim(),
          academic_level: academicLevel,
          preferred_language: preferredLanguage
        });
        onAuthenticated(res.profile);
      } else {
        const res = await api.loginStudent(mobileNumber.trim());
        onAuthenticated(res.profile);
      }
    } catch (err: any) {
      setErrorMsg(err?.message || 'Could not complete request. Please try again.');
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <div className="min-h-screen hero-spatial flex flex-col justify-center items-center px-4 py-10">
      <div className="w-full max-w-4xl grid grid-cols-1 lg:grid-cols-12 gap-6 items-center">
        {/* Left Spatial Identity Panel */}
        <div className="lg:col-span-5 text-white space-y-5 px-2">
          <div className="inline-flex items-center gap-2 px-3.5 py-1.5 rounded-full bg-white/10 backdrop-blur-md border border-white/20 text-xs font-extrabold uppercase tracking-wider text-cyan-200">
            <Sparkles className="w-3.5 h-3.5 text-cyan-300" />
            <span>LEARN WITHOUT FEAR</span>
          </div>
          <h1 className="text-3xl sm:text-4xl font-black tracking-tight leading-tight">
            LEARNMATE <span className="text-transparent bg-clip-text bg-gradient-to-r from-cyan-300 via-teal-200 to-indigo-300">AI</span>
          </h1>
          <p className="text-sm text-slate-200 leading-relaxed">
            "Your language. Your pace. Your understanding." Upload your notes, explore spatial interactive visuals, and learn comfortably in your preferred language.
          </p>

          <div className="space-y-2.5 pt-2">
            {[
              { icon: Layers, text: 'Upload multi-page notes & textbooks' },
              { icon: Languages, text: 'Full Kannada, Telugu, Hindi & English lessons' },
              { icon: Mic, text: 'Voice-first doubts & Teach Me Back coaching' }
            ].map((item, i) => {
              const Icon = item.icon;
              return (
                <div key={i} className="flex items-center gap-3 p-3 rounded-2xl bg-white/10 backdrop-blur-md border border-white/15 text-xs font-semibold text-slate-100">
                  <div className="w-8 h-8 rounded-xl bg-white/15 flex items-center justify-center text-cyan-300 shrink-0">
                    <Icon className="w-4 h-4" />
                  </div>
                  <span>{item.text}</span>
                </div>
              );
            })}
          </div>
        </div>

        {/* Right Readable Glass Registration Card */}
        <div className="lg:col-span-7 bg-white/95 backdrop-blur-xl rounded-3xl shadow-2xl border border-white/80 overflow-hidden">
          <div className="px-6 sm:px-8 pt-6 pb-4 border-b border-slate-100 flex items-center justify-between">
            <div className="flex items-center gap-2.5">
              <div className="w-9 h-9 rounded-xl bg-gradient-to-br from-primary-600 to-teal-600 flex items-center justify-center text-white">
                <BookOpen className="w-4 h-4" />
              </div>
              <div>
                <h2 className="text-base font-black text-slate-900">Student Portal</h2>
                <p className="text-[11px] text-slate-500">Your personal learning workspace</p>
              </div>
            </div>
          </div>

          <div className="p-6 sm:p-8 space-y-5">
            <div className="grid grid-cols-2 gap-2 p-1 bg-slate-100 rounded-2xl">
              <button
                type="button"
                onClick={() => {
                  setMode('register');
                  setErrorMsg(null);
                }}
                className={`py-2 rounded-xl text-xs font-extrabold transition-all ${
                  mode === 'register'
                    ? 'bg-white text-primary-700 shadow-xs'
                    : 'text-slate-600 hover:text-slate-900'
                }`}
              >
                New Student
              </button>
              <button
                type="button"
                onClick={() => {
                  setMode('login');
                  setErrorMsg(null);
                }}
                className={`py-2 rounded-xl text-xs font-extrabold transition-all ${
                  mode === 'login'
                    ? 'bg-white text-primary-700 shadow-xs'
                    : 'text-slate-600 hover:text-slate-900'
                }`}
              >
                Returning Student
              </button>
            </div>

            {errorMsg && (
              <div className="p-3 rounded-2xl bg-rose-50 border border-rose-200 text-rose-800 text-xs font-semibold flex items-start gap-2">
                <AlertCircle className="w-4 h-4 text-rose-600 shrink-0 mt-0.5" />
                <span>{errorMsg}</span>
              </div>
            )}

            <form onSubmit={handleSubmit} className="space-y-4">
              {mode === 'register' && (
                <div>
                  <label className="block text-xs font-bold text-slate-700 uppercase tracking-wider mb-1.5">
                    Full Name <span className="text-rose-500">*</span>
                  </label>
                  <div className="relative">
                    <User className="w-4 h-4 text-slate-400 absolute left-3.5 top-3" />
                    <input
                      type="text"
                      required
                      value={fullName}
                      onChange={(e) => setFullName(e.target.value)}
                      placeholder="Enter your full name"
                      className="w-full pl-10 pr-4 py-2.5 rounded-xl border border-slate-300 focus:border-primary-500 focus:ring-2 focus:ring-primary-200 outline-none text-sm font-medium bg-white"
                    />
                  </div>
                </div>
              )}

              <div>
                <label className="block text-xs font-bold text-slate-700 uppercase tracking-wider mb-1.5">
                  Mobile Number <span className="text-rose-500">*</span>
                </label>
                <div className="relative">
                  <Phone className="w-4 h-4 text-slate-400 absolute left-3.5 top-3" />
                  <input
                    type="tel"
                    required
                    value={mobileNumber}
                    onChange={(e) => setMobileNumber(e.target.value)}
                    placeholder="10-digit mobile number"
                    className="w-full pl-10 pr-4 py-2.5 rounded-xl border border-slate-300 focus:border-primary-500 focus:ring-2 focus:ring-primary-200 outline-none text-sm font-medium bg-white"
                  />
                </div>
                <p className="text-[11px] text-slate-500 mt-1 flex items-center gap-1">
                  <ShieldCheck className="w-3.5 h-3.5 text-emerald-600" />
                  <span>Your number is hashed privately and never shared publicly.</span>
                </p>
              </div>

              {mode === 'register' && (
                <>
                  <div>
                    <label className="block text-xs font-bold text-slate-700 uppercase tracking-wider mb-1.5">
                      Academic Level (Optional)
                    </label>
                    <div className="grid grid-cols-3 gap-2">
                      {[
                        { id: 'school', label: 'School' },
                        { id: 'pu', label: 'PU / 11-12' },
                        { id: 'degree', label: 'Degree / B.E.' }
                      ].map(opt => (
                        <button
                          type="button"
                          key={opt.id}
                          onClick={() => setAcademicLevel(opt.id as AcademicLevel)}
                          className={`py-2 px-2 rounded-xl text-xs font-bold border transition-all ${
                            academicLevel === opt.id
                              ? 'bg-indigo-50 border-primary-500 text-primary-700'
                              : 'border-slate-200 text-slate-600 hover:bg-slate-50'
                          }`}
                        >
                          {opt.label}
                        </button>
                      ))}
                    </div>
                  </div>

                  <div>
                    <label className="block text-xs font-bold text-slate-700 uppercase tracking-wider mb-1.5">
                      Preferred Language (Optional)
                    </label>
                    <div className="grid grid-cols-4 gap-2">
                      {[
                        { code: 'en', label: 'English' },
                        { code: 'kn', label: 'ಕನ್ನಡ' },
                        { code: 'hi', label: 'हिन्दी' },
                        { code: 'te', label: 'తెలుగు' }
                      ].map(l => (
                        <button
                          type="button"
                          key={l.code}
                          onClick={() => setPreferredLanguage(l.code as LanguageCode)}
                          className={`py-2 px-1 rounded-xl text-xs font-bold border transition-all ${
                            preferredLanguage === l.code
                              ? 'bg-teal-50 border-teal-500 text-teal-800'
                              : 'border-slate-200 text-slate-600 hover:bg-slate-50'
                          }`}
                        >
                          {l.label}
                        </button>
                      ))}
                    </div>
                  </div>
                </>
              )}

              <button
                type="submit"
                disabled={isSubmitting}
                className="w-full py-3 rounded-xl bg-gradient-to-r from-primary-600 via-violet-600 to-teal-600 hover:opacity-95 disabled:opacity-60 text-white font-black text-sm shadow-md flex items-center justify-center gap-2 transition-all"
              >
                <span>
                  {isSubmitting
                    ? 'Please wait...'
                    : mode === 'register'
                    ? 'Create My Account & Start Learning'
                    : 'Sign In to My Dashboard'}
                </span>
                <ArrowRight className="w-4 h-4" />
              </button>
            </form>
          </div>
        </div>
      </div>
    </div>
  );
};
