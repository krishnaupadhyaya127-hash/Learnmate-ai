import {
  LanguageCode,
  LessonData,
  QuizData,
  QuizResult,
  LanguageBridgeData,
  ExamMarksGuide,
  TeachBackResult
} from '../types';

const SCRIPT_REGEX: Record<string, RegExp> = {
  kn: /[\u0C80-\u0CFF]/,
  hi: /[\u0900-\u097F]/,
  te: /[\u0C00-\u0C7F]/,
};

const clientCache = new Map<string, string>();

export function hasTargetScript(text: string | undefined, lang: string): boolean {
  if (!text || lang === 'en') return true;
  const rx = SCRIPT_REGEX[lang];
  if (!rx) return true;
  return rx.test(text);
}

function chunkText(text: string, maxLen = 1400): string[] {
  if (text.length <= maxLen) return [text];
  const chunks: string[] = [];
  let cur = '';
  for (const line of text.split('\n')) {
    if (cur.length + line.length + 1 <= maxLen) {
      cur = cur ? `${cur}\n${line}` : line;
    } else {
      if (cur) chunks.push(cur);
      cur = line.slice(0, maxLen);
    }
  }
  if (cur) chunks.push(cur);
  return chunks;
}

export async function translateTextViaBrowser(text: string, targetLang: LanguageCode | string): Promise<string> {
  if (!text || !text.trim() || targetLang === 'en' || !SCRIPT_REGEX[targetLang]) {
    return text;
  }
  const cacheKey = `${targetLang}::${text}`;
  const cached = clientCache.get(cacheKey);
  if (cached) return cached;

  const mathTokens: string[] = [];
  const protectedText = text.replace(/\$\$[\s\S]*?\$\$|\$[^$]+\$/g, (m) => {
    const id = mathTokens.length;
    mathTokens.push(m);
    return ` [[M_${id}]] `;
  });

  const chunks = chunkText(protectedText, 1400);
  const outChunks: string[] = [];

  for (const chunk of chunks) {
    const url = `https://translate.googleapis.com/translate_a/single?client=gtx&sl=auto&tl=${encodeURIComponent(
      targetLang
    )}&dt=t&q=${encodeURIComponent(chunk)}`;
    const res = await fetch(url);
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    const data = await res.json();
    const translated = Array.isArray(data?.[0])
      ? data[0].map((part: any) => (part && part[0] ? String(part[0]) : '')).join('')
      : chunk;
    outChunks.push(translated);
  }

  let result = outChunks.join('\n').trim();
  mathTokens.forEach((expr, idx) => {
    const re = new RegExp(`\\[\\[\\s*M_${idx}\\s*\\]\\]`, 'g');
    result = result.replace(re, expr);
  });

  clientCache.set(cacheKey, result);
  return result;
}

async function translateBatchViaBrowser(items: string[], targetLang: string): Promise<string[]> {
  if (!items.length || targetLang === 'en') return items;
  const sep = '\n@@@LMS@@@\n';
  const joined = items.join(sep);
  const trJoined = await translateTextViaBrowser(joined, targetLang);
  const parts = trJoined.split(/\s*@@@\s*LMS\s*@@@\s*/).map((s) => s.trim());
  if (parts.length === items.length) return parts;
  return Promise.all(items.map((s) => (s && s.trim() ? translateTextViaBrowser(s, targetLang) : Promise.resolve(s))));
}

