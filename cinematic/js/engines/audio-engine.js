import { media } from '../data.js?v=3';
export class AudioEngine {
  constructor(audio) { this.audio = audio; this.enabled = false; this.currentPath = ''; }
  async play(path) {
    if (!path) return false;
    if (this.currentPath !== path) { this.currentPath = path; this.audio.src = media.audio(path); this.audio.currentTime = 0; }
    try { await this.audio.play(); this.enabled = true; return true; } catch { this.enabled = false; return false; }
  }
  async toggle(path) {
    if (!path) return false;
    if (this.enabled && this.currentPath === path && !this.audio.paused) { this.audio.pause(); this.enabled = false; return false; }
    return this.play(path);
  }
  pause() { this.audio.pause(); this.enabled = false; }
  stop() { this.pause(); this.audio.removeAttribute('src'); this.audio.load(); this.currentPath = ''; }
}
