/**
 * Babye Sound Engine
 * Uses Web Audio API to synthesize "Neural Dialect" from RNN output.
 */
class SoundEngine {
    constructor() {
        this.ctx = null;
        this.unlocked = false;
    }

    init() {
        if (!this.ctx) {
            this.ctx = new (window.AudioContext || window.webkitAudioContext)();
        }
        if (this.ctx.state === 'suspended') {
            this.ctx.resume();
        }
        this.unlocked = true;
    }

    /**
     * Synthesize a "Neural Dialect" chirp from a text string.
     * @param {string} thought - The RNN output string
     */
    speak(thought) {
        if (!this.unlocked || !thought || thought.length < 1) return;

        const now = this.ctx.currentTime;
        const oscillator = this.ctx.createOscillator();
        const gain = this.ctx.createGain();

        // Type: sine or triangle for "cute" sounds
        oscillator.type = 'triangle';
        
        // Use string as seed for the sound sequence
        let baseFreq = 440;
        if (thought.length > 0) {
            // Sum of char codes as base frequency
            const sum = thought.split('').reduce((acc, char) => acc + char.charCodeAt(0), 0);
            baseFreq = 220 + (sum % 880);
        }

        oscillator.frequency.setValueAtTime(baseFreq, now);

        // Modulate frequency based on string content for "babbling" effect
        for(let i=0; i < Math.min(thought.length, 5); i++) {
            const charCode = thought.charCodeAt(i);
            const freqShift = (charCode % 100) * 5;
            oscillator.frequency.exponentialRampToValueAtTime(baseFreq + freqShift, now + (i * 0.1));
        }

        gain.gain.setValueAtTime(0, now);
        gain.gain.linearRampToValueAtTime(0.05, now + 0.05); // Low volume
        gain.gain.exponentialRampToValueAtTime(0.0001, now + 0.5);

        oscillator.connect(gain);
        gain.connect(this.ctx.destination);

        oscillator.start(now);
        oscillator.stop(now + 0.6);
    }

    /**
     * A simple cute notification sound.
     */
    chirp() {
        if (!this.unlocked) return;
        const now = this.ctx.currentTime;
        const osc = this.ctx.createOscillator();
        const g = this.ctx.createGain();

        osc.type = 'sine';
        osc.frequency.setValueAtTime(880, now);
        osc.frequency.exponentialRampToValueAtTime(1200, now + 0.1);

        g.gain.setValueAtTime(0.1, now);
        g.gain.exponentialRampToValueAtTime(0.0001, now + 0.2);

        osc.connect(g);
        g.connect(this.ctx.destination);
        osc.start();
        osc.stop(now + 0.2);
    }
}

export const soundEngine = new SoundEngine();
