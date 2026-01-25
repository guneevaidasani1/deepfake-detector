"use client";

import { useState, useCallback, useRef, useEffect } from "react";
import { ProbabilityGauge } from "@/components/ProbabilityGauge";
import { FileUpload } from "@/components/FileUpload";
import { DetectionPanel } from "@/components/DetectionPanel";
import { StatusIndicator } from "@/components/StatusIndicator";
import ParticleBackground from "@/components/ParticleBackground";
import CustomCursor from "@/components/CustomCursor";
import gsap from "gsap";
import { useGSAP } from "@gsap/react";

gsap.registerPlugin(useGSAP);

interface DetectionResult {
  probability: number;
  verdict: "AUTHENTIC" | "SUSPICIOUS" | "DEEPFAKE" | "UNCERTAIN";
  confidence: number;
  details: {
    video: { score: number; confidence: number };
    audio: { score: number; confidence: number };
  };
  timestamp: number;
}

export default function Home() {
  const containerRef = useRef<HTMLElement>(null);
  const heroRef = useRef<HTMLDivElement>(null);
  const dashboardRef = useRef<HTMLDivElement>(null);

  const [isProcessing, setIsProcessing] = useState(false);
  const [result, setResult] = useState<DetectionResult | null>(null);
  const [history, setHistory] = useState<DetectionResult[]>([]);
  const [connectionStatus, setConnectionStatus] = useState<"connected" | "disconnected" | "connecting">("disconnected");
  const [error, setError] = useState<string | null>(null);
  const [selectedType, setSelectedType] = useState<"video" | "audio" | "image" | "url" | null>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);

  // Trigger file input when selectedType changes (for file-based types)
  useEffect(() => {
    if (selectedType && selectedType !== "url" && fileInputRef.current) {
      // Small delay to ensure accept attribute is updated
      setTimeout(() => {
        fileInputRef.current?.click();
      }, 0);
    }
  }, [selectedType]);

  // Initial Animation
  useGSAP(() => {
    const tl = gsap.timeline({ defaults: { ease: "power4.out" } });

    // Split text animation for title
    const chars = document.querySelectorAll(".hero-char");

    tl.from(chars, {
      y: 100,
      opacity: 0,
      rotateX: -90,
      stagger: 0.05,
      duration: 1.2
    })
      .from(".hero-subtitle", {
        y: 20,
        opacity: 0,
        duration: 0.8
      }, "-=0.5")
      .from(".upload-zone", {
        scale: 0.9,
        opacity: 0,
        duration: 1,
        ease: "elastic.out(1, 0.75)"
      }, "-=0.6");

  }, { scope: containerRef });

  const analyzeFile = useCallback(async (file: File) => {
    setIsProcessing(true);
    setConnectionStatus("connecting");
    setError(null);

    // Animate to processing state
    gsap.to(".upload-zone", { scale: 0.95, opacity: 0.8, duration: 0.3 });

    try {
      const formData = new FormData();
      formData.append("file", file);

      const response = await fetch("http://localhost:8000/api/analyze", {
        method: "POST",
        body: formData,
      });

      if (!response.ok) {
        throw new Error(`Analysis failed: ${response.statusText}`);
      }

      setConnectionStatus("connected");
      const data: DetectionResult = await response.json();

      setResult(data);
      setHistory(prev => [data, ...prev.slice(0, 19)]);

      // Transition to dashboard view if not already there
      // For now, we just reveal the results with a dramatic entrance

      // Dramatic reveal of results
      const tl = gsap.timeline();
      tl.to(".results-container", {
        height: "auto",
        autoAlpha: 1,
        duration: 0.8,
        ease: "power3.inOut"
      })
        .from(".result-card", {
          y: 100,
          opacity: 0,
          stagger: 0.1,
          duration: 0.8,
          ease: "back.out(1.2)"
        }, "-=0.4");

    } catch (err) {
      console.error("Analysis error:", err);
      setError(err instanceof Error ? err.message : "Failed to analyze file");
      setConnectionStatus("disconnected");
      gsap.to(".upload-zone", { x: 0, keyframes: { x: [0, -10, 10, -10, 10, 0] }, duration: 0.5 }); // Shake
    } finally {
      setIsProcessing(false);
      gsap.to(".upload-zone", { scale: 1, opacity: 1, duration: 0.3 });
    }
  }, []);

  const analyzeUrl = useCallback(async (url: string) => {
    setIsProcessing(true);
    setConnectionStatus("connecting");
    setError(null);

    // Animate to processing state
    gsap.to(".upload-zone", { scale: 0.95, opacity: 0.8, duration: 0.3 });

    try {
      const response = await fetch("http://localhost:8000/api/analyze-url", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({ url }),
      });

      if (!response.ok) {
        const errorData = await response.json().catch(() => ({}));
        throw new Error(errorData.detail || `Analysis failed: ${response.statusText}`);
      }

      setConnectionStatus("connected");
      const data: DetectionResult = await response.json();

      setResult(data);
      setHistory(prev => [data, ...prev.slice(0, 19)]);

      // Dramatic reveal of results
      const tl = gsap.timeline();
      tl.to(".results-container", {
        height: "auto",
        autoAlpha: 1,
        duration: 0.8,
        ease: "power3.inOut"
      })
        .from(".result-card", {
          y: 100,
          opacity: 0,
          stagger: 0.1,
          duration: 0.8,
          ease: "back.out(1.2)"
        }, "-=0.4");

    } catch (err) {
      console.error("URL analysis error:", err);
      setError(err instanceof Error ? err.message : "Failed to analyze URL");
      setConnectionStatus("disconnected");
      gsap.to(".upload-zone", { x: 0, keyframes: { x: [0, -10, 10, -10, 10, 0] }, duration: 0.5 }); // Shake
    } finally {
      setIsProcessing(false);
      gsap.to(".upload-zone", { scale: 1, opacity: 1, duration: 0.3 });
    }
  }, []);

  const titleText = "DeepGuard";

  return (
    <main className="min-h-screen relative overflow-hidden text-white" ref={containerRef}>
      <CustomCursor />
      <ParticleBackground />

      <div className="relative z-10 container mx-auto px-6 py-12 min-h-screen flex flex-col">
        {/* Navbar-ish Header */}
        <header className="flex justify-between items-center mb-12 opacity-0 animate-fade-in" style={{ animationDelay: '1s', animationFillMode: 'forwards' }}>
          <div className="flex items-center gap-2">
            <div className="w-3 h-3 bg-cyan-400 rounded-full animate-pulse shadow-[0_0_15px_rgba(34,211,238,0.8)]"></div>
            <span className="font-mono text-sm tracking-widest text-cyan-400/80">SYSTEM ONLINE</span>
          </div>
          <StatusIndicator status={connectionStatus} />
        </header>

        {/* Hero Section */}
        <div className="flex-1 flex flex-col items-center justify-center -mt-20">
          <h1 className="text-8xl md:text-9xl font-bold tracking-tighter mb-4 flex overflow-hidden perspective-text">
            {titleText.split("").map((char, i) => (
              <span key={i} className="hero-char inline-block bg-clip-text text-transparent bg-gradient-to-b from-white to-white/40">
                {char}
              </span>
            ))}
          </h1>
          <p className="hero-subtitle text-xl md:text-2xl text-cyan-100/60 font-mono tracking-wider mb-12 text-center max-w-2xl">
            Advanced Multimodal Deepfake Detection System
          </p>

          {/* Main Upload Zone - Individual Sections */}
          <div className="upload-zone w-full max-w-6xl">
            <h2 className="text-2xl font-bold text-center mb-8 text-cyan-100/80 font-mono tracking-wide">
              SELECT INPUT TYPE
            </h2>

            {/* Grid of Input Sections */}
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              {/* Video Section */}
              <div
                onClick={() => {
                  setSelectedType("video");
                  setError(null);
                }}
                className="input-section group relative glass-panel-strong p-8 cursor-pointer transform transition-all duration-500 hover:scale-[1.03] hover:shadow-[0_0_60px_rgba(239,68,68,0.4)] border-2 border-transparent hover:border-red-500/50"
              >
                <div className="absolute inset-0 bg-gradient-to-br from-red-500/0 to-red-500/0 group-hover:from-red-500/10 group-hover:to-transparent rounded-xl transition-all duration-500" />
                <div className="absolute inset-0 opacity-0 group-hover:opacity-100 transition-opacity duration-500">
                  <div className="absolute inset-0 bg-red-500/20 blur-3xl rounded-xl" />
                </div>
                <div className="relative z-10">
                  <div className="flex items-center justify-between mb-4">
                    <svg className="w-12 h-12 text-red-400 group-hover:text-red-300 transition-colors duration-300" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M15 10l4.553-2.276A1 1 0 0121 8.618v6.764a1 1 0 01-1.447.894L15 14M5 18h8a2 2 0 002-2V8a2 2 0 00-2-2H5a2 2 0 00-2 2v8a2 2 0 002 2z" />
                    </svg>
                    <div className="w-3 h-3 bg-red-500 rounded-full opacity-0 group-hover:opacity-100 group-hover:animate-pulse transition-opacity duration-300" />
                  </div>
                  <h3 className="text-2xl font-bold text-white mb-2 group-hover:text-red-300 transition-colors duration-300">Video Analysis</h3>
                  <p className="text-gray-400 text-sm font-mono group-hover:text-gray-300 transition-colors duration-300">Upload video files for deepfake detection</p>
                  <div className="mt-4 text-xs text-gray-500 font-mono">Supports: MP4, AVI, MOV, MKV</div>
                </div>
              </div>

              {/* Audio Section */}
              <div
                onClick={() => {
                  setSelectedType("audio");
                  setError(null);
                }}
                className="input-section group relative glass-panel-strong p-8 cursor-pointer transform transition-all duration-500 hover:scale-[1.03] hover:shadow-[0_0_60px_rgba(168,85,247,0.4)] border-2 border-transparent hover:border-purple-500/50"
              >
                <div className="absolute inset-0 bg-gradient-to-br from-purple-500/0 to-purple-500/0 group-hover:from-purple-500/10 group-hover:to-transparent rounded-xl transition-all duration-500" />
                <div className="absolute inset-0 opacity-0 group-hover:opacity-100 transition-opacity duration-500">
                  <div className="absolute inset-0 bg-purple-500/20 blur-3xl rounded-xl" />
                </div>
                <div className="relative z-10">
                  <div className="flex items-center justify-between mb-4">
                    <svg className="w-12 h-12 text-purple-400 group-hover:text-purple-300 transition-colors duration-300" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M19 11a7 7 0 01-7 7m0 0a7 7 0 01-7-7m7 7v4m0 0H8m4 0h4m-4-8a3 3 0 01-3-3V5a3 3 0 116 0v6a3 3 0 01-3 3z" />
                    </svg>
                    <div className="w-3 h-3 bg-purple-500 rounded-full opacity-0 group-hover:opacity-100 group-hover:animate-pulse transition-opacity duration-300" />
                  </div>
                  <h3 className="text-2xl font-bold text-white mb-2 group-hover:text-purple-300 transition-colors duration-300">Audio Analysis</h3>
                  <p className="text-gray-400 text-sm font-mono group-hover:text-gray-300 transition-colors duration-300">Detect voice cloning and audio manipulation</p>
                  <div className="mt-4 text-xs text-gray-500 font-mono">Supports: MP3, WAV, M4A, FLAC</div>
                </div>
              </div>

              {/* Picture Section */}
              <div
                onClick={() => {
                  setSelectedType("image");
                  setError(null);
                }}
                className="input-section group relative glass-panel-strong p-8 cursor-pointer transform transition-all duration-500 hover:scale-[1.03] hover:shadow-[0_0_60px_rgba(34,211,238,0.4)] border-2 border-transparent hover:border-cyan-500/50"
              >
                <div className="absolute inset-0 bg-gradient-to-br from-cyan-500/0 to-cyan-500/0 group-hover:from-cyan-500/10 group-hover:to-transparent rounded-xl transition-all duration-500" />
                <div className="absolute inset-0 opacity-0 group-hover:opacity-100 transition-opacity duration-500">
                  <div className="absolute inset-0 bg-cyan-500/20 blur-3xl rounded-xl" />
                </div>
                <div className="relative z-10">
                  <div className="flex items-center justify-between mb-4">
                    <svg className="w-12 h-12 text-cyan-400 group-hover:text-cyan-300 transition-colors duration-300" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M4 16l4.586-4.586a2 2 0 012.828 0L16 16m-2-2l1.586-1.586a2 2 0 012.828 0L20 14m-6-6h.01M6 20h12a2 2 0 002-2V6a2 2 0 00-2-2H6a2 2 0 00-2 2v12a2 2 0 002 2z" />
                    </svg>
                    <div className="w-3 h-3 bg-cyan-500 rounded-full opacity-0 group-hover:opacity-100 group-hover:animate-pulse transition-opacity duration-300" />
                  </div>
                  <h3 className="text-2xl font-bold text-white mb-2 group-hover:text-cyan-300 transition-colors duration-300">Image Analysis</h3>
                  <p className="text-gray-400 text-sm font-mono group-hover:text-gray-300 transition-colors duration-300">Identify manipulated or AI-generated images</p>
                  <div className="mt-4 text-xs text-gray-500 font-mono">Supports: JPG, PNG, WEBP, GIF</div>
                </div>
              </div>

              {/* Links/URL Section */}
              <div
                onClick={() => {
                  setSelectedType("url");
                  setError(null);
                  const url = prompt("Enter media URL:");
                  if (url) {
                    analyzeUrl(url);
                  }
                }}
                className="input-section group relative glass-panel-strong p-8 cursor-pointer transform transition-all duration-500 hover:scale-[1.03] hover:shadow-[0_0_60px_rgba(245,158,11,0.4)] border-2 border-transparent hover:border-amber-500/50"
              >
                <div className="absolute inset-0 bg-gradient-to-br from-amber-500/0 to-amber-500/0 group-hover:from-amber-500/10 group-hover:to-transparent rounded-xl transition-all duration-500" />
                <div className="absolute inset-0 opacity-0 group-hover:opacity-100 transition-opacity duration-500">
                  <div className="absolute inset-0 bg-amber-500/20 blur-3xl rounded-xl" />
                </div>
                <div className="relative z-10">
                  <div className="flex items-center justify-between mb-4">
                    <svg className="w-12 h-12 text-amber-400 group-hover:text-amber-300 transition-colors duration-300" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M13.828 10.172a4 4 0 00-5.656 0l-4 4a4 4 0 105.656 5.656l1.102-1.101m-.758-4.899a4 4 0 005.656 0l4-4a4 4 0 00-5.656-5.656l-1.1 1.1" />
                    </svg>
                    <div className="w-3 h-3 bg-amber-500 rounded-full opacity-0 group-hover:opacity-100 group-hover:animate-pulse transition-opacity duration-300" />
                  </div>
                  <h3 className="text-2xl font-bold text-white mb-2 group-hover:text-amber-300 transition-colors duration-300">URL Analysis</h3>
                  <p className="text-gray-400 text-sm font-mono group-hover:text-gray-300 transition-colors duration-300">Analyze media from external links and URLs</p>
                  <div className="mt-4 text-xs text-gray-500 font-mono">Paste any media URL</div>
                </div>
              </div>
            </div>

            {/* Hidden File Input */}
            <input
              ref={fileInputRef}
              type="file"
              className="hidden"
              accept={
                selectedType === "video" ? "video/*" :
                  selectedType === "audio" ? "audio/*" :
                    selectedType === "image" ? "image/*" :
                      "*/*"
              }
              onChange={(e) => {
                const file = e.target.files?.[0];
                if (file) {
                  analyzeFile(file);
                }
                // Reset input
                e.target.value = "";
              }}
            />

            {/* Error Display */}
            {error && (
              <div className="mt-6 p-4 rounded-lg bg-red-500/10 border border-red-500/20 text-red-400 text-sm font-mono flex items-center gap-2">
                <div className="w-2 h-2 bg-red-500 rounded-full animate-ping" />
                {error}
              </div>
            )}
          </div>
        </div>

        {/* Results Section (Hidden initially, slides up) */}
        <div className="results-container w-full max-w-6xl mx-auto mt-12 opacity-0 h-0 overflow-hidden">

          {result && (
            <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
              {/* Left: Score Breakdown */}
              <div className="md:col-span-2 space-y-6">

                <div className="grid grid-cols-2 gap-6">
                  <div className="result-card glass-panel p-6 relative overflow-hidden group">
                    <div className="absolute inset-0 bg-gradient-to-br from-blue-500/10 to-transparent opacity-0 group-hover:opacity-100 transition-opacity duration-500" />
                    <h3 className="text-gray-400 font-mono text-sm mb-2">VIDEO CHANNEL</h3>
                    <div className="text-5xl font-bold text-white mb-4">
                      {(result.details.video.score * 100).toFixed(1)}%
                    </div>
                    <div className="h-1.5 w-full bg-white/10 rounded-full overflow-hidden">
                      <div
                        className="h-full bg-blue-500 shadow-[0_0_15px_rgba(59,130,246,0.5)]"
                        style={{ width: `${result.details.video.score * 100}%` }}
                      />
                    </div>
                  </div>

                  <div className="result-card glass-panel p-6 relative overflow-hidden group">
                    <div className="absolute inset-0 bg-gradient-to-br from-purple-500/10 to-transparent opacity-0 group-hover:opacity-100 transition-opacity duration-500" />
                    <h3 className="text-gray-400 font-mono text-sm mb-2">AUDIO CHANNEL</h3>
                    <div className="text-5xl font-bold text-white mb-4">
                      {(result.details.audio.score * 100).toFixed(1)}%
                    </div>
                    <div className="h-1.5 w-full bg-white/10 rounded-full overflow-hidden">
                      <div
                        className="h-full bg-purple-500 shadow-[0_0_15px_rgba(168,85,247,0.5)]"
                        style={{ width: `${result.details.audio.score * 100}%` }}
                      />
                    </div>
                  </div>
                </div>

                <div className="result-card">
                  <DetectionPanel result={result} />
                </div>
              </div>

              {/* Right: Gauge & History */}
              <div className="space-y-6">
                <div className="result-card glass-panel-strong p-8 flex flex-col items-center justify-center min-h-[300px] relative">
                  <div className="absolute inset-0 bg-radial-gradient from-cyan-500/5 to-transparent opacity-50" />
                  <h3 className="text-sm font-mono text-cyan-400 mb-6 tracking-widest uppercase">Global Probability</h3>
                  <ProbabilityGauge
                    value={result.probability}
                    verdict={result.verdict}
                  />
                </div>

                <div className="result-card glass-panel p-6">
                  <h3 className="text-xs font-mono text-gray-500 mb-4 uppercase tracking-wider">Session History</h3>
                  <div className="space-y-3">
                    {history.map((item, idx) => (
                      <div key={idx} className="flex items-center justify-between p-3 rounded-lg bg-white/5 hover:bg-white/10 transition-colors border border-white/5">
                        <div className="flex items-center gap-3">
                          <div className={`w-2 h-2 rounded-full ${item.verdict === 'AUTHENTIC' ? 'bg-emerald-500' : 'bg-red-500'} shadow-[0_0_8px_currentColor]`} />
                          <span className="text-xs font-mono text-gray-300">#{1000 + idx}</span>
                        </div>
                        <div className="text-xs font-bold">
                          {(item.probability * 100).toFixed(1)}%
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              </div>
            </div>
          )}
        </div>
      </div>
    </main>
  );
}

function getScoreColor(score: number): string {
  if (score < 0.3) return "#10b981";
  if (score < 0.7) return "#f59e0b";
  return "#ef4444";
}

