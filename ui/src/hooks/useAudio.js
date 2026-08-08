import { useRef } from 'react';

/**
 * @hook useAudio
 * @description Provides procedural UI sound synthesis and tone generation.
 */
export const useAudio = () => {
  const audioCtxRef = useRef(null);

  const initAudio = () => {
    if (!audioCtxRef.current) {
      audioCtxRef.current = new (window.AudioContext || window.webkitAudioContext)();
    }
  };

  const playUISound = (type) => {
    initAudio();
    const ctx = audioCtxRef.current;
    if (ctx.state === 'suspended') ctx.resume();

    const os = ctx.createOscillator();
    const gain = ctx.createGain();
    os.connect(gain);
    gain.connect(ctx.destination);

    const now = ctx.currentTime;
    if (type === 'start') {
      os.type = 'sine';
      os.frequency.setValueAtTime(800, now);
      os.frequency.exponentialRampToValueAtTime(1200, now + 0.1);
      gain.gain.setValueAtTime(0.1, now);
      gain.gain.exponentialRampToValueAtTime(0.01, now + 0.1);
      os.start(now);
      os.stop(now + 0.1);
    } else if (type === 'success') {
      os.type = 'triangle';
      os.frequency.setValueAtTime(1500, now);
      gain.gain.setValueAtTime(0.1, now);
      gain.gain.exponentialRampToValueAtTime(0.01, now + 0.15);
      os.start(now);
      os.stop(now + 0.15);
    } else if (type === 'error') {
      os.type = 'square';
      os.frequency.setValueAtTime(200, now);
      os.frequency.setValueAtTime(150, now + 0.1);
      gain.gain.setValueAtTime(0.1, now);
      gain.gain.linearRampToValueAtTime(0, now + 0.25);
      os.start(now);
      os.stop(now + 0.25);
    }
  };

  const playTone = (freq, duration) => {
    initAudio();
    const ctx = audioCtxRef.current;
    if (ctx.state === 'suspended') ctx.resume();
    const osc = ctx.createOscillator();
    const gain = ctx.createGain();
    osc.frequency.value = freq;
    osc.type = "sine";
    osc.connect(gain);
    gain.connect(ctx.destination);
    osc.start(ctx.currentTime);
    gain.gain.setValueAtTime(0.2, ctx.currentTime);
    gain.gain.exponentialRampToValueAtTime(0.001, ctx.currentTime + duration);
    osc.stop(ctx.currentTime + duration);
  };

  return { playUISound, playTone };
};
