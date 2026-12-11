import React from 'react';
import {
  BookOpen,
  LayoutDashboard,
  Split,
  FolderArchive,
  Award,
  Mic,
  Languages,
  BarChart3,
  Settings,
  Sparkles,
  LogOut
} from 'lucide-react';
import { LanguageCode, StudentProfile } from '../../types';

interface NavbarProps {
  currentTab: string;
  onSelectTab: (tab: string) => void;
  profile: StudentProfile;
  onChangeLanguage: (lang: LanguageCode) => void;
  aiProvider: string;
  onLogout?: () => void;
}

export const Navbar: React.FC<NavbarProps> = ({
  currentTab,
  onSelectTab,
  profile,
  onChangeLanguage,
  aiProvider,
  onLogout
}) => {
  const languages: Array<{ code: LanguageCode; label: string; native: string }> = [
    { code: 'kn', label: 'Kannada', native: 'ಕನ್ನಡ' },
    { code: 'en', label: 'English', native: 'English' },
    { code: 'hi', label: 'Hindi', native: 'हिन्दी' },
    { code: 'te', label: 'Telugu', native: 'తెలుగు' }
  ];

  // ORDER REQUIREMENT: Materials first, AI Workspace second!
  const navItems = [
    { id: 'dashboard', label: 'Dashboard', icon: LayoutDashboard },
    { id: 'library', label: '1. Study Materials', icon: FolderArchive, highlight: true },
    { id: 'workspace', label: '2. AI Workspace', icon: Split, highlight: true },
    { id: 'assessments', label: 'Voice Assessments', icon: Award },
    { id: 'teach_back', label: 'Teach Me Back', icon: Mic },
    { id: 'language_bridge', label: 'Language Bridge', icon: Languages },
    { id: 'analytics', label: 'Analytics', icon: BarChart3 },
    { id: 'settings', label: 'Settings', icon: Settings },
  ];

  return (
    <header className="sticky top-0 z-40 bg-white/90 backdrop-blur-md border-b border-slate-200/80 shadow-xs">
      {/* Top Banner with Tagline */}
      <div className="bg-gradient-to-r from-teal-700 via-emerald-600 to-indigo-700 text-white text-[11px] py-1.5 px-4 text-center font-medium flex items-center justify-center gap-3">
        <span className="bg-white/20 px-2 py-0.5 rounded-full font-extrabold uppercase tracking-wider text-[9px] shadow-2xs">
          LEARN WITHOUT FEAR
        </span>
        <span className="font-semibold tracking-wide">"Your language. Your pace. Your understanding."</span>
        <span className="hidden md:inline-block opacity-80 text-[10px] bg-black/10 px-2 py-0.5 rounded">
          🎙️ Voice-First & Visual Learning
        </span>
      </div>

      <div className="max-w-7xl mx-auto px-4 sm:px-6">
        <div className="flex items-center justify-between h-16">
          {/* Logo & Tagline */}
          <div
            onClick={() => onSelectTab('dashboard')}
            className="flex items-center gap-3 cursor-pointer group"
          >
            <div className="w-10 h-10 rounded-2xl bg-gradient-to-tr from-brand-600 via-teal-500 to-indigo-600 flex items-center justify-center text-white shadow-md shadow-brand-500/20 group-hover:scale-105 group-hover:rotate-1 transition-all">
              <BookOpen className="w-5 h-5" />
            </div>
            <div>
              <div className="flex items-center gap-2">
                <span className="font-black text-lg tracking-tight text-slate-900">
                  LEARNMATE <span className="text-transparent bg-clip-text bg-gradient-to-r from-brand-600 to-indigo-600">AI</span>
                </span>
                <span className="text-[10px] font-bold px-2 py-0.5 rounded-full bg-emerald-100 text-emerald-800 border border-emerald-200">
                  {profile.academic_level?.toUpperCase() || 'PU'}
                </span>
              </div>
              <div className="text-[11px] font-semibold text-slate-500 -mt-0.5 flex items-center gap-1">
                <span>Learn Without Fear</span>
              </div>
            </div>
          </div>

          {/* Navigation Items (Desktop) */}
          <nav className="hidden lg:flex items-center gap-1">
            {navItems.map(item => {
              const Icon = item.icon;
              const isActive = currentTab === item.id;
              return (
                <button
                  key={item.id}
                  onClick={() => onSelectTab(item.id)}
                  className={`flex items-center gap-1.5 px-3 py-2 rounded-xl text-xs font-bold transition-all ${
                    isActive
                      ? 'bg-gradient-to-r from-brand-50 to-teal-50 text-brand-800 shadow-2xs border border-brand-200/60'
                      : item.highlight
                      ? 'text-brand-700 hover:bg-brand-50/50 hover:text-brand-800'
                      : 'text-slate-600 hover:text-slate-900 hover:bg-slate-100/70'
                  }`}
                >
                  <Icon className={`w-3.5 h-3.5 ${isActive ? 'text-brand-600' : 'text-slate-400'}`} />
                  <span>{item.label}</span>
                </button>
              );
            })}
          </nav>

          {/* Right Controls: Language Selector & AI Provider */}
          <div className="flex items-center gap-2">
            {/* Language Switcher */}
            <div className="flex items-center bg-slate-100/80 p-0.5 rounded-xl border border-slate-200 shadow-inner">
              {languages.map(lang => (
                <button
                  key={lang.code}
                  onClick={() => onChangeLanguage(lang.code)}
                  className={`px-2.5 py-1 rounded-lg text-xs font-semibold transition-all ${
                    profile.preferred_language === lang.code
                      ? 'bg-white text-brand-800 font-extrabold shadow-xs'
                      : 'text-slate-600 hover:text-slate-900'
                  }`}
                  title={lang.label}
                >
                  {lang.native}
                </button>
              ))}
            </div>

            {/* AI Provider Status Pill */}
            <div
              onClick={() => onSelectTab('settings')}
              className="hidden sm:flex items-center gap-1.5 px-3 py-1 rounded-full bg-slate-50 hover:bg-slate-100 border border-slate-200 text-slate-700 text-[11px] font-semibold cursor-pointer transition-colors shadow-2xs"
              title={aiProvider}
            >
              <Sparkles className="w-3 h-3 text-amber-500 animate-pulse" />
              <span className="truncate max-w-[120px]">
                {aiProvider.includes('Gemini') ? 'Gemini AI' : 'Pedagogical AI'}
              </span>
            </div>

            {/* Logout / Switch Student */}
            {onLogout && (
              <button
                onClick={onLogout}
                title={`Signed in as ${profile.name}. Click to sign out`}
                className="flex items-center gap-1 px-2.5 py-1.5 rounded-xl bg-slate-100 hover:bg-rose-50 text-slate-600 hover:text-rose-700 text-[11px] font-bold transition-colors border border-slate-200"
              >
                <LogOut className="w-3.5 h-3.5" />
                <span className="hidden md:inline">Logout</span>
              </button>
            )}
          </div>
        </div>

        {/* Mobile Horizontal Subnav */}
        <div className="lg:hidden flex items-center gap-1.5 py-2 overflow-x-auto border-t border-slate-100 scrollbar-none text-xs">
          {navItems.map(item => (
            <button
              key={item.id}
              onClick={() => onSelectTab(item.id)}
              className={`whitespace-nowrap px-3 py-1 rounded-lg text-xs font-bold transition-all ${
                currentTab === item.id
                  ? 'bg-brand-600 text-white shadow-xs'
                  : 'text-slate-600 bg-slate-100'
              }`}
            >
              {item.label}
            </button>
          ))}
        </div>
      </div>
    </header>
  );
};
