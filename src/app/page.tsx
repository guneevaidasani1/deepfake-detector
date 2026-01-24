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

          {/* Main Upload Zone - Floating Glass */}
          <div className="upload-zone w-full max-w-3xl glass-panel-strong p-1 transform transition-all hover:scale-[1.01] duration-500 shadow-[0_0_50px_rgba(34,211,238,0.1)]">
            <div className="bg-black/40 backdrop-blur-md rounded-xl p-8 border border-white/5">
              <FileUpload
                onFileSelected={analyzeFile}
                isProcessing={isProcessing}
              />
              {error && (
                <div className="mt-4 p-4 rounded-lg bg-red-500/10 border border-red-500/20 text-red-400 text-sm font-mono flex items-center gap-2">
                  <div className="w-2 h-2 bg-red-500 rounded-full animate-ping" />
                  {error}
                </div>
              )}
            </div>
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

