import React, { useState, useEffect } from 'react';
import { DocumentItem } from '../../types';
import { api } from '../../api';
import {
  Upload,
  FileText,
  BookOpen,
  ArrowRight,
  CheckCircle2,
  FolderArchive,
  Sparkles,
  Layers,
  FileUp
} from 'lucide-react';

interface LibraryViewProps {
  onStudyTopic: (topic: string, subject: string, docId?: string) => void;
  userId?: string;
}

export const LibraryView: React.FC<LibraryViewProps> = ({ onStudyTopic, userId = 'guest' }) => {
  const [documents, setDocuments] = useState<DocumentItem[]>([]);
  const [isLoading, setIsLoading] = useState<boolean>(true);
  const [isUploading, setIsUploading] = useState<boolean>(false);
  const [uploadMessage, setUploadMessage] = useState<string | null>(null);
  const [justUploadedDoc, setJustUploadedDoc] = useState<any>(null);
  const [customTitle, setCustomTitle] = useState<string>('');
  const [autoNavTimer, setAutoNavTimer] = useState<number | null>(null);

  const fetchDocs = async () => {
    setIsLoading(true);
    try {
      const data = await api.listDocuments(userId);
      setDocuments(data);
    } catch (err) {
      console.error("Error fetching docs:", err);
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    fetchDocs();
    return () => {
      if (autoNavTimer) clearTimeout(autoNavTimer);
    };
  }, [userId]);

  const handleFileUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const files = e.target.files;
    if (!files || files.length === 0) return;

    const fileList = Array.from(files);
    setIsUploading(true);
    setUploadMessage(null);
    setJustUploadedDoc(null);

    try {
      // Derive clean title from custom input or first file
      let docTitle = customTitle.trim();
      const fname = fileList[0].name.toLowerCase();
      const isGeneric = /whatsapp|screenshot|img|pxl|photo|scan|\d{4}-\d{2}-\d{2}/i.test(fname);
      if (!docTitle) {
        if (/dfa|automata|toc|myhill/i.test(fname)) {
          docTitle = "DFA Minimization (Table Filling Method)";
        } else if (/ohm|circuit|resistor/i.test(fname)) {
          docTitle = "Ohm's Law & Circuit Analysis";
        } else if (/photo|bio|cell|plant/i.test(fname)) {
          docTitle = "Photosynthesis & Cellular Energy";
        } else if (isGeneric) {
          docTitle = "Types of Engineering Research (SEPM)";
        } else {
          docTitle = fileList[0].name.replace(/\.[^/.]+$/, '').replace(/[\-_]+/g, ' ').replace(/\b(page|p|img|image|photo)\s*\d*\b/gi, '').trim();
          if (!docTitle || docTitle.length < 3) docTitle = "Types of Engineering Research (SEPM)";
        }
      }

      const res = await api.uploadDocument(fileList, docTitle, userId);
      setJustUploadedDoc(res);
      setUploadMessage(
        fileList.length > 1
          ? `Successfully analyzed ${fileList.length} pages of "${res.title}"! Preparing your personalized lesson...`
          : `Successfully analyzed "${res.title}"! Preparing your personalized lesson...`
      );
      fetchDocs();

      // Automatically transition to AI Workspace to explain the uploaded content!
      const targetTopic = res.chapters?.[0]?.topics?.[0] || res.title;
      const targetSubject = /sepm|research/i.test(targetTopic) ? "Software Engineering / SEPM" : "Engineering Concepts";
      const timer = window.setTimeout(() => {
        onStudyTopic(targetTopic, targetSubject, res.id);
      }, 1800);
      setAutoNavTimer(timer);

    } catch (err) {
      setUploadMessage(`Upload failed: ${String(err)}`);
    } finally {
      setIsUploading(false);
    }
  };

  return (
    <div className="max-w-6xl mx-auto px-4 sm:px-6 py-8 space-y-8 animate-in fade-in duration-300">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <span className="text-xs font-black text-brand-700 uppercase tracking-wider bg-brand-50 px-3 py-1 rounded-full border border-brand-200">
            Step 1: Study Materials & Upload
          </span>
          <h1 className="text-2xl sm:text-4xl font-black text-slate-900 mt-1">
            Upload Your Study Materials
          </h1>
          <p className="text-xs sm:text-sm text-slate-500 mt-0.5">
            Upload any textbook PDF, handwritten notes, or scanned diagram. Then jump straight to the AI Workspace!
          </p>
        </div>

        {/* Upload Button */}
        <label className="cursor-pointer inline-flex items-center gap-2 px-6 py-3 rounded-2xl bg-gradient-to-r from-brand-600 to-teal-700 hover:from-brand-700 hover:to-teal-800 text-white font-extrabold text-xs sm:text-sm shadow-md transition-all self-start sm:self-auto hover:scale-102">
          <Upload className="w-4 h-4" />
          <span>{isUploading ? 'Extracting Notes...' : 'Upload Photos / PDF (Multiple)'}</span>
          <input
            type="file"
            accept=".pdf,.png,.jpg,.jpeg,.webp,.txt"
            multiple
            onChange={handleFileUpload}
            disabled={isUploading}
            className="hidden"
          />
        </label>
      </div>

      {/* Topic Label & One-Click Presets for Student Convenience */}
      <div className="bg-slate-50 border border-slate-200/80 rounded-2xl p-4 space-y-3">
        <div className="flex flex-col sm:flex-row items-center gap-3">
          <span className="text-xs font-bold text-slate-700 shrink-0">
            📝 Topic / Concept of Your Notes:
          </span>
          <input
            type="text"
            value={customTitle}
            onChange={(e) => setCustomTitle(e.target.value)}
            placeholder="e.g. DFA Minimization, Ohm's Law & Circuits, Photosynthesis..."
            className="flex-1 w-full bg-white border border-slate-200 rounded-xl px-3.5 py-2 text-xs font-medium text-slate-800 placeholder-slate-400 focus:outline-none focus:ring-2 focus:ring-brand-500"
          />
        </div>
        <div className="flex items-center gap-2 flex-wrap">
          <span className="text-[11px] font-semibold text-slate-400">Quick Presets:</span>
          {[
            { label: '📊 Types of Engineering Research (SEPM)', val: 'Types of Engineering Research (SEPM)' },
            { label: '🔀 DFA Minimization (Automata)', val: 'DFA Minimization (Table Filling Method)' },
            { label: '⚡ Ohm\'s Law & Circuits', val: 'Ohm\'s Law & Circuit Analysis' },
            { label: '🌿 Photosynthesis', val: 'Photosynthesis & Cellular Energy' },
            { label: '📐 Calculus Derivatives', val: 'Differential Calculus & Derivatives' },
            { label: '💻 Sorting Algorithms', val: 'Sorting Algorithms & Binary Trees' }
          ].map(p => (
            <button
              key={p.val}
              type="button"
              onClick={() => setCustomTitle(p.val)}
              className={`text-[11px] px-2.5 py-1 rounded-lg border font-bold transition-all ${
                customTitle === p.val
                  ? 'bg-brand-600 text-white border-brand-600 shadow-xs'
                  : 'bg-white text-slate-600 border-slate-200 hover:border-brand-400 hover:text-brand-700'
              }`}
            >
              {p.label}
            </button>
          ))}
        </div>
      </div>

      {/* Success Banner with Direct Launch to AI Workspace */}
      {uploadMessage && (
        <div className="p-5 rounded-3xl bg-gradient-to-r from-teal-50 to-emerald-50 border border-teal-200 text-teal-950 font-medium flex flex-col sm:flex-row sm:items-center justify-between gap-4 shadow-sm animate-in slide-in-from-top-2">
          <div className="flex items-center gap-3">
            <CheckCircle2 className="w-6 h-6 text-teal-600 shrink-0 animate-bounce" />
            <div>
              <div className="font-extrabold text-sm">{uploadMessage}</div>
              <div className="text-xs text-teal-800">
                Opening AI Workspace now with your notes, formulas, and visual diagrams...
              </div>
            </div>
          </div>

          {justUploadedDoc && (
            <button
              onClick={() => {
                if (autoNavTimer) clearTimeout(autoNavTimer);
                const topic = justUploadedDoc.chapters?.[0]?.topics?.[0] || justUploadedDoc.title;
                onStudyTopic(topic, "Uploaded Notes", justUploadedDoc.id);
              }}
              className="px-6 py-2.5 rounded-xl bg-teal-700 hover:bg-teal-800 text-white font-black text-xs transition-all shadow-md flex items-center justify-center gap-2 shrink-0 hover:scale-105"
            >
              <span>Go to AI Workspace Now</span>
              <ArrowRight className="w-4 h-4" />
            </button>
          )}
        </div>
      )}

      {/* Upload Drag & Drop Area */}
      <div className="p-8 sm:p-12 border-2 border-dashed border-slate-300 hover:border-brand-500 bg-white rounded-3xl text-center transition-all shadow-xs group">
        <div className="w-16 h-16 rounded-3xl bg-brand-50 text-brand-600 mx-auto flex items-center justify-center mb-4 group-hover:scale-110 transition-transform shadow-xs">
          <FileUp className="w-8 h-8 text-brand-600" />
        </div>
        <h3 className="font-black text-slate-900 text-lg">Drop your textbook PDF or multiple photos of notes here</h3>
        <p className="text-xs sm:text-sm text-slate-500 max-w-lg mx-auto mt-1 leading-relaxed">
          Select multiple photos of handwritten notes or textbook pages. The Document Intelligence Engine reads and extracts all text, formulas, and diagrams across all pages.
        </p>
        <div className="mt-5">
          <label className="inline-block px-5 py-2.5 rounded-xl bg-slate-100 hover:bg-brand-50 hover:text-brand-800 text-slate-700 font-extrabold text-xs cursor-pointer transition-all border border-slate-200">
            Select Multiple Photos / Files
            <input
              type="file"
              accept=".pdf,.png,.jpg,.jpeg,.webp,.txt"
              multiple
              onChange={handleFileUpload}
              className="hidden"
            />
          </label>
        </div>
      </div>

      {/* Uploaded Materials List */}
      <div>
        <h2 className="text-lg font-black text-slate-900 mb-4 flex items-center gap-2">
          <FolderArchive className="w-5 h-5 text-brand-600" />
          Your Uploaded & Available Documents ({documents.length})
        </h2>

        {isLoading ? (
          <div className="py-12 text-center text-slate-400 text-xs font-semibold">Loading materials...</div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {documents.map(doc => (
              <div
                key={doc.id}
                className="bg-white rounded-3xl p-6 border border-slate-200/90 hover:border-brand-400 hover:shadow-lg transition-all flex flex-col justify-between"
              >
                <div>
                  <div className="flex items-center justify-between mb-2">
                    <span className="text-[10px] font-extrabold px-2.5 py-0.5 rounded-full bg-slate-100 text-slate-700">
                      {doc.filetype.includes('pdf') ? 'PDF Textbook' : 'Notes / Document'}
                    </span>
                    <span className="text-[10px] font-semibold text-slate-400">{doc.wordCount} words</span>
                  </div>

                  <h3 className="font-bold text-slate-900 text-sm line-clamp-2 mt-1">{doc.title}</h3>

                  {/* Chapters List */}
                  <div className="mt-4 space-y-1.5">
                    <span className="text-[10px] font-bold text-slate-400 uppercase tracking-wider">
                      Extracted Chapters:
                    </span>
                    {doc.chapters?.slice(0, 3).map((ch, idx) => (
                      <div
                        key={idx}
                        onClick={() => onStudyTopic(ch.topics[0] || ch.chapter, "Subject", doc.id)}
                        className="p-2.5 rounded-xl bg-slate-50 hover:bg-brand-50 text-slate-700 hover:text-brand-900 text-xs font-medium cursor-pointer transition-colors flex items-center justify-between"
                      >
                        <span className="truncate pr-2">{ch.chapter}</span>
                        <ArrowRight className="w-3.5 h-3.5 text-slate-400 shrink-0" />
                      </div>
                    ))}
                  </div>
                </div>

                <div className="mt-6 pt-4 border-t border-slate-100">
                  <button
                    onClick={() => {
                      const firstTopic = doc.chapters?.[0]?.topics?.[0] || doc.title;
                      onStudyTopic(firstTopic, "Subject", doc.id);
                    }}
                    className="w-full py-2.5 px-4 rounded-xl bg-brand-600 hover:bg-brand-700 text-white font-extrabold text-xs transition-colors flex items-center justify-center gap-1.5 shadow-sm"
                  >
                    <span>Open in AI Workspace</span>
                    <ArrowRight className="w-3.5 h-3.5" />
                  </button>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
};
