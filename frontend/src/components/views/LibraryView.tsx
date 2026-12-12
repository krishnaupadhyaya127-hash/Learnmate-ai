import React, { useState, useEffect, useRef } from 'react';
import { DocumentItem } from '../../types';
import { api } from '../../api';
import {
  FileText,
  ArrowRight,
  CheckCircle2,
  FolderArchive,
  FileUp,
  Plus,
  Trash2,
  ChevronLeft,
  ChevronRight,
  AlertTriangle,
  Loader2,
  BookOpen,
  Sparkles
} from 'lucide-react';

interface SelectedUploadItem {
  id: string;
  file: File;
  previewUrl: string | null;
  isImage: boolean;
}

interface LibraryViewProps {
  onStudyTopic: (topic: string, subject: string, docId?: string) => void;
  userId?: string;
}

const MAX_FILES_LIMIT = 15;

export const LibraryView: React.FC<LibraryViewProps> = ({ onStudyTopic, userId = 'guest' }) => {
  const [documents, setDocuments] = useState<DocumentItem[]>([]);
  const [isLoading, setIsLoading] = useState<boolean>(true);
  const [selectedItems, setSelectedItems] = useState<SelectedUploadItem[]>([]);
  const [customTitle, setCustomTitle] = useState<string>('');
  const [isUploading, setIsUploading] = useState<boolean>(false);
  const [uploadProgress, setUploadProgress] = useState<number>(0);
  const [uploadStatusText, setUploadStatusText] = useState<string>('');
  const [uploadMessage, setUploadMessage] = useState<string | null>(null);
  const [uploadError, setUploadError] = useState<string | null>(null);
  const [justUploadedDoc, setJustUploadedDoc] = useState<any>(null);
  const [autoNavTimer, setAutoNavTimer] = useState<number | null>(null);

  const fileInputRef = useRef<HTMLInputElement>(null);
  const addMoreInputRef = useRef<HTMLInputElement>(null);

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

  // Cleanup object URLs on unmount
  useEffect(() => {
    return () => {
      selectedItems.forEach(item => {
        if (item.previewUrl) URL.revokeObjectURL(item.previewUrl);
      });
    };
  }, []);

  const addFilesToQueue = (files: FileList | null) => {
    if (!files || files.length === 0) return;
    setUploadError(null);
    setUploadMessage(null);

    const incoming = Array.from(files);
    if (selectedItems.length + incoming.length > MAX_FILES_LIMIT) {
      setUploadError(
        `Limit reached: You can combine up to ${MAX_FILES_LIMIT} pages/files in one submission (${selectedItems.length} already selected). Please remove some or submit in two batches so no pages are lost.`
      );
      return;
    }

    const newItems: SelectedUploadItem[] = incoming.map((file, idx) => {
      const isImage = file.type.startsWith('image/') || /\.(jpg|jpeg|png|webp|bmp|tiff)$/i.test(file.name);
      return {
        id: `${Date.now()}-${idx}-${Math.random().toString(36).slice(2, 7)}`,
        file,
        previewUrl: isImage ? URL.createObjectURL(file) : null,
        isImage
      };
    });

    setSelectedItems(prev => [...prev, ...newItems]);
  };

  const removeItem = (id: string) => {
    setSelectedItems(prev => {
      const target = prev.find(i => i.id === id);
      if (target?.previewUrl) URL.revokeObjectURL(target.previewUrl);
      return prev.filter(i => i.id !== id);
    });
    setUploadError(null);
  };

  const moveItem = (index: number, direction: -1 | 1) => {
    const newIndex = index + direction;
    if (newIndex < 0 || newIndex >= selectedItems.length) return;
    setSelectedItems(prev => {
      const copy = [...prev];
      const temp = copy[index];
      copy[index] = copy[newIndex];
      copy[newIndex] = temp;
      return copy;
    });
  };

  const clearQueue = () => {
    selectedItems.forEach(item => {
      if (item.previewUrl) URL.revokeObjectURL(item.previewUrl);
    });
    setSelectedItems([]);
  };

  const optimizeImageForUpload = async (file: File): Promise<File> => {
    const isImage = file.type.startsWith('image/') || /\.(jpg|jpeg|png|webp|bmp)$/i.test(file.name);
    if (!isImage || file.size < 350 * 1024) return file;

    return new Promise((resolve) => {
      const img = new Image();
      const objUrl = URL.createObjectURL(file);
      img.onload = () => {
        try {
          const maxDim = 1450;
          let { width, height } = img;
          if (width <= maxDim && height <= maxDim && file.size < 700 * 1024) {
            URL.revokeObjectURL(objUrl);
            resolve(file);
            return;
          }
          if (width > maxDim || height > maxDim) {
            const ratio = Math.min(maxDim / width, maxDim / height);
            width = Math.round(width * ratio);
            height = Math.round(height * ratio);
          }
          const canvas = document.createElement('canvas');
          canvas.width = width;
          canvas.height = height;
          const ctx = canvas.getContext('2d');
          if (!ctx) {
            URL.revokeObjectURL(objUrl);
            resolve(file);
            return;
          }
          ctx.fillStyle = '#ffffff';
          ctx.fillRect(0, 0, width, height);
          ctx.drawImage(img, 0, 0, width, height);
          canvas.toBlob(
            (blob) => {
              URL.revokeObjectURL(objUrl);
              if (blob && blob.size < file.size) {
                const outName = file.name.replace(/\.[^.]+$/, '') + '.jpg';
                resolve(new File([blob], outName, { type: 'image/jpeg' }));
              } else {
                resolve(file);
              }
            },
            'image/jpeg',
            0.88
          );
        } catch {
          URL.revokeObjectURL(objUrl);
          resolve(file);
        }
      };
      img.onerror = () => {
        URL.revokeObjectURL(objUrl);
        resolve(file);
      };
      img.src = objUrl;
    });
  };

  const handleUploadAndAnalyse = async () => {
    if (selectedItems.length === 0) {
      setUploadError("Please select at least one image or PDF to upload and analyse.");
      return;
    }

    if (autoNavTimer) clearTimeout(autoNavTimer);
    setIsUploading(true);
    setUploadError(null);
    setUploadMessage(null);
    setJustUploadedDoc(null);
    setUploadProgress(15);
    setUploadStatusText(`Optimizing & uploading ${selectedItems.length} ${selectedItems.length === 1 ? 'file' : 'pages in order'}...`);

    const progressTimer = window.setInterval(() => {
      setUploadProgress(prev => (prev < 85 ? prev + 8 : prev));
    }, 600);

    try {
      const filesInOrder = await Promise.all(selectedItems.map(item => optimizeImageForUpload(item.file)));
      setUploadStatusText("Extracting educational text, formulas & building RAG index...");
      const res = await api.uploadDocument(filesInOrder, customTitle.trim() || undefined, userId);

      clearInterval(progressTimer);
      setUploadProgress(100);

      if (!res.readable || res.status === 'unreadable' || res.status === 'error') {
        setUploadError(
          res.error ||
          "Could not identify readable educational content in your upload. Please upload a clearer photograph or PDF."
        );
        setUploadProgress(0);
        setUploadStatusText('');
        return;
      }

      setJustUploadedDoc(res);
      setUploadMessage(
        res.totalPages > 1
          ? `Analysed ${res.totalPages} ordered pages as "${res.title}" (${res.subject || 'Academic Notes'}, ${res.word_count} words extracted)!`
          : `Analysed "${res.title}" (${res.subject || 'Academic Notes'}, ${res.word_count} words extracted)!`
      );
      clearQueue();
      setCustomTitle('');
      fetchDocs();

      const targetTopic = res.title;
      const targetSubject = res.subject || "General Academics";
      const timer = window.setTimeout(() => {
        onStudyTopic(targetTopic, targetSubject, res.id);
      }, 1600);
      setAutoNavTimer(timer);
    } catch (err) {
      clearInterval(progressTimer);
      setUploadError(`Upload failed: ${String(err)}`);
      setUploadProgress(0);
    } finally {
      setIsUploading(false);
    }
  };

  const userDocs = documents.filter(d => d.userId !== 'system');
  const systemDocs = documents.filter(d => d.userId === 'system');

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 py-8 space-y-8 animate-in fade-in duration-300">
      {/* Header */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 glass-card p-6">
        <div>
          <span className="text-[11px] font-black uppercase tracking-wider text-primary-700 bg-indigo-50 px-3 py-1 rounded-full border border-indigo-200">
            Step 1 · Document Intelligence Engine
          </span>
          <h1 className="text-2xl sm:text-3xl font-black text-slate-900 mt-2">
            Upload Your Study Notes, Photos &amp; PDFs
          </h1>
          <p className="text-xs sm:text-sm text-slate-600 mt-1">
            Upload one or multiple photos of handwritten answers, textbook pages, or PDFs in order. LEARNMATE AI reads the actual content and builds a personalized lesson.
          </p>
        </div>
      </div>

      {/* Upload & Multi-Page Ordering Card */}
      <div className="glass-card p-6 sm:p-8 border-2 border-dashed border-indigo-200 hover:border-primary-500 transition-all space-y-6">
        <div className="text-center">
          <div className="w-16 h-16 rounded-3xl bg-brand-50 text-brand-600 mx-auto flex items-center justify-center mb-3 shadow-xs">
            <FileUp className="w-8 h-8 text-brand-600" />
          </div>
          <h3 className="font-black text-slate-900 text-lg">
            Select Multiple Photos (JPG, JPEG, PNG) or PDFs
          </h3>
          <p className="text-xs sm:text-sm text-slate-500 max-w-xl mx-auto mt-1 leading-relaxed">
            Multi-page handwritten answers? Select all photos together (or add more below), reorder them as Page 1, Page 2, Page 3, and click <strong>Upload &amp; Analyse</strong>.
          </p>

          <div className="mt-5 flex flex-wrap items-center justify-center gap-3">
            <label className="inline-flex items-center gap-2 px-5 py-2.5 rounded-xl bg-brand-600 hover:bg-brand-700 text-white font-extrabold text-xs cursor-pointer transition-all shadow-sm">
              <Plus className="w-4 h-4" />
              <span>{selectedItems.length > 0 ? 'Add More Photos / PDFs' : 'Select Photos / PDFs'}</span>
              <input
                ref={fileInputRef}
                type="file"
                accept=".pdf,.png,.jpg,.jpeg,.webp,.txt"
                multiple
                onChange={(e) => {
                  addFilesToQueue(e.target.files);
                  e.target.value = '';
                }}
                className="hidden"
              />
            </label>
          </div>
        </div>

        {/* Selected Files Preview Grid with Ordering */}
        {selectedItems.length > 0 && (
          <div className="bg-slate-50 rounded-2xl p-5 border border-slate-200 space-y-4">
            <div className="flex flex-wrap items-center justify-between gap-3">
              <div>
                <h4 className="text-sm font-black text-slate-900">
                  Selected Pages ({selectedItems.length} / {MAX_FILES_LIMIT}) — Combined in Order
                </h4>
                <p className="text-xs text-slate-500">
                  Use the arrows to reorder pages if an answer continues from one photo to the next.
                </p>
              </div>
              <div className="flex items-center gap-2">
                <label className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-xl bg-white hover:bg-slate-100 text-slate-700 border border-slate-300 font-bold text-xs cursor-pointer">
                  <Plus className="w-3.5 h-3.5" />
                  <span>Add More</span>
                  <input
                    ref={addMoreInputRef}
                    type="file"
                    accept=".pdf,.png,.jpg,.jpeg,.webp,.txt"
                    multiple
                    onChange={(e) => {
                      addFilesToQueue(e.target.files);
                      e.target.value = '';
                    }}
                    className="hidden"
                  />
                </label>
                <button
                  type="button"
                  onClick={clearQueue}
                  className="px-3 py-1.5 rounded-xl bg-white hover:bg-rose-50 text-rose-600 border border-slate-300 font-bold text-xs"
                >
                  Clear All
                </button>
              </div>
            </div>

            <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-5 gap-4">
              {selectedItems.map((item, idx) => (
                <div
                  key={item.id}
                  className="bg-white rounded-2xl border border-slate-200 p-2.5 flex flex-col justify-between shadow-2xs relative group"
                >
                  <div className="flex items-center justify-between mb-2">
                    <span className="text-[10px] font-black px-2 py-0.5 rounded-full bg-brand-600 text-white">
                      Page {idx + 1}
                    </span>
                    <button
                      type="button"
                      onClick={() => removeItem(item.id)}
                      title="Remove this file"
                      className="p-1 rounded-lg text-slate-400 hover:text-rose-600 hover:bg-rose-50 transition-colors"
                    >
                      <Trash2 className="w-3.5 h-3.5" />
                    </button>
                  </div>

                  {item.isImage && item.previewUrl ? (
                    <div className="h-28 w-full rounded-xl overflow-hidden bg-slate-100 border border-slate-100 flex items-center justify-center">
                      <img
                        src={item.previewUrl}
                        alt={`Page ${idx + 1}`}
                        className="h-full w-full object-cover"
                      />
                    </div>
                  ) : (
                    <div className="h-28 w-full rounded-xl bg-indigo-50 border border-indigo-100 flex flex-col items-center justify-center p-2 text-center">
                      <FileText className="w-8 h-8 text-indigo-600 mb-1" />
                      <span className="text-[10px] font-bold text-indigo-800 uppercase">PDF / Text</span>
                    </div>
                  )}

                  <div className="mt-2 text-[11px] font-semibold text-slate-700 truncate" title={item.file.name}>
                    {item.file.name}
                  </div>

                  <div className="mt-2 flex items-center justify-between gap-1 pt-2 border-t border-slate-100">
                    <button
                      type="button"
                      disabled={idx === 0}
                      onClick={() => moveItem(idx, -1)}
                      className="flex-1 py-1 rounded-lg bg-slate-100 hover:bg-slate-200 disabled:opacity-30 flex items-center justify-center text-slate-700"
                      title="Move earlier"
                    >
                      <ChevronLeft className="w-3.5 h-3.5" />
                    </button>
                    <button
                      type="button"
                      disabled={idx === selectedItems.length - 1}
                      onClick={() => moveItem(idx, 1)}
                      className="flex-1 py-1 rounded-lg bg-slate-100 hover:bg-slate-200 disabled:opacity-30 flex items-center justify-center text-slate-700"
                      title="Move later"
                    >
                      <ChevronRight className="w-3.5 h-3.5" />
                    </button>
                  </div>
                </div>
              ))}
            </div>

            {/* Optional Topic Override + Upload & Analyse CTA */}
            <div className="flex flex-col sm:flex-row items-stretch sm:items-center gap-3 pt-2">
              <input
                type="text"
                value={customTitle}
                onChange={(e) => setCustomTitle(e.target.value)}
                placeholder="Optional topic label (leave blank — AI auto-detects from your notes)"
                className="flex-1 px-4 py-2.5 rounded-xl bg-white border border-slate-300 text-xs sm:text-sm font-medium outline-none focus:border-brand-500"
              />
              <button
                type="button"
                disabled={isUploading}
                onClick={handleUploadAndAnalyse}
                className="px-6 py-3 rounded-xl bg-gradient-to-r from-teal-600 to-emerald-600 hover:from-teal-700 hover:to-emerald-700 disabled:opacity-60 text-white font-black text-xs sm:text-sm shadow-md flex items-center justify-center gap-2 shrink-0"
              >
                {isUploading ? (
                  <>
                    <Loader2 className="w-4 h-4 animate-spin" />
                    <span>Analysing Notes...</span>
                  </>
                ) : (
                  <>
                    <Sparkles className="w-4 h-4" />
                    <span>Upload &amp; Analyse ({selectedItems.length} {selectedItems.length === 1 ? 'Page' : 'Pages'})</span>
                  </>
                )}
              </button>
            </div>
          </div>
        )}

        {/* Upload & Processing Progress Bar */}
        {isUploading && (
          <div className="bg-brand-50 border border-brand-200 rounded-2xl p-4 space-y-2">
            <div className="flex items-center justify-between text-xs font-bold text-brand-900">
              <span>{uploadStatusText || 'Processing uploaded material...'}</span>
              <span>{uploadProgress}%</span>
            </div>
            <div className="w-full h-2.5 bg-white rounded-full overflow-hidden border border-brand-200">
              <div
                className="h-full bg-gradient-to-r from-brand-500 to-teal-500 transition-all duration-300"
                style={{ width: `${uploadProgress}%` }}
              />
            </div>
          </div>
        )}
      </div>

      {/* Clear Error Banner for Unreadable / Invalid Files */}
      {uploadError && (
        <div className="p-5 rounded-3xl bg-rose-50 border border-rose-200 text-rose-900 flex items-start gap-3 shadow-xs">
          <AlertTriangle className="w-6 h-6 text-rose-600 shrink-0 mt-0.5" />
          <div>
            <div className="font-extrabold text-sm">Could Not Analyse Uploaded Material</div>
            <p className="text-xs sm:text-sm text-rose-800 mt-1">{uploadError}</p>
          </div>
        </div>
      )}

      {/* Success Banner with Direct Launch to AI Workspace */}
      {uploadMessage && (
        <div className="p-5 rounded-3xl bg-gradient-to-r from-teal-50 to-emerald-50 border border-teal-200 text-teal-950 font-medium flex flex-col sm:flex-row sm:items-center justify-between gap-4 shadow-sm">
          <div className="flex items-center gap-3">
            <CheckCircle2 className="w-6 h-6 text-teal-600 shrink-0" />
            <div>
              <div className="font-extrabold text-sm">{uploadMessage}</div>
              <div className="text-xs text-teal-800">
                Opening AI Workspace with your extracted concepts, formulas, and visual explanation...
              </div>
            </div>
          </div>

          {justUploadedDoc && (
            <button
              onClick={() => {
                if (autoNavTimer) clearTimeout(autoNavTimer);
                onStudyTopic(justUploadedDoc.title, justUploadedDoc.subject || "General Academics", justUploadedDoc.id);
              }}
              className="px-6 py-2.5 rounded-xl bg-teal-700 hover:bg-teal-800 text-white font-black text-xs transition-all shadow-md flex items-center justify-center gap-2 shrink-0"
            >
              <span>Open in AI Workspace</span>
              <ArrowRight className="w-4 h-4" />
            </button>
          )}
        </div>
      )}

      {/* Student's Personal Uploaded Materials */}
      <div>
        <h2 className="text-lg font-black text-slate-900 mb-4 flex items-center gap-2">
          <FolderArchive className="w-5 h-5 text-brand-600" />
          Your Uploaded Study Materials ({userDocs.length})
        </h2>

        {isLoading ? (
          <div className="py-12 text-center text-slate-400 text-xs font-semibold">Loading your materials...</div>
        ) : userDocs.length === 0 ? (
          <div className="bg-white rounded-3xl p-8 border border-slate-200 text-center text-slate-500 text-sm">
            You haven't uploaded any notes yet. Select photos of your handwritten notes or PDFs above to start learning!
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {userDocs.map(doc => (
              <div
                key={doc.id}
                className="bg-white rounded-3xl p-6 border border-slate-200/90 hover:border-brand-400 hover:shadow-lg transition-all flex flex-col justify-between"
              >
                <div>
                  <div className="flex items-center justify-between gap-2 mb-2">
                    <div className="flex items-center gap-1.5 flex-wrap">
                      <span className="text-[10px] font-extrabold px-2.5 py-0.5 rounded-full bg-teal-50 text-teal-800 border border-teal-200">
                        {doc.filetype.includes('pdf') ? 'PDF Material' : doc.filetype.includes('multi') ? 'Multi-Page Notes' : 'Uploaded Notes'}
                      </span>
                      <span className="text-[10px] font-bold px-2 py-0.5 rounded-full bg-indigo-50 text-primary-700 border border-indigo-200">
                        {doc.indexingStatus === 'failed' ? 'Index Pending' : `RAG Ready${doc.chunkCount ? ` • ${doc.chunkCount} chunks` : ''}`}
                      </span>
                    </div>
                    <button
                      type="button"
                      onClick={async () => {
                        await api.deleteDocument(doc.id, userId);
                        fetchDocs();
                      }}
                      title="Delete this document & remove from vector index"
                      className="p-1.5 rounded-lg text-slate-400 hover:text-rose-600 hover:bg-rose-50 transition-colors"
                    >
                      <Trash2 className="w-3.5 h-3.5" />
                    </button>
                  </div>

                  <h3 className="font-bold text-slate-900 text-sm line-clamp-2 mt-1">{doc.title}</h3>

                  <div className="mt-4 space-y-1.5">
                    <span className="text-[10px] font-bold text-slate-400 uppercase tracking-wider">
                      Extracted Topics:
                    </span>
                    {doc.chapters?.slice(0, 3).map((ch, idx) => (
                      <div
                        key={idx}
                        onClick={() => onStudyTopic(ch.topics[0] || ch.chapter, "General Academics", doc.id)}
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
                    onClick={() => onStudyTopic(doc.title, "General Academics", doc.id)}
                    className="w-full py-2.5 px-4 rounded-xl bg-brand-600 hover:bg-brand-700 text-white font-extrabold text-xs transition-colors flex items-center justify-center gap-1.5 shadow-sm"
                  >
                    <span>Study This Material</span>
                    <ArrowRight className="w-3.5 h-3.5" />
                  </button>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>

      {/* Reference Curriculum Textbooks (Optional) */}
      {systemDocs.length > 0 && (
        <div className="pt-4 border-t border-slate-200">
          <h2 className="text-sm font-black text-slate-500 uppercase tracking-wider mb-4 flex items-center gap-2">
            <BookOpen className="w-4 h-4 text-slate-400" />
            Reference Curriculum Textbooks ({systemDocs.length})
          </h2>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            {systemDocs.map(doc => (
              <div
                key={doc.id}
                className="bg-slate-50 rounded-2xl p-4 border border-slate-200/80 flex flex-col justify-between"
              >
                <div>
                  <h3 className="font-bold text-slate-800 text-xs line-clamp-2">{doc.title}</h3>
                  <span className="text-[10px] text-slate-400">{doc.wordCount} words</span>
                </div>
                <button
                  onClick={() => onStudyTopic(doc.chapters?.[0]?.topics?.[0] || doc.title, "General Academics", doc.id)}
                  className="mt-3 py-2 px-3 rounded-xl bg-white hover:bg-brand-50 text-brand-700 border border-slate-200 font-bold text-xs flex items-center justify-center gap-1"
                >
                  <span>Open Reference</span>
                  <ArrowRight className="w-3 h-3" />
                </button>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
};
