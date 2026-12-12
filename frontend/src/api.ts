import {
  StudentProfile,
  DocumentItem,
  LessonData,
  QuizData,
  QuizResult,
  TeachBackResult,
  LanguageBridgeData,
  AnalyticsSummary,
  RevisionRecommendation
} from './types';
import {
  hasTargetScript,
  translateTextViaBrowser,
  ensureLocalizedLesson,
  ensureLocalizedQuiz,
  ensureLocalizedQuizResult,
  ensureLocalizedBridge,
  ensureLocalizedMarksGuide,
  ensureLocalizedTeachBack
} from './utils/clientTranslator';

const BASE_URL = '/api';

export const api = {
  async getHealth() {
    const res = await fetch(`${BASE_URL}/health`);
    return res.json();
  },

  async getConfig() {
    const res = await fetch(`${BASE_URL}/config`);
    return res.json();
  },

  async registerStudent(payload: {
    name: string;
    mobile_number: string;
    academic_level?: string;
    preferred_language?: string;
  }): Promise<{ status: string; profile: StudentProfile; detail?: string }> {
    const res = await fetch(`${BASE_URL}/auth/register`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload)
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || 'Registration failed');
    return data;
  },

  async loginStudent(mobile_number: string): Promise<{ status: string; profile: StudentProfile; detail?: string }> {
    const res = await fetch(`${BASE_URL}/auth/login`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ mobile_number })
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || 'Sign in failed');
    return data;
  },

  async getProfile(userId = 'guest'): Promise<StudentProfile> {
    const res = await fetch(`${BASE_URL}/profile?user_id=${userId}`);
    return res.json();
  },

  async saveProfile(profile: Partial<StudentProfile>, userId = 'guest'): Promise<{ status: string }> {
    const res = await fetch(`${BASE_URL}/profile?user_id=${userId}`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(profile)
    });
    return res.json();
  },

  async listDocuments(userId = 'guest'): Promise<DocumentItem[]> {
    const res = await fetch(`${BASE_URL}/documents?user_id=${userId}`);
    return res.json();
  },

  async getDocument(docId: string, userId = 'guest'): Promise<DocumentItem> {
    const res = await fetch(`${BASE_URL}/documents/${docId}?user_id=${encodeURIComponent(userId)}`);
    return res.json();
  },

  async deleteDocument(docId: string, userId = 'guest'): Promise<{ deleted: boolean; chunksRemoved?: number }> {
    const res = await fetch(`${BASE_URL}/documents/${docId}?user_id=${encodeURIComponent(userId)}`, {
      method: 'DELETE'
    });
    return res.json();
  },

  async uploadDocument(files: File | File[], title?: string, userId = 'guest'): Promise<any> {
    const formData = new FormData();
    if (Array.isArray(files)) {
      files.forEach(f => formData.append('files', f));
      if (files.length === 1) {
        formData.append('file', files[0]);
      }
    } else {
      formData.append('file', files);
      formData.append('files', files);
    }
    if (title) formData.append('title', title);
    formData.append('user_id', userId);

    const controller = new AbortController();
    const timeoutId = window.setTimeout(() => controller.abort(), 90000);
    try {
      const res = await fetch(`${BASE_URL}/documents/upload`, {
        method: 'POST',
        body: formData,
        signal: controller.signal
      });
      const rawText = await res.text();
      try {
        const parsed = JSON.parse(rawText);
        if (!res.ok && parsed && !parsed.error) {
          return { readable: false, status: 'error', error: parsed.detail || `Server returned status ${res.status}` };
        }
        return parsed;
      } catch {
        return {
          readable: false,
          status: 'error',
          error: res.status === 502 || res.status === 504
            ? 'Server took too long to process this file (cloud free-tier timeout). Try uploading 1–2 cropped/clear pages at a time or a PDF.'
            : `Unexpected server response (HTTP ${res.status}). Please retry in a few seconds.`
        };
      }
    } catch (err: any) {
      return {
        readable: false,
        status: 'error',
        error: err?.name === 'AbortError'
          ? 'Upload timed out after 90 seconds. Try uploading a PDF or 1–2 pages at a time.'
          : `Network error during upload: ${String(err)}`
      };
    } finally {
      window.clearTimeout(timeoutId);
    }
  },

  async generateLesson(params: {
    topic: string;
    subject?: string;
    academic_level?: string;
    language?: string;
    explanation_mode?: string;
    document_id?: string | null;
    user_id?: string;
  }): Promise<LessonData> {
    const res = await fetch(`${BASE_URL}/lessons/generate`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(params)
    });
    const data = await res.json();
    return ensureLocalizedLesson(data, params.language || 'en');
  },

  async askDoubt(params: {
    lesson_id: string;
    question: string;
    language?: string;
    explanation_mode?: string;
    user_id?: string;
  }) {
    const res = await fetch(`${BASE_URL}/lessons/doubt`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(params)
    });
    const data = await res.json();
    const targetLang = params.language || 'en';
    if (targetLang !== 'en' && data?.text && !hasTargetScript(data.text, targetLang)) {
      try {
        data.text = await translateTextViaBrowser(data.text, targetLang);
      } catch {}
    }
    return data;
  },

  async getQuiz(topic: string, subject = 'General Academics', language = 'en', documentId?: string | null, userId = 'guest'): Promise<QuizData> {
    const docParam = documentId ? `&document_id=${encodeURIComponent(documentId)}` : '';
    const res = await fetch(`${BASE_URL}/assessments/quiz?topic=${encodeURIComponent(topic)}&subject=${encodeURIComponent(subject)}&language=${language}&user_id=${encodeURIComponent(userId)}${docParam}`);
    const data = await res.json();
    return ensureLocalizedQuiz(data, language);
  },

  async evaluateQuiz(payload: {
    user_id: string;
    topic: string;
    subject: string;
    questions: any[];
    student_answers: Record<string, number>;
    lesson_id?: string | null;
    language?: string;
  }): Promise<QuizResult> {
    const res = await fetch(`${BASE_URL}/assessments/evaluate`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload)
    });
    const data = await res.json();
    return ensureLocalizedQuizResult(data, payload.language || 'en');
  },

  async evaluateTeachBack(payload: {
    user_id: string;
    topic: string;
    subject: string;
    student_explanation: string;
    input_language: string;
    document_id?: string | null;
  }): Promise<TeachBackResult> {
    const res = await fetch(`${BASE_URL}/teach-back/evaluate`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload)
    });
    const data = await res.json();
    return ensureLocalizedTeachBack(data, payload.input_language || 'en');
  },

  async getLanguageBridge(topic: string, regionalLang = 'kn', documentId?: string | null, userId = 'guest'): Promise<LanguageBridgeData> {
    const docParam = documentId ? `&document_id=${encodeURIComponent(documentId)}` : '';
    const res = await fetch(`${BASE_URL}/language-bridge?topic=${encodeURIComponent(topic)}&regional_language=${regionalLang}&user_id=${encodeURIComponent(userId)}${docParam}`);
    const data = await res.json();
    return ensureLocalizedBridge(data, regionalLang);
  },

  async getAnalytics(userId = 'guest'): Promise<AnalyticsSummary> {
    const res = await fetch(`${BASE_URL}/analytics?user_id=${userId}`);
    return res.json();
  },

  async getRevisionRecommendations(userId = 'guest'): Promise<RevisionRecommendation[]> {
    const res = await fetch(`${BASE_URL}/revision?user_id=${userId}`);
    return res.json();
  },

  async getKnowledgeMap(subject = 'Physics') {
    const res = await fetch(`${BASE_URL}/knowledge-map?subject=${encodeURIComponent(subject)}`);
    return res.json();
  },

  async getExamMarksGuide(topic: string, marks = 5, subject = 'General', language = 'en') {
    const res = await fetch(`${BASE_URL}/lessons/exam-marks-guide?topic=${encodeURIComponent(topic)}&marks=${marks}&subject=${encodeURIComponent(subject)}&language=${language}`);
    const data = await res.json();
    return ensureLocalizedMarksGuide(data, language);
  },

  async updateGeminiKey(apiKey: string) {
    const res = await fetch(`${BASE_URL}/settings/gemini-key`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ api_key: apiKey })
    });
    return res.json();
  }
};
