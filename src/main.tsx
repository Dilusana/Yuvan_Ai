import React, { useEffect, useRef, useState } from 'react';
import { createRoot } from 'react-dom/client';
import { motion, AnimatePresence } from 'framer-motion';
import {
  Mic,
  MicOff,
  Send,
  Music2,
  Headphones,
  MessageCircle,
  Settings,
  Play,
  Pause,
  Volume2,
  VolumeX,
  SkipForward,
  SkipBack,
  Sparkles,
  Square,
  LoaderCircle,
  RefreshCw,
  ExternalLink,
  SlidersHorizontal,
  X,
  Info,
  Radio,
  Clock,
  Volume1,
  Music,
  Disc3,
  Heart
} from 'lucide-react';
import './style.css';

const API_BASE = window.location.port === '5173' ? 'http://127.0.0.1:8000' : '';

interface Song {
  id: string;
  title: string;
  tamil_title?: string;
  artist: string;
  composer: string;
  movie: string;
  year?: number;
  mood_tags: string[];
  language: string;
  playback_source: string | null;
  stream_url?: string;
  duration?: string;
  description?: string;
}

interface Message {
  id: string;
  role: 'user' | 'assistant';
  text: string;
  timestamp: string;
  audioBase64?: string | null;
  isVoice?: boolean;
}

const MOODS = [
  { name: 'Happy', icon: '🌟', color: '#ffb300', desc: 'Upbeat & Joyful' },
  { name: 'Sad', icon: '☂️', color: '#5b8bf7', desc: 'Comfort & Solace' },
  { name: 'Heartbreak', icon: '💔', color: '#f74876', desc: 'Soulful Healing' },
  { name: 'Romantic', icon: '💖', color: '#ff5c98', desc: 'Love & Melodies' },
  { name: 'Relaxed', icon: '🍃', color: '#2dd4bf', desc: 'Peace & Chill' },
  { name: 'Motivated', icon: '⚡', color: '#eab308', desc: 'Energy & Power' },
  { name: 'Stressed', icon: '🧘', color: '#818cf8', desc: 'Calm & Unwind' },
  { name: 'Nostalgic', icon: '📻', color: '#d946ef', desc: 'Sweet Memories' },
];

function formatTime(date: Date = new Date()): string {
  return date.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
}

