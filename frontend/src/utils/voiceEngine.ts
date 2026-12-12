import { LanguageCode } from '../types';

export interface SpeechSegment {
  text: string;
  language: LanguageCode;
  speed?: number;
  label?: string;
}

const LOCALE_MAP: Record<LanguageCode, string> = {
  kn: 'kn-IN',
  hi: 'hi-IN',
  te: 'te-IN',
  en: 'en-IN',
};

class CentralizedVoiceEngine {
  private currentAudio: HTMLAudioElement | null = null;
  private currentUrl: string | null = null;
  private fetchAbort: AbortController | null = null;
  private playbackId = 0;

  public stop(): void {
    this.playbackId += 1;
    if (this.fetchAbort) {
      this.fetchAbort.abort();
      this.fetchAbort = null;
    }
    if (this.currentAudio) {
      this.currentAudio.onended = null;
      this.currentAudio.onerror = null;
      this.currentAudio.pause();
      this.currentAudio = null;
    }
    if (this.currentUrl) {
      URL.revokeObjectURL(this.currentUrl);
      this.currentUrl = null;
    }
    if (typeof window !== 'undefined' && window.speechSynthesis) {
      window.speechSynthesis.cancel();
    }
  }

  public async speakSegments(
    segments: SpeechSegment[],
    options?: {
      onPhaseChange?: (label: string) => void;
      onStart?: () => void;
      onEnd?: () => void;
    }
  ): Promise<void> {
    this.stop();
    const myId = this.playbackId;
    const controller = new AbortController();
    this.fetchAbort = controller;

    if (!segments || segments.length === 0) return;

    options?.onStart?.();

    try {
      for (const seg of segments) {
        if (myId !== this.playbackId) return;
        if (!seg.text || !seg.text.trim()) continue;
        if (seg.label) options?.onPhaseChange?.(seg.label);

        const resp = await fetch('/api/speech/tts', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          signal: controller.signal,
          body: JSON.stringify({
            text: seg.text,
            language: seg.language,
            speed: seg.speed ?? 1.0,
            voice_gender: 'female',
          }),
        });

        if (myId !== this.playbackId) return;
        if (!resp.ok) {
          throw new Error('Neural TTS unavailable');
        }

        const blob = await resp.blob();
        if (myId !== this.playbackId) return;

        const url = URL.createObjectURL(blob);
        this.currentUrl = url;

        await new Promise<void>((resolve, reject) => {
          if (myId !== this.playbackId) {
            URL.revokeObjectURL(url);
            resolve();
            return;
          }
          const audio = new Audio(url);
          this.currentAudio = audio;
          audio.onended = () => {
            if (this.currentUrl === url) this.currentUrl = null;
            if (this.currentAudio === audio) this.currentAudio = null;
            URL.revokeObjectURL(url);
            setTimeout(resolve, 250);
          };
          audio.onerror = () => {
            if (this.currentUrl === url) this.currentUrl = null;
            if (this.currentAudio === audio) this.currentAudio = null;
            URL.revokeObjectURL(url);
            reject(new Error('Playback error'));
          };
          audio.play().catch(reject);
        });
      }
    } catch (err: any) {
      if (myId !== this.playbackId || err?.name === 'AbortError') return;
      await this.speakWithBrowserFallback(segments, myId, options?.onPhaseChange);
    } finally {
      if (this.fetchAbort === controller) this.fetchAbort = null;
      if (myId === this.playbackId) {
        options?.onEnd?.();
      }
    }
  }

  private async speakWithBrowserFallback(
    segments: SpeechSegment[],
    myId: number,
    onPhaseChange?: (label: string) => void
  ): Promise<void> {
    if (typeof window === 'undefined' || !window.speechSynthesis) return;
    if (myId !== this.playbackId) return;
    window.speechSynthesis.cancel();
    const voices = window.speechSynthesis.getVoices();

    for (const seg of segments) {
      if (myId !== this.playbackId) return;
      if (seg.label) onPhaseChange?.(seg.label);

      await new Promise<void>((resolve) => {
        if (myId !== this.playbackId) {
          resolve();
          return;
        }
        const utterance = new SpeechSynthesisUtterance(seg.text);
        const locale = LOCALE_MAP[seg.language] || 'en-IN';
        utterance.lang = locale;
        utterance.rate = seg.speed ?? 1.0;

        const match =
          voices.find((v) => v.lang.toLowerCase() === locale.toLowerCase()) ||
          voices.find((v) => v.lang.toLowerCase().startsWith(seg.language));
        if (match) utterance.voice = match;

        utterance.onend = () => setTimeout(resolve, 250);
        utterance.onerror = () => resolve();
        window.speechSynthesis.speak(utterance);
      });
    }
  }
}

export const voiceEngine = new CentralizedVoiceEngine();