async function translateMarkdownViaBrowser(md: string, targetLang: string): Promise<string> {
  if (!md || targetLang === 'en') return md;
  const lines = md.split('\n');
  const prefixes: Array<string | null> = [];
  const bodies: string[] = [];
  const indices: number[] = [];

  lines.forEach((line, i) => {
    const trimmed = line.trim();
    if (!trimmed || trimmed.startsWith('$$') || trimmed.startsWith('---')) {
      prefixes[i] = null;
      return;
    }
    const m = line.match(/^(\s*(?:#{1,6}\s+|-\s+|\*\s+|\d+\.\s+|>\s+))(.*)$/);
    const prefix = m ? m[1] : '';
    const body = m ? m[2] : line;
    if (!body.trim()) {
      prefixes[i] = null;
      return;
    }
    prefixes[i] = prefix;
    bodies.push(body);
    indices.push(i);
  });

  if (bodies.length === 0) return md;
  const trBodies = await translateBatchViaBrowser(bodies, targetLang);
  const out = [...lines];
  indices.forEach((lineIdx, pos) => {
    out[lineIdx] = `${prefixes[lineIdx] || ''}${trBodies[pos]}`;
  });
  return out.join('\n');
}

export async function ensureLocalizedLesson(lesson: LessonData, targetLang: LanguageCode | string): Promise<LessonData> {
  if (!lesson || targetLang === 'en') return lesson;
  const needsTranslation =
    Boolean(lesson.translationWarning) ||
    !hasTargetScript(lesson.content, targetLang) ||
    !hasTargetScript(lesson.title, targetLang);

  if (!needsTranslation) return lesson;

  try {
    const metaList = [
      lesson.title || '',
      lesson.summary || '',
      lesson.encouragement || '',
      lesson.checkQuestion || '',
      ...(lesson.followUpSuggestions || []),
    ];
    const [trContent, trMeta] = await Promise.all([
      translateMarkdownViaBrowser(lesson.content || '', targetLang),
      translateBatchViaBrowser(metaList, targetLang),
    ]);

    let localizedVisual = lesson.visual;
    if (lesson.visual) {
      const steps = lesson.visual.explanationSteps || [];
      const visInputs = [
        lesson.visual.title || '',
        lesson.visual.description || '',
        lesson.visual.visualData?.centerTopic || '',
        ...steps.map((s) => s.text || ''),
      ];
      const visOut = await translateBatchViaBrowser(visInputs, targetLang);
      localizedVisual = {
        ...lesson.visual,
        title: visOut[0] || lesson.visual.title,
        description: visOut[1] || lesson.visual.description,
        visualData: lesson.visual.visualData
          ? { ...lesson.visual.visualData, centerTopic: visOut[2] || lesson.visual.visualData.centerTopic }
          : undefined,
        explanationSteps: steps.map((st, idx) => ({
          ...st,
          text: visOut[3 + idx] || st.text,
        })),
      };
    }

    return {
      ...lesson,
      language: targetLang as LanguageCode,
      title: trMeta[0] || lesson.title,
      summary: trMeta[1] || lesson.summary,
      encouragement: trMeta[2] || lesson.encouragement,
      checkQuestion: lesson.checkQuestion ? trMeta[3] || lesson.checkQuestion : lesson.checkQuestion,
      followUpSuggestions: trMeta.slice(4),
      content: trContent,
      visual: localizedVisual,
      translationWarning: undefined,
    };
  } catch (err) {
    console.warn('Browser translation fallback skipped:', err);
    return lesson;
  }
}

export async function ensureLocalizedQuiz(quiz: QuizData, targetLang: LanguageCode | string): Promise<QuizData> {
  if (!quiz || targetLang === 'en' || !quiz.questions?.length) return quiz;
  if (hasTargetScript(quiz.questions[0].question, targetLang)) return quiz;

  try {
    const flat: string[] = [];
    for (const q of quiz.questions) {
      flat.push(q.question, ...(q.options || []), q.explanation || '', q.commonMisconception || '');
    }
    const tr = await translateBatchViaBrowser(flat, targetLang);
    let pos = 0;
    const trQuestions = quiz.questions.map((q) => {
      const optLen = (q.options || []).length;
      const question = tr[pos++];
      const options = tr.slice(pos, pos + optLen);
      pos += optLen;
      const explanation = tr[pos++];
      const commonMisconception = tr[pos++];
      return { ...q, question, options, explanation, commonMisconception };
    });
    return { ...quiz, language: targetLang as LanguageCode, questions: trQuestions };
  } catch {
    return quiz;
  }
}

export async function ensureLocalizedQuizResult(res: QuizResult, targetLang: LanguageCode | string): Promise<QuizResult> {
  if (!res || targetLang === 'en' || hasTargetScript(res.feedback, targetLang)) return res;
  try {
    const feedback = await translateTextViaBrowser(res.feedback, targetLang);
    return { ...res, feedback };
  } catch {
    return res;
  }
}

export async function ensureLocalizedBridge(data: LanguageBridgeData, targetLang: LanguageCode | string): Promise<LanguageBridgeData> {
  if (!data || targetLang === 'en' || !data.bilingualGlossary?.length) return data;
  if (hasTargetScript(data.bilingualGlossary[0].regional, targetLang)) return data;
  try {
    const items = [
      data.bridgePrompt || '',
      ...data.bilingualGlossary.map((g) => g.regional || `${g.english} — ${g.definition}`),
    ];
    const tr = await translateBatchViaBrowser(items, targetLang);
    return {
      ...data,
      bridgePrompt: tr[0] || data.bridgePrompt,
      bilingualGlossary: data.bilingualGlossary.map((g, i) => ({
        ...g,
        regional: tr[1 + i] || g.regional,
      })),
    };
  } catch {
    return data;
  }
}

export async function ensureLocalizedMarksGuide(guide: ExamMarksGuide, targetLang: LanguageCode | string): Promise<ExamMarksGuide> {
  if (!guide || targetLang === 'en' || hasTargetScript(guide.modelAnswer, targetLang)) return guide;
  try {
    const meta = [
      guide.recommendedWordCount || '',
      guide.expectedPages || '',
      ...(guide.keyChecklist || []),
      ...(guide.markingRubric || []).map((r) => r.component),
    ];
    const [trModel, trMeta] = await Promise.all([
      translateMarkdownViaBrowser(guide.modelAnswer || '', targetLang),
      translateBatchViaBrowser(meta, targetLang),
    ]);
    const cLen = (guide.keyChecklist || []).length;
    return {
      ...guide,
      recommendedWordCount: trMeta[0] || guide.recommendedWordCount,
      expectedPages: trMeta[1] || guide.expectedPages,
      keyChecklist: trMeta.slice(2, 2 + cLen),
      markingRubric: (guide.markingRubric || []).map((r, i) => ({
        ...r,
        component: trMeta[2 + cLen + i] || r.component,
      })),
      modelAnswer: trModel,
    };
  } catch {
    return guide;
  }
}

export async function ensureLocalizedTeachBack(res: TeachBackResult, targetLang: LanguageCode | string): Promise<TeachBackResult> {
  if (!res || targetLang === 'en' || hasTargetScript(res.feedback, targetLang)) return res;
  try {
    const items = [
      res.feedback || '',
      ...(res.keyPointsCovered || []),
      ...(res.missingPoints || []),
      res.academicEnglishTip || '',
    ];
    const tr = await translateBatchViaBrowser(items, targetLang);
    const kpLen = (res.keyPointsCovered || []).length;
    const mpLen = (res.missingPoints || []).length;
    return {
      ...res,
      feedback: tr[0] || res.feedback,
      keyPointsCovered: tr.slice(1, 1 + kpLen),
      missingPoints: tr.slice(1 + kpLen, 1 + kpLen + mpLen),
      academicEnglishTip: res.academicEnglishTip ? tr[1 + kpLen + mpLen] || res.academicEnglishTip : res.academicEnglishTip,
    };
  } catch {
    return res;
  }
}