function App() {
  const [activeTab, setActiveTab] = useState<'chat' | 'catalog' | 'singing'>('chat');
  const [mood, setMood] = useState<string>('Relaxed');
  const [manualMood, setManualMood] = useState<string | null>(null);
  const [messages, setMessages] = useState<Message[]>([
    {
      id: 'welcome-msg',
      role: 'assistant',
      text: 'வணக்கம் நண்பா! நான் யுவன் AI. உன்னுடைய மனநிலை எப்படி இருக்கு? பேசலாம், உனக்கு பிடித்த ஒரு நல்ல பாட்டை கேட்கலாம்! 🎵',
      timestamp: formatTime(),
      audioBase64: null,
    },
  ]);
  const [input, setInput] = useState('');
  const [status, setStatus] = useState<'ready' | 'recording' | 'thinking' | 'speaking'>('ready');
  const [error, setError] = useState<string | null>(null);
  const [voiceEnabled, setVoiceEnabled] = useState(true);
  const [recordingSeconds, setRecordingSeconds] = useState(0);

  // Recommendations & Song state
  const [recommendations, setRecommendations] = useState<Song[]>([]);
  const [catalogSongs, setCatalogSongs] = useState<Song[]>([]);
  const [currentSong, setCurrentSong] = useState<Song | null>(null);
  const [isPlaying, setIsPlaying] = useState(false);
  const [audioProgress, setAudioProgress] = useState(0);
  const [audioDuration, setAudioDuration] = useState(0);
  const [volume, setVolume] = useState(0.85);
  const [isMuted, setIsMuted] = useState(false);

  // Settings & Singing Modals
  const [showSettings, setShowSettings] = useState(false);
  const [showSingingModal, setShowSingingModal] = useState(false);
  const [singingStatus, setSingingStatus] = useState<any>(null);

  // Refs
  const recorder = useRef<MediaRecorder | null>(null);
  const audioChunks = useRef<Blob[]>([]);
  const mediaStream = useRef<MediaStream | null>(null);
  const ttsPlayer = useRef<HTMLAudioElement | null>(null);
  const musicPlayer = useRef<HTMLAudioElement | null>(null);
  const chatBottomRef = useRef<HTMLDivElement | null>(null);
  const timerRef = useRef<any>(null);

  // Auto-scroll chat
  useEffect(() => {
    chatBottomRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, status]);

  // Load initial songs & mood recommendations
  useEffect(() => {
    fetchSongs();
    loadRecommendations(mood);
    fetchSingingStatus();

    return () => {
      mediaStream.current?.getTracks().forEach((t) => t.stop());
      ttsPlayer.current?.pause();
      musicPlayer.current?.pause();
      if (timerRef.current) clearInterval(timerRef.current);
    };
  }, []);

  // Update recommendations when mood changes
  useEffect(() => {
    loadRecommendations(mood);
  }, [mood]);

  // Recording timer
  useEffect(() => {
    if (status === 'recording') {
      setRecordingSeconds(0);
      timerRef.current = setInterval(() => {
        setRecordingSeconds((prev) => prev + 1);
      }, 1000);
    } else {
      if (timerRef.current) clearInterval(timerRef.current);
      setRecordingSeconds(0);
    }
  }, [status]);

  async function fetchSongs() {
    try {
      const res = await fetch(`${API_BASE}/api/songs`);
      if (res.ok) {
        const data: Song[] = await res.json();
        setCatalogSongs(data);
        // Default current song to first playable track if not set
        const playable = data.find((s) => s.playback_source);
        if (playable && !currentSong) {
          setCurrentSong(playable);
        }
      }
    } catch (e) {
      console.warn('Could not fetch songs catalog', e);
    }
  }

  async function loadRecommendations(targetMood: string) {
    try {
      const res = await fetch(`${API_BASE}/api/songs?mood=${encodeURIComponent(targetMood)}`);
      if (res.ok) {
        const data = await res.json();
        setRecommendations(data.slice(0, 3));
      }
    } catch (e) {
      console.warn('Could not fetch recommendations', e);
    }
  }

  async function fetchSingingStatus() {
    try {
      const res = await fetch(`${API_BASE}/api/singing/status`);
      if (res.ok) {
        const data = await res.json();
        setSingingStatus(data);
      }
    } catch (e) {
      console.warn('Singing status check', e);
    }
  }

  // Play TTS voice reply
  function playVoiceReply(audioBase64?: string | null) {
    if (!audioBase64 || !voiceEnabled) {
      if (status === 'speaking') setStatus('ready');
      return;
    }

    if (ttsPlayer.current) {
      ttsPlayer.current.pause();
      ttsPlayer.current = null;
    }

    // Duck music volume while AI speaks
    if (musicPlayer.current && isPlaying) {
      musicPlayer.current.volume = volume * 0.25;
    }

    const mime = audioBase64.startsWith('UklGR') ? 'audio/wav' : 'audio/mpeg';
    const audio = new Audio(`data:${mime};base64,${audioBase64}`);
    ttsPlayer.current = audio;
    setStatus('speaking');

    audio.onended = () => {
      setStatus('ready');
      if (musicPlayer.current) musicPlayer.current.volume = volume;
    };

    audio.onerror = () => {
      setStatus('ready');
      if (musicPlayer.current) musicPlayer.current.volume = volume;
      setError('Could not load the generated voice. Click Listen on the reply to retry.');
    };

    audio.play().catch((err: unknown) => {
      setStatus('ready');
      if (musicPlayer.current) musicPlayer.current.volume = volume;
      if (err instanceof DOMException && err.name === 'NotAllowedError') {
        setError('The browser blocked automatic voice playback. Click Listen on the reply to hear it.');
      } else {
        setError('Could not play the generated voice. Click Listen on the reply to retry.');
      }
    });
  }

  // Stop active speech playback
  function stopSpeaking() {
    if (ttsPlayer.current) {
      ttsPlayer.current.pause();
      ttsPlayer.current = null;
    }
    if (musicPlayer.current) musicPlayer.current.volume = volume;
    setStatus('ready');
  }

  // Send typed text message
  async function handleSendText() {
    const text = input.trim();
    if (!text || status === 'thinking' || status === 'recording') return;

    setInput('');
    setError(null);

    const userMsg: Message = {
      id: 'msg-' + Date.now(),
      role: 'user',
      text,
      timestamp: formatTime(),
    };
    setMessages((prev) => [...prev, userMsg]);
    setStatus('thinking');

    try {
      const res = await fetch(`${API_BASE}/api/chat`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ message: text, mood: manualMood, voice_enabled: voiceEnabled }),
      });

      const data = await res.json();
      if (!res.ok) throw new Error(data.detail || 'Chat request failed');

      if (data.mood && data.mood !== mood) {
        setMood(data.mood);
      }
      if (data.recommendations && data.recommendations.length > 0) {
        setRecommendations(data.recommendations);
      }

      const aiMsg: Message = {
        id: 'msg-' + (Date.now() + 1),
        role: 'assistant',
        text: data.reply,
        timestamp: formatTime(),
        audioBase64: data.audio_base64,
      };
      setMessages((prev) => [...prev, aiMsg]);

      if (data.audio_base64 && voiceEnabled) {
        playVoiceReply(data.audio_base64);
      } else {
        setStatus('ready');
      }
    } catch (err: any) {
      setError(err.message || 'Failed to send message');
      setStatus('ready');
    }
  }

  // Microphone Voice Recording
  async function startRecording() {
    if (status !== 'ready') return;
    setError(null);
    stopSpeaking();

    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      mediaStream.current = stream;

      const mimeType = ['audio/webm;codecs=opus', 'audio/webm', 'audio/mp4'].find((t) =>
        MediaRecorder.isTypeSupported(t)
      );
      const mr = new MediaRecorder(stream, mimeType ? { mimeType } : undefined);
      recorder.current = mr;
      audioChunks.current = [];

      mr.ondataavailable = (e) => {
        if (e.data && e.data.size > 0) audioChunks.current.push(e.data);
      };

      mr.onstop = async () => {
        stream.getTracks().forEach((track) => track.stop());
        setStatus('thinking');

        const recordedBlob = new Blob(audioChunks.current, {
          type: mr.mimeType || 'audio/webm',
        });
        const formData = new FormData();
        const ext = mr.mimeType && mr.mimeType.includes('mp4') ? 'voice.mp4' : 'voice.webm';
        formData.append('audio', recordedBlob, ext);
        formData.append('mood', manualMood ?? '');
        formData.append('voice_enabled', String(voiceEnabled));

        try {
          const res = await fetch(`${API_BASE}/api/voice`, {
            method: 'POST',
            body: formData,
          });

          const data = await res.json();
          if (!res.ok) throw new Error(data.detail || 'Speech recognition failed');

          if (data.transcript) {
            setMessages((prev) => [
              ...prev,
              {
                id: 'msg-' + Date.now(),
                role: 'user',
                text: data.transcript,
                timestamp: formatTime(),
                isVoice: true,
              },
            ]);
          }

          if (data.mood && data.mood !== mood) {
            setMood(data.mood);
          }
          if (data.recommendations && data.recommendations.length > 0) {
            setRecommendations(data.recommendations);
          }

          setMessages((prev) => [
            ...prev,
            {
              id: 'msg-' + (Date.now() + 1),
              role: 'assistant',
              text: data.reply,
              timestamp: formatTime(),
              audioBase64: data.audio_base64,
            },
          ]);

          if (data.audio_base64 && voiceEnabled) {
            playVoiceReply(data.audio_base64);
          } else {
            setStatus('ready');
          }
        } catch (err: any) {
          setError(err.message || 'Voice processing error');
          setStatus('ready');
        }
      };

      mr.start();
      setStatus('recording');
    } catch (err: any) {
      setError(`Microphone unavailable: ${err.message || 'Permission denied'}`);
      setStatus('ready');
    }
  }

  function stopRecording() {
    if (recorder.current && recorder.current.state === 'recording') {
      recorder.current.stop();
    }
  }

  // Clear conversation session
  async function handleNewConversation() {
    try {
      await fetch(`${API_BASE}/api/session/reset`, { method: 'POST' });
    } catch (e) {
      console.warn('Session reset error', e);
    }
    stopSpeaking();
    setMessages([
      {
        id: 'msg-' + Date.now(),
        role: 'assistant',
        text: 'வணக்கம் நண்பா! புதிய உரையாடலை தொடங்கலாம். உன் மனசுக்கு ஏத்த பாட்டு கேட்கலாமா? 🎵',
        timestamp: formatTime(),
      },
    ]);
    setError(null);
  }

  // Music Player Controls
  function selectAndPlaySong(song: Song) {
    setCurrentSong(song);
    setError(null);

    if (!song.playback_source) {
      setIsPlaying(false);
      if (musicPlayer.current) musicPlayer.current.pause();
      return;
    }

    if (musicPlayer.current) {
      musicPlayer.current.src = `${API_BASE}${song.playback_source}`;
      musicPlayer.current.currentTime = 0;
      musicPlayer.current
        .play()
        .then(() => setIsPlaying(true))
        .catch(() => setIsPlaying(false));
    }
  }

  function togglePlayPause() {
    if (!currentSong) return;
    if (!currentSong.playback_source) {
      setError(
        `Preview not stored locally for "${currentSong.title}". Click "Listen on YouTube" to enjoy the full song!`
      );
      return;
    }

    if (musicPlayer.current) {
      if (isPlaying) {
        musicPlayer.current.pause();
        setIsPlaying(false);
      } else {
        if (!musicPlayer.current.src || !musicPlayer.current.src.includes(currentSong.playback_source)) {
          musicPlayer.current.src = `${API_BASE}${currentSong.playback_source}`;
        }
        musicPlayer.current
          .play()
          .then(() => setIsPlaying(true))
          .catch((e) => setError('Playback blocked by browser. Click play again.'));
      }
    }
  }

  function handleSeek(e: React.ChangeEvent<HTMLInputElement>) {
    const val = parseFloat(e.target.value);
    setAudioProgress(val);
    if (musicPlayer.current) {
      musicPlayer.current.currentTime = val;
    }
  }

  function handleVolumeChange(e: React.ChangeEvent<HTMLInputElement>) {
    const val = parseFloat(e.target.value);
    setVolume(val);
    if (musicPlayer.current) {
      musicPlayer.current.volume = val;
      setIsMuted(val === 0);
    }
  }

  function toggleMute() {
    if (musicPlayer.current) {
      if (isMuted) {
        musicPlayer.current.volume = volume || 0.8;
        setIsMuted(false);
      } else {
        musicPlayer.current.volume = 0;
        setIsMuted(true);
      }
    }
  }

  function formatAudioSeconds(sec: number): string {
    if (!sec || isNaN(sec)) return '0:00';
    const m = Math.floor(sec / 60);
    const s = Math.floor(sec % 60);
    return `${m}:${s < 10 ? '0' : ''}${s}`;
  }

  function handleNextTrack() {
    const list = recommendations.length > 0 ? recommendations : catalogSongs;
    if (!list.length) return;
    const idx = list.findIndex((s) => s.id === currentSong?.id);
    const nextSong = list[(idx + 1) % list.length];
    selectAndPlaySong(nextSong);
  }

  function handlePrevTrack() {
    const list = recommendations.length > 0 ? recommendations : catalogSongs;
    if (!list.length) return;
    const idx = list.findIndex((s) => s.id === currentSong?.id);
    const prevSong = list[(idx - 1 + list.length) % list.length];
    selectAndPlaySong(prevSong);
  }

  return (
    <div className="shell">
      {/* Hidden Audio Element for Music */}
      <audio
        ref={musicPlayer}
        onTimeUpdate={() => {
          if (musicPlayer.current) {
            setAudioProgress(musicPlayer.current.currentTime);
            setAudioDuration(musicPlayer.current.duration || 0);
          }
        }}
        onEnded={() => {
          setIsPlaying(false);
          handleNextTrack();
        }}
      />

      {/* LEFT SIDEBAR */}
      <aside className="sidebar">
        <div className="brand-box">
          <div className="brand">
            Yuvan <em>AI</em>
            <small>TAMIL MUSIC COMPANION</small>
          </div>
          <span className="version-pill">v1.0 Release</span>
        </div>

        <button className="new-chat-btn" onClick={handleNewConversation}>
          <RefreshCw size={15} /> New Conversation
        </button>

        <nav className="nav-menu">
          <button
            className={`nav ${activeTab === 'chat' ? 'active' : ''}`}
            onClick={() => setActiveTab('chat')}
          >
            <MessageCircle size={18} /> Chat
          </button>
          <button
            className={`nav ${activeTab === 'catalog' ? 'active' : ''}`}
            onClick={() => setActiveTab('catalog')}
          >
            <Music2 size={18} /> Song Catalog
          </button>
          <button
            className={`nav ${activeTab === 'singing' ? 'active' : ''}`}
            onClick={() => setShowSingingModal(true)}
          >
            <Sparkles size={18} /> AI Singing <span className="beta-badge">R&amp;D</span>
          </button>
          <button className="nav" onClick={() => setShowSettings(true)}>
            <Settings size={18} /> Settings
          </button>
        </nav>

        {/* Current Session Chat Highlights */}
        <div className="session-history">
          <div className="history-header">
            <Clock size={13} />
            <span>Session Moments</span>
          </div>
          <div className="history-items">
            {messages.slice(-5).map((m, i) => (
              <div
                key={m.id}
                className="history-pill"
                title={m.text}
                onClick={() => chatBottomRef.current?.scrollIntoView({ behavior: 'smooth' })}
              >
                <span className={`pill-role ${m.role}`}>{m.role === 'user' ? 'You' : 'Yuvan'}</span>
                <span className="pill-text">{m.text.slice(0, 32)}...</span>
              </div>
            ))}
          </div>
        </div>

        {/* Sidebar Status Footer */}
        <div className="sidebar-bottom">
          <div className="online-indicator">
            <span className="online-dot" />
            <span>Companion Active</span>
          </div>
          <small>Claude AI • Faster-Whisper • Edge TTS</small>
        </div>
      </aside>

      {/* CENTER MAIN INTERFACE */}
      <main className="center">
        {/* Top Header */}
        <header className="top">
          <div>
            <span className="eyebrow">✦ YOUR PERSONAL MUSIC UNIVERSE</span>
            <h1>
              Hey, I'm <span>Yuvan AI.</span>
            </h1>
            <p>Speak or type in Tamil / English. I listen, talk, and share songs for your mood.</p>
          </div>
          <div className="greeting-box">
            <div className="vibe-indicator">
              <span className="vibe-dot" />
              <span>Current Vibe: <strong>{mood}</strong></span>
            </div>
            <button
              className={`voice-toggle-btn ${voiceEnabled ? 'active' : ''}`}
              onClick={() => setVoiceEnabled(!voiceEnabled)}
              title={voiceEnabled ? 'Voice playback enabled' : 'Voice muted (Text only)'}
            >
              {voiceEnabled ? <Volume2 size={16} /> : <VolumeX size={16} />}
              <span>{voiceEnabled ? 'Voice ON' : 'Voice OFF'}</span>
            </button>
          </div>
        </header>

        {/* Stage Hero with Orb and Interactive Controls */}
        <section className="stage">
          <div className="hero" />
          <div className="hero-shade" />
          <div className="hero-content">
            <span className="pill">✦ TAMIL MUSIC COMPANION</span>
            <h2>
              Every mood<br />
              has a <i>melody.</i>
            </h2>
            <p>
              “எந்த மனநிலையிலும்...<br />
              ஒரு பாட்டு உன்னோடு!”
            </p>
          </div>

          {/* Glowing Animated Ambient Orb */}
          <motion.div
            className={`orb ${status}`}
            animate={{
              scale:
                status === 'speaking'
                  ? [1, 1.12, 1]
                  : status === 'recording'
                  ? [1, 1.18, 1]
                  : [1, 1.04, 1],
              opacity: [0.85, 1, 0.85],
            }}
            transition={{ duration: 1.2, repeat: Infinity, ease: 'easeInOut' }}
          >
            {status === 'speaking' ? (
              <Radio size={32} />
            ) : status === 'recording' ? (
              <Square size={28} fill="currentColor" />
            ) : status === 'thinking' ? (
              <LoaderCircle size={32} className="spin" />
            ) : (
              <Mic size={32} />
            )}
          </motion.div>

          {/* Voice Interaction Deck */}
          <div className="voice-panel">
            {/* Live Waveform Equalizer during Recording or Speaking */}
            <div className={`wave ${status === 'recording' || status === 'speaking' ? 'active' : ''}`}>
              {Array.from({ length: 32 }, (_, i) => (
                <span
                  key={i}
                  style={{
                    height:
                      status === 'recording' || status === 'speaking'
                        ? `${12 + ((i * 19) % 36)}px`
                        : '6px',
                    animationDelay: `${i * 0.04}s`,
                  }}
                />
              ))}
            </div>

            {/* Main Record Button with timer */}
            <div className="mic-wrapper">
              <button
                className={`mic-button ${status === 'recording' ? 'on' : ''} ${
                  status === 'speaking' ? 'speaking-mode' : ''
                }`}
                disabled={status === 'thinking'}
                onClick={
                  status === 'recording'
                    ? stopRecording
                    : status === 'speaking'
                    ? stopSpeaking
                    : startRecording
                }
                title={
                  status === 'recording'
                    ? 'Click to stop recording'
                    : status === 'speaking'
                    ? 'Click to stop voice'
                    : 'Click to speak in Tamil'
                }
              >
                {status === 'recording' ? (
                  <Square fill="currentColor" size={26} />
                ) : status === 'thinking' ? (
                  <LoaderCircle className="spin" size={28} />
                ) : status === 'speaking' ? (
                  <VolumeX size={28} />
                ) : (
                  <Mic size={30} />
                )}
              </button>
            </div>

            <div className="voice-caption">
              {status === 'ready' && 'Click the mic to speak in Tamil (Faster-Whisper STT)'}
              {status === 'recording' && `Recording Tamil speech... ${recordingSeconds}s (Click to stop)`}
              {status === 'thinking' && 'Understanding your Tamil voice with Claude...'}
              {status === 'speaking' && 'Speaking response in Tamil... (Click mic to interrupt)'}
            </div>
          </div>
        </section>

        {/* Mood Selector Row */}
        <div className="section-heading">
          <h3>Choose your vibe</h3>
          <span>Select any mood to get instant Tamil song recommendations</span>
        </div>
        <div className="moods">
          <button
            className={`mood ${manualMood === null ? 'selected' : ''}`}
            onClick={() => setManualMood(null)}
            style={{ '--mood': '#a855f7' } as React.CSSProperties}
            title="Detect mood from your message"
          >
            <span>✨</span>
            <strong>Auto</strong>
          </button>
          {MOODS.map((m) => (
            <button
              key={m.name}
              className={`mood ${manualMood === m.name ? 'selected' : ''}`}
              onClick={() => {
                setManualMood(m.name);
                setMood(m.name);
              }}
              style={{ '--mood': m.color } as React.CSSProperties}
            >
              <span>{m.icon}</span>
              <strong>{m.name}</strong>
              <small>{m.desc}</small>
            </button>
          ))}
        </div>

        {/* Composer Input Bar */}
        <div className="composer">
          <input
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={(e) => {
              if (e.key === 'Enter') handleSendText();
            }}
            placeholder="Type in Tamil or English (e.g., 'நண்பா எனக்கு ரொம்ப சந்தோஷமா இருக்கு')..."
            disabled={status === 'recording' || status === 'thinking'}
          />
          <button
            onClick={handleSendText}
            disabled={!input.trim() || status === 'recording' || status === 'thinking'}
            aria-label="Send"
          >
            <Send size={19} />
          </button>
        </div>

        {error && (
          <div className="error-banner">
            <Info size={16} />
            <span>{error}</span>
            <button onClick={() => setError(null)}>
              <X size={14} />
            </button>
          </div>
        )}
      </main>

      {/* RIGHT SIDEBAR: CONVERSATION & MUSIC PLAYER */}
      <aside className="right">
        <div className="right-header">
          <div>
            <span className="eyebrow">ACTIVE CONVERSATION</span>
            <h3>Chat &amp; Music</h3>
          </div>
          <span className="live">● LIVE</span>
        </div>

        {/* Chat Message Stream */}
        <div className="chat-log">
          {messages.map((m) => (
            <div key={m.id} className={`bubble-group ${m.role}`}>
              <div className="bubble-meta">
                <span className="meta-role">
                  {m.role === 'user' ? (m.isVoice ? '🎙️ You (Voice)' : '👤 You') : '✨ Yuvan AI'}
                </span>
                <span className="meta-time">{m.timestamp}</span>
              </div>
              <div className={`bubble ${m.role}`}>
                {m.text}
                {m.audioBase64 && m.role === 'assistant' && (
                  <button
                    className="replay-tts-btn"
                    onClick={() => playVoiceReply(m.audioBase64)}
                    title="Listen to this reply again"
                  >
                    <Volume2 size={13} /> Listen
                  </button>
                )}
              </div>
            </div>
          ))}

          {status === 'thinking' && (
            <div className="bubble-group assistant">
              <div className="bubble-meta">
                <span className="meta-role">✨ Yuvan AI</span>
                <span className="meta-time">Thinking...</span>
              </div>
              <div className="bubble assistant thinking-bubble">
                <span className="dot-pulse" />
                <span>யோசிக்கிறேன்...</span>
              </div>
            </div>
          )}
          <div ref={chatBottomRef} />
        </div>

        {/* Mood Recommendations List */}
        <div className="mini-title">
          <h3>
            <Headphones size={17} /> Songs for {mood}
          </h3>
          <span>{recommendations.length} curated</span>
        </div>

        <div className="track-list">
          {recommendations.map((song, idx) => {
            const isThisPlaying = isPlaying && currentSong?.id === song.id;
            return (
              <div
                className={`track ${currentSong?.id === song.id ? 'active' : ''}`}
                key={song.id}
                onClick={() => selectAndPlaySong(song)}
              >
                <div className="album">
                  {isThisPlaying ? (
                    <motion.div
                      animate={{ rotate: 360 }}
                      transition={{ duration: 4, repeat: Infinity, ease: 'linear' }}
                    >
                      <Disc3 size={20} color="#e0a3ff" />
                    </motion.div>
                  ) : (
                    ['🎵', '🎶', '🎧', '🎸'][idx % 4]
                  )}
                </div>
                <div className="track-info">
                  <strong>
                    {song.stream_url ? (
                      <a
                        href={song.stream_url}
                        target="_blank"
                        rel="noopener noreferrer"
                        className="track-title-link"
                        aria-label={`Open ${song.title} on YouTube in a new tab`}
                        onClick={(e) => e.stopPropagation()}
                      >
                        {song.title}
                      </a>
                    ) : (
                      song.title
                    )}
                  </strong>
                  {song.tamil_title && <span className="tamil-song-name">{song.tamil_title}</span>}
                  <small>
                    {song.movie} • {song.artist}
                  </small>
                </div>
                <div className="track-actions">
                  {song.playback_source ? (
                    <button
                      className="play-badge"
                      title="Play authorized audio preview"
                      onClick={(e) => {
                        e.stopPropagation();
                        selectAndPlaySong(song);
                      }}
                    >
                      {isThisPlaying ? <Pause size={14} /> : <Play size={14} />}
                    </button>
                  ) : null}
                  {song.stream_url && (
                    <a
                      href={song.stream_url}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="stream-link-badge"
                      title="Open song in a new tab"
                      aria-label={`Open ${song.title} in a new tab`}
                      onClick={(e) => e.stopPropagation()}
                    >
                      <ExternalLink size={14} />
                    </a>
                  )}
                </div>
              </div>
            );
          })}
        </div>

        {/* BUILT-IN MUSIC PLAYER */}
        <div className="player">
          {currentSong ? (
            <>
              <div className="player-song-meta">
                <div className="player-title">
                  <Music size={16} />
                  <span className="song-name">{currentSong.title}</span>
                  {currentSong.tamil_title && (
                    <small className="tamil-sub">({currentSong.tamil_title})</small>
                  )}
                </div>
                <div className="player-artist">
                  {currentSong.movie} — {currentSong.artist}
                </div>
              </div>

              {/* Authorized Source vs External Notification */}
              {currentSong.playback_source ? (
                <div className="playback-status-bar authorized">
                  <span className="status-badge">● Authorized Track Available</span>
                </div>
              ) : (
                <div className="playback-status-bar unavailable">
                  <span className="status-badge">
                    Local audio unavailable for this song.
                  </span>
                  <a
                    href={currentSong.stream_url}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="listen-external-link"
                  >
                    Listen on YouTube <ExternalLink size={12} />
                  </a>
                </div>
              )}

              {/* Progress Bar */}
              <div className="progress-container">
                <span className="time-display">{formatAudioSeconds(audioProgress)}</span>
                <input
                  type="range"
                  min="0"
                  max={audioDuration || 100}
                  step="0.1"
                  value={audioProgress}
                  onChange={handleSeek}
                  className="progress-bar"
                  disabled={!currentSong.playback_source}
                />
                <span className="time-display">
                  {currentSong.playback_source && audioDuration
                    ? formatAudioSeconds(audioDuration)
                    : currentSong.duration || '0:00'}
                </span>
              </div>

              {/* Player Controls */}
              <div className="player-controls">
                <button
                  className="control-btn"
                  onClick={handlePrevTrack}
                  title="Previous recommendation"
                >
                  <SkipBack size={17} />
                </button>
                <button
                  className="play-main-btn"
                  onClick={togglePlayPause}
                  title={
                    currentSong.playback_source
                      ? isPlaying
                        ? 'Pause'
                        : 'Play'
                      : 'Audio preview unavailable locally'
                  }
                >
                  {isPlaying ? <Pause size={20} /> : <Play size={20} />}
                </button>
                <button
                  className="control-btn"
                  onClick={handleNextTrack}
                  title="Next recommendation"
                >
                  <SkipForward size={17} />
                </button>
              </div>

              {/* Volume Slider */}
              <div className="volume-bar">
                <button className="mute-btn" onClick={toggleMute}>
                  {isMuted || volume === 0 ? (
                    <VolumeX size={15} />
                  ) : volume < 0.5 ? (
                    <Volume1 size={15} />
                  ) : (
                    <Volume2 size={15} />
                  )}
                </button>
                <input
                  type="range"
                  min="0"
                  max="1"
                  step="0.01"
                  value={isMuted ? 0 : volume}
                  onChange={handleVolumeChange}
                  className="volume-slider"
                />
              </div>
            </>
          ) : (
            <div className="empty-player">
              <Disc3 size={24} className="spin" />
              <span>Select any song above to listen</span>
            </div>
          )}
        </div>
      </aside>

      {/* SETTINGS MODAL */}
      <AnimatePresence>
        {showSettings && (
          <div className="modal-backdrop" onClick={() => setShowSettings(false)}>
            <motion.div
              className="modal-box"
              initial={{ scale: 0.9, opacity: 0 }}
              animate={{ scale: 1, opacity: 1 }}
              exit={{ scale: 0.9, opacity: 0 }}
              onClick={(e) => e.stopPropagation()}
            >
              <div className="modal-header">
                <h3>Settings &amp; Configuration</h3>
                <button onClick={() => setShowSettings(false)}>
                  <X size={18} />
                </button>
              </div>
              <div className="modal-body">
                <div className="setting-row">
                  <label>Spoken Voice Replies (Tamil Edge TTS)</label>
                  <button
                    className={`toggle-switch ${voiceEnabled ? 'on' : ''}`}
                    onClick={() => setVoiceEnabled(!voiceEnabled)}
                  >
                    <span>{voiceEnabled ? 'Enabled' : 'Muted'}</span>
                  </button>
                </div>
                <div className="setting-row">
                  <label>Active Speech Voice</label>
                  <span className="setting-val">ta-IN-ValluvarNeural (Microsoft Edge)</span>
                </div>
                <div className="setting-row">
                  <label>AI Conversation Engine</label>
                  <span className="setting-val">Anthropic Claude (Emotion-Aware)</span>
                </div>
                <div className="setting-row">
                  <label>Speech Recognition (STT)</label>
                  <span className="setting-val">Faster-Whisper (Int8 CPU Accelerated)</span>
                </div>
                <div className="setting-row">
                  <label>Session Context</label>
                  <button className="reset-context-btn" onClick={handleNewConversation}>
                    Clear Chat Context
                  </button>
                </div>
              </div>
            </motion.div>
          </div>
        )}
      </AnimatePresence>

      {/* AI SINGING ENGINE STATUS MODAL */}
      <AnimatePresence>
        {showSingingModal && (
          <div className="modal-backdrop" onClick={() => setShowSingingModal(false)}>
            <motion.div
              className="modal-box singing-modal"
              initial={{ scale: 0.9, opacity: 0 }}
              animate={{ scale: 1, opacity: 1 }}
              exit={{ scale: 0.9, opacity: 0 }}
              onClick={(e) => e.stopPropagation()}
            >
              <div className="modal-header">
                <h3>
                  <Sparkles size={18} color="#e0a3ff" /> Experimental AI Singing Engine
                </h3>
                <button onClick={() => setShowSingingModal(false)}>
                  <X size={18} />
                </button>
              </div>
              <div className="modal-body">
                <div className="singing-badge-row">
                  <span className="badge-coming-soon">Status: Coming Soon (R&amp;D)</span>
                </div>
                <p>
                  Yuvan AI includes an experimental audio-separation and singing pipeline powered by{' '}
                  <strong>Demucs</strong> and <strong>RVC (Retrieval-based Voice Conversion)</strong>.
                </p>
                <div className="singing-pipeline-grid">
                  <div className="pipeline-card">
                    <strong>1. Audio Stem Separation</strong>
                    <p>HTDemucs extracts vocal &amp; instrumental stems (Working in singing_engine).</p>
                  </div>
                  <div className="pipeline-card">
                    <strong>2. Melody &amp; Midi Alignment</strong>
                    <p>Midi pitch and lyric timing extractors present.</p>
                  </div>
                  <div className="pipeline-card pending">
                    <strong>3. Singing Voice Conversion</strong>
                    <p>Awaiting trained Yuvan singing checkpoint (.pth) and driver validation.</p>
                  </div>
                </div>
                <div className="info-notice">
                  <em>Notice:</em> In accordance with release guidelines, ordinary speech TTS is not
                  substituted for singing, and third-party copyrighted recordings are not simulated.
                </div>
              </div>
            </motion.div>
          </div>
        )}
      </AnimatePresence>
    </div>
  );
}

createRoot(document.getElementById('root')!).render(<App />);
