import React, { useState, useEffect } from 'react';
import {
  StudentProfile,
  LanguageCode,
  AcademicLevel,
  AnalyticsSummary,
  RevisionRecommendation
} from './types';
import { api } from './api';
import { Navbar } from './components/layout/Navbar';
import { LandingPage } from './components/views/LandingPage';
import { DashboardView } from './components/views/DashboardView';
import { WorkspaceView } from './components/views/WorkspaceView';
import { LibraryView } from './components/views/LibraryView';
import { AssessmentView } from './components/views/AssessmentView';
import { TeachMeBackView } from './components/views/TeachMeBackView';
import { LanguageBridgeView } from './components/views/LanguageBridgeView';
import { AnalyticsView } from './components/views/AnalyticsView';
import { SettingsView } from './components/views/SettingsView';
import { OnboardingModal } from './components/modals/OnboardingModal';

export const App: React.FC = () => {
  const [currentTab, setCurrentTab] = useState<string>('dashboard');
  const [profile, setProfile] = useState<StudentProfile>({
    id: 'guest',
    name: 'Arjun',
    academic_level: 'pu',
    stream: 'Science (PCMB)',
    subjects: ['Physics', 'Mathematics', 'Chemistry'],
    preferred_language: 'kn',
    voice_speed: 1.0,
    explanation_style: 'simple',
    isOnboarded: false
  });

  const [aiProvider, setAiProvider] = useState<string>('Built-in Pedagogical Intelligence');
  const [analytics, setAnalytics] = useState<AnalyticsSummary | null>(null);
  const [revisionRecommendations, setRevisionRecommendations] = useState<RevisionRecommendation[]>([]);
  const [isOnboardingOpen, setIsOnboardingOpen] = useState<boolean>(false);

  // Active workspace state
  const [activeTopic, setActiveTopic] = useState<string>("Newton's Second Law of Motion (F = ma)");
  const [activeSubject, setActiveSubject] = useState<string>("Physics");
  const [activeDocId, setActiveDocId] = useState<string | null>(null);

  // Initial load
  useEffect(() => {
    const initializeApp = async () => {
      try {
        const [profData, cfgData, aData, revData] = await Promise.all([
          api.getProfile('guest'),
          api.getConfig(),
          api.getAnalytics('guest'),
          api.getRevisionRecommendations('guest')
        ]);

        setProfile(profData);
        setAiProvider(cfgData.aiProvider || 'Built-in Pedagogical Intelligence');
        setAnalytics(aData);
        setRevisionRecommendations(revData);

        // If first visit, show onboarding modal or land on dashboard
        if (!profData.isOnboarded) {
          // keep dashboard but offer onboarding
        }
      } catch (err) {
        console.error("Initialization error:", err);
      }
    };

    initializeApp();
  }, []);

  const handleUpdateLanguage = async (newLang: LanguageCode) => {
    setProfile(prev => ({ ...prev, preferred_language: newLang }));
    await api.saveProfile({ ...profile, preferred_language: newLang });
  };

  const handleUpdateProfile = async (updated: Partial<StudentProfile>) => {
    const merged = { ...profile, ...updated, isOnboarded: true };
    setProfile(merged);
    await api.saveProfile(merged);
  };

  const handleOpenWorkspace = (topic: string, subject = 'Physics', docId: string | null = null) => {
    setActiveTopic(topic);
    setActiveSubject(subject);
    setActiveDocId(docId);
    setCurrentTab('workspace');
  };

  const handleOpenAssessments = (topic: string, subject = 'Physics') => {
    setActiveTopic(topic);
    setActiveSubject(subject);
    setCurrentTab('assessments');
  };

  const handleOpenTeachBack = (topic: string, subject = 'Physics') => {
    setActiveTopic(topic);
    setActiveSubject(subject);
    setCurrentTab('teach_back');
  };

  const handleOpenLanguageBridge = (topic: string, lang: LanguageCode) => {
    setActiveTopic(topic);
    setCurrentTab('language_bridge');
  };

  const handleTrackSelect = (track: AcademicLevel) => {
    setProfile(prev => ({ ...prev, academic_level: track }));
    if (track === 'school') {
      setActiveTopic("Motion and Speed in Science");
      setActiveSubject("Science");
    } else if (track === 'pu') {
      setActiveTopic("Newton's Second Law of Motion (F = ma)");
      setActiveSubject("Physics");
    } else {
      setActiveTopic("Sorting Algorithms (Bubble vs Merge Sort)");
      setActiveSubject("Computer Science");
    }
    setCurrentTab('dashboard');
  };

  return (
    <div className="min-h-screen flex flex-col bg-slate-50 text-slate-800">
      {/* Top Navigation */}
      <Navbar
        currentTab={currentTab}
        onSelectTab={setCurrentTab}
        profile={profile}
        onChangeLanguage={handleUpdateLanguage}
        aiProvider={aiProvider}
      />

      {/* Main Content Body */}
      <main className="flex-1">
        {currentTab === 'landing' && (
          <LandingPage
            onStartLearning={() => setCurrentTab('workspace')}
            onSelectTrack={handleTrackSelect}
            onUploadFirst={() => setCurrentTab('library')}
          />
        )}

        {currentTab === 'dashboard' && (
          <DashboardView
            profile={profile}
            analytics={analytics}
            revisionRecommendations={revisionRecommendations}
            onOpenWorkspace={handleOpenWorkspace}
            onOpenUpload={() => setCurrentTab('library')}
            onOpenAssessments={handleOpenAssessments}
            onOpenTeachBack={handleOpenTeachBack}
          />
        )}

        {currentTab === 'workspace' && (
          <WorkspaceView
            initialTopic={activeTopic}
            initialSubject={activeSubject}
            initialDocId={activeDocId}
            profile={profile}
            onOpenAssessments={handleOpenAssessments}
            onOpenTeachBack={handleOpenTeachBack}
            onOpenLanguageBridge={handleOpenLanguageBridge}
          />
        )}

        {currentTab === 'library' && (
          <LibraryView
            userId={profile.id}
            onStudyTopic={(top, sub, docId) => handleOpenWorkspace(top, sub, docId)}
          />
        )}

        {currentTab === 'assessments' && (
          <AssessmentView
            initialTopic={activeTopic}
            initialSubject={activeSubject}
            language={profile.preferred_language}
            userId={profile.id}
            onReteachInWorkspace={handleOpenWorkspace}
          />
        )}

        {currentTab === 'teach_back' && (
          <TeachMeBackView
            initialTopic={activeTopic}
            initialSubject={activeSubject}
            userId={profile.id}
            language={profile.preferred_language}
            onReturnToWorkspace={handleOpenWorkspace}
          />
        )}

        {currentTab === 'language_bridge' && (
          <LanguageBridgeView
            initialTopic={activeTopic}
            regionalLanguage={profile.preferred_language}
            onStudyInWorkspace={handleOpenWorkspace}
          />
        )}

        {currentTab === 'analytics' && (
          <AnalyticsView
            userId={profile.id}
            onOpenTopic={handleOpenWorkspace}
          />
        )}

        {currentTab === 'settings' && (
          <SettingsView
            profile={profile}
            onUpdateProfile={handleUpdateProfile}
            aiProvider={aiProvider}
          />
        )}
      </main>

      {/* Footer */}
      <footer className="bg-white border-t border-slate-200 py-6 px-4 sm:px-6 mt-12 text-center text-xs text-slate-500">
        <div className="max-w-7xl mx-auto flex flex-col sm:flex-row items-center justify-between gap-3">
          <div className="flex items-center gap-2">
            <span className="font-extrabold text-slate-900">LEARNMATE AI</span>
            <span>•</span>
            <span className="font-semibold text-brand-700">LEARN WITHOUT FEAR.</span>
          </div>
          <div>
            "Your language. Your pace. Your understanding." • Built for School, PU, and Engineering students.
          </div>
        </div>
      </footer>

      {/* Onboarding Modal */}
      <OnboardingModal
        isOpen={isOnboardingOpen}
        onClose={() => setIsOnboardingOpen(false)}
        onSaveProfile={handleUpdateProfile}
        initialProfile={profile}
      />
    </div>
  );
};
