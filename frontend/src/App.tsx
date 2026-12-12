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
import { RegistrationPage } from './components/views/RegistrationPage';
import { OnboardingModal } from './components/modals/OnboardingModal';

const STORAGE_USER_KEY = 'learnmate_user_id';

export const App: React.FC = () => {
  const [isAuthenticated, setIsAuthenticated] = useState<boolean>(false);
  const [isBootstrapping, setIsBootstrapping] = useState<boolean>(true);
  const [currentTab, setCurrentTab] = useState<string>('dashboard');
  const [profile, setProfile] = useState<StudentProfile>({
    id: '',
    name: '',
    academic_level: 'pu',
    stream: 'Science (PCMB)',
    subjects: ['Physics', 'Mathematics', 'Chemistry'],
    preferred_language: 'en',
    voice_speed: 1.0,
    explanation_style: 'simple',
    isOnboarded: false
  });

  const [aiProvider, setAiProvider] = useState<string>('Built-in Pedagogical Intelligence');
  const [analytics, setAnalytics] = useState<AnalyticsSummary | null>(null);
  const [revisionRecommendations, setRevisionRecommendations] = useState<RevisionRecommendation[]>([]);
  const [isOnboardingOpen, setIsOnboardingOpen] = useState<boolean>(false);

  // Active workspace state (no hardcoded demo topic!)
  const [activeTopic, setActiveTopic] = useState<string>('');
  const [activeSubject, setActiveSubject] = useState<string>('General Academics');
  const [activeDocId, setActiveDocId] = useState<string | null>(null);

  const loadStudentSession = async (userId: string) => {
    const [profData, cfgData, aData, revData] = await Promise.all([
      api.getProfile(userId),
      api.getConfig(),
      api.getAnalytics(userId),
      api.getRevisionRecommendations(userId)
    ]);
    setProfile(profData);
    setAiProvider(cfgData.aiProvider || 'Built-in Pedagogical Intelligence');
    setAnalytics(aData);
    setRevisionRecommendations(revData);
    setActiveTopic('');
    setActiveSubject('General Academics');
    setActiveDocId(null);
    setIsAuthenticated(true);
    setCurrentTab('dashboard');
  };

  // Initial load: check saved student session
  useEffect(() => {
    const initializeApp = async () => {
      try {
        const savedUserId = localStorage.getItem(STORAGE_USER_KEY);
        if (savedUserId) {
          const profData = await api.getProfile(savedUserId);
          if (profData && profData.isOnboarded) {
            await loadStudentSession(savedUserId);
          } else {
            localStorage.removeItem(STORAGE_USER_KEY);
          }
        }
      } catch (err) {
        console.error("Initialization error:", err);
      } finally {
        setIsBootstrapping(false);
      }
    };

    initializeApp();
  }, []);

  const handleAuthenticated = async (authProfile: StudentProfile) => {
    localStorage.setItem(STORAGE_USER_KEY, authProfile.id);
    setProfile(authProfile);
    try {
      const [cfgData, aData, revData] = await Promise.all([
        api.getConfig(),
        api.getAnalytics(authProfile.id),
        api.getRevisionRecommendations(authProfile.id)
      ]);
      setAiProvider(cfgData.aiProvider || 'Built-in Pedagogical Intelligence');
      setAnalytics(aData);
      setRevisionRecommendations(revData);
    } catch (err) {
      console.error("Session data load error:", err);
    }
    setActiveTopic('');
    setActiveSubject('General Academics');
    setActiveDocId(null);
    setIsAuthenticated(true);
    setCurrentTab('dashboard');
  };

  const handleLogout = () => {
    localStorage.removeItem(STORAGE_USER_KEY);
    setIsAuthenticated(false);
    setAnalytics(null);
    setRevisionRecommendations([]);
    setActiveTopic('');
    setActiveDocId(null);
    setCurrentTab('dashboard');
  };

  const handleUpdateLanguage = async (newLang: LanguageCode) => {
    setProfile(prev => ({ ...prev, preferred_language: newLang }));
    await api.saveProfile({ ...profile, preferred_language: newLang }, profile.id);
  };

  const handleUpdateProfile = async (updated: Partial<StudentProfile>) => {
    const merged = { ...profile, ...updated, isOnboarded: true };
    setProfile(merged);
    await api.saveProfile(merged, profile.id);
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

  if (isBootstrapping) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-slate-50 text-slate-600 text-sm font-bold">
        Loading LEARNMATE AI...
      </div>
    );
  }

  if (!isAuthenticated) {
    return <RegistrationPage onAuthenticated={handleAuthenticated} />;
  }

  return (
    <div className="min-h-screen flex flex-col text-slate-800">
      {/* Top Navigation */}
      <Navbar
        currentTab={currentTab}
        onSelectTab={setCurrentTab}
        profile={profile}
        onChangeLanguage={handleUpdateLanguage}
        aiProvider={aiProvider}
        onLogout={handleLogout}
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
            onChangeLanguage={handleUpdateLanguage}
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
            initialDocId={activeDocId}
            language={profile.preferred_language}
            voiceSpeed={profile.voice_speed}
            userId={profile.id}
            onReteachInWorkspace={handleOpenWorkspace}
          />
        )}

        {currentTab === 'teach_back' && (
          <TeachMeBackView
            initialTopic={activeTopic}
            initialSubject={activeSubject}
            initialDocId={activeDocId}
            userId={profile.id}
            language={profile.preferred_language}
            onReturnToWorkspace={handleOpenWorkspace}
          />
        )}

        {currentTab === 'language_bridge' && (
          <LanguageBridgeView
            initialTopic={activeTopic}
            initialDocId={activeDocId}
            userId={profile.id}
            regionalLanguage={profile.preferred_language}
            voiceSpeed={profile.voice_speed}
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
      <footer className="glass-nav py-5 px-4 sm:px-6 mt-12 text-center text-xs text-slate-500">
        <div className="max-w-7xl mx-auto flex flex-col sm:flex-row items-center justify-between gap-3">
          <div className="flex items-center gap-2">
            <span className="font-extrabold text-slate-900">LEARNMATE AI</span>
            <span>•</span>
            <span className="font-semibold text-primary-700">LEARN WITHOUT FEAR.</span>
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
