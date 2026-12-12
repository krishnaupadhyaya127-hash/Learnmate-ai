export type AcademicLevel = 'school' | 'pu' | 'degree';
export type LanguageCode = 'kn' | 'en' | 'hi' | 'te';
export type ExplanationModeId = 'simple' | 'detailed' | 'realworld' | 'technical' | 'exam' | 'mathematical';

export interface StudentProfile {
  id: string;
  name: string;
  mobile_masked?: string | null;
  academic_level: AcademicLevel;
  stream: string;
  subjects: string[];
  preferred_language: LanguageCode;
  voice_speed: number;
  explanation_style: ExplanationModeId;
  isOnboarded?: boolean;
}

export interface SourceCitation {
  chunkId: string;
  documentId: string;
  documentTitle: string;
  pageNumber: number;
  sectionHeading: string;
  score: number;
  label: string;
}

export interface DocumentItem {
  id: string;
  userId: string;
  title: string;
  filename: string;
  filetype: string;
  wordCount: number;
  indexingStatus?: string;
  chunkCount?: number;
  chapters: Array<{ chapter: string; topics: string[] }>;
  createdAt: string;
}

export interface VisualExplanationStep {
  step: number;
  text: string;
  highlight: string;
}

export interface VisualParamControl {
  name: string;
  label: string;
  min?: number;
  max?: number;
  step?: number;
  unit?: string;
  options?: string[];
}

export interface VisualConcept {
  id: string;
  family?: string;
  title: string;
  subject: string;
  type: string;
  availableViews?: string[];
  isIllustrative?: boolean;
  chartSpec?: {
    kind: string;
    title?: string;
    xLabel?: string;
    yLabel?: string;
    data?: Array<{ label: string; value: number }>;
  };
  algorithmMeta?: {
    algorithmKey: string;
    name: string;
    category: string;
    defaultInput: number[];
    defaultTarget?: number;
    complexity: {
      best: string;
      average: string;
      worst: string;
      space: string;
    };
    pseudocode: string[];
  };
  description: string;
  formula: string;
  defaultParams: Record<string, any>;
  paramControls: VisualParamControl[];
  visualData?: {
    centerTopic: string;
    nodes: string[];
    comparisons: Array<{ left: string; right: string; detail: string }>;
  };
  explanationSteps: VisualExplanationStep[];
  educationalVideos: Array<{ title: string; source: string; url: string }>;
}

export interface LessonData {
  id: string;
  userId: string;
  documentId?: string | null;
  topic: string;
  subject: string;
  academicLevel: AcademicLevel;
  language: LanguageCode;
  explanationMode: ExplanationModeId;
  title: string;
  summary: string;
  content: string;
  encouragement: string;
  checkQuestion?: string;
  followUpSuggestions: string[];
  visual: VisualConcept;
  sources?: SourceCitation[];
  translationWarning?: string;
  provider: string;
  createdAt: string;
}

export interface QuizQuestion {
  id: string;
  type: 'mcq' | 'conceptual' | 'application';
  difficulty: 'easy' | 'medium' | 'hard';
  question: string;
  options: string[];
  correctAnswerIndex: number;
  explanation: string;
  commonMisconception?: string;
}

export interface QuizData {
  quizId: string;
  topic: string;
  subject: string;
  language: string;
  totalQuestions: number;
  questions: QuizQuestion[];
}

export interface QuizResult {
  assessmentId: string;
  topic: string;
  score: number;
  totalQuestions: number;
  percentage: number;
  status: 'mastered' | 'practicing' | 'needs_revision';
  feedback: string;
  detailedResults: Array<{
    questionId: string;
    question: string;
    selected: number;
    correctAnswer: number;
    isCorrect: boolean;
    explanation: string;
    misconception?: string;
  }>;
  misconceptions: Array<{
    questionId: string;
    questionText: string;
    misconception: string;
    correction: string;
  }>;
}

export interface TeachBackResult {
  sessionId?: string;
  conceptualScore: number;
  fluencyScore: number;
  feedback: string;
  keyPointsCovered: string[];
  missingPoints: string[];
  academicEnglishTip?: string;
  createdAt?: string;
}

export interface LanguageBridgeData {
  topic: string;
  regionalLanguage: string;
  domain: string;
  bilingualGlossary: Array<{
    regional: string;
    english: string;
    definition: string;
  }>;
  sentenceTemplates: Array<{
    id: string;
    purpose: string;
    pattern: string;
    example: string;
  }>;
  bridgePrompt: string;
}

export interface AnalyticsSummary {
  userId: string;
  totalLessons: number;
  distinctTopics: number;
  totalQuizzes: number;
  averageQuizScore: number;
  teachBackStats: {
    totalSessions: number;
    averageConceptualScore: number;
    averageFluencyScore: number;
  };
  conceptMastery: Array<{
    topic: string;
    subject: string;
    score: number;
    attempts: number;
    status: 'mastered' | 'practicing' | 'needs_revision';
    lastAssessed: string;
  }>;
  strongTopics: Array<any>;
  topicsNeedingRevision: Array<any>;
  misconceptions: Array<{
    topic: string;
    misconception: string;
    correction: string;
    lastSeen: string;
  }>;
  recentLessons: Array<any>;
}

export interface RevisionRecommendation {
  id: string;
  topic: string;
  subject: string;
  urgency: string;
  currentMastery: number;
  recommendedAction: string;
  encouragingMessage: string;
  scheduledDate: string;
}

export interface ExamMarksGuide {
  topic: string;
  marks: number;
  recommendedWordCount: string;
  expectedPages: string;
  recommendedTimeMinutes: number;
  keyChecklist: string[];
  markingRubric: Array<{
    component: string;
    marks: number;
  }>;
  modelAnswer: string;
}
