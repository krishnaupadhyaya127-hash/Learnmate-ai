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
  private stopFlag = false;

  public stop(): void {
    this.stopFlag = true;
    if (this.currentAudio) {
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
    this.stopFlag = false;
    if (!segments || segments.length === 0) return;

    options?.onStart?.();

    try {
      for (const seg of segments) {
        if (this.stopFlag) break;
        if (!seg.text || !seg.text.trim()) continue;
        if (seg.label) options?.onPhaseChange?.(seg.label);

        const resp = await fetch('/api/speech/tts', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            text: seg.text,
            language: seg.language,
            speed: seg.speed ?? 1.0,
            voice_gender: 'female',
          }),
        });

        if (!resp.ok) {
          throw new Error('Neural TTS unavailable');
        }

        const blob = await resp.blob();
        if (this.stopFlag) break;

        const url = URL.createObjectURL(blob);
        this.currentUrl = url;

        await new Promise<void>((resolve, reject) => {
          const audio = new Audio(url);
          this.currentAudio = audio;
          audio.onended = () => {
            URL.revokeObjectURL(url);
            this.currentUrl = null;
            setTimeout(resolve, 300);
          };
          audio.onerror = () => {
            URL.revokeObjectURL(url);
            this.currentUrl = null;
            reject(new Error('Playback error'));
          };
          audio.play().catch(reject);
        });
      }
    } catch {
      // Graceful fallback to browser Web Speech API with language-appropriate voice
      if (!this.stopFlag) {
        await this.speakWithBrowserFallback(segments, options?.onPhaseChange);
      }
    } finally {
      if (!this.stopFlag) {
        options?.onEnd?.();
      }
    }
  }

  private async speakWithBrowserFallback(
    segments: SpeechSegment[],
    onPhaseChange?: (label: string) => void
  ): Promise<void> {
    if (typeof window === 'undefined' || !window.speechSynthesis) return;
    const voices = window.speechSynthesis.getVoices();

    for (const seg of segments) {
      if (this.stopFlag) break;
      if (seg.label) onPhaseChange?.(seg.label);

      await new Promise<void>((resolve) => {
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
