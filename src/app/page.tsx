"use client";

import { useState, useCallback } from "react";
import { ProbabilityGauge } from "@/components/ProbabilityGauge";
import { FileUpload } from "@/components/FileUpload";
import { DetectionPanel } from "@/components/DetectionPanel";
import { StatusIndicator } from "@/components/StatusIndicator";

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
  const [isProcessing, setIsProcessing] = useState(false);
  const [result, setResult] = useState<DetectionResult | null>(null);
  const [history, setHistory] = useState<DetectionResult[]>([]);
  const [connectionStatus, setConnectionStatus] = useState<"connected" | "disconnected" | "connecting">("disconnected");
  const [error, setError] = useState<string | null>(null);

  const analyzeFile = useCallback(async (file: File) => {
    setIsProcessing(true);
    setConnectionStatus("connecting");
    setError(null);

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

    } catch (err) {
      console.error("Analysis error:", err);
      setError(err instanceof Error ? err.message : "Failed to analyze file");
      setConnectionStatus("disconnected");
    } finally {
      setIsProcessing(false);
    }
  }, []);

  return (
    <main className="min-h-screen p-6 lg:p-8">
      {/* Header */}
      <header className="mb-8">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-4">
            <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-cyan-400 to-cyan-600 flex items-center justify-center">
              <svg className="w-6 h-6 text-slate-900" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12l2 2 4-4m5.618-4.016A11.955 11.955 0 0112 2.944a11.955 11.955 0 01-8.618 3.04A12.02 12.02 0 003 9c0 5.591 3.824 10.29 9 11.622 5.176-1.332 9-6.03 9-11.622 0-1.042-.133-2.052-.382-3.016z" />
              </svg>
            </div>
            <div>
              <h1 className="text-2xl font-bold tracking-tight">DeepGuard</h1>
              <p className="text-sm text-gray-400 font-mono">Real-Time Deepfake Detection</p>
            </div>
          </div>
          <StatusIndicator status={connectionStatus} />
        </div>
      </header>

      {/* Main Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Left Panel - File Upload */}
        <div className="lg:col-span-2 space-y-6">
          <div className="glass-panel-strong p-6">
            <div className="flex items-center justify-between mb-4">
              <h2 className="text-lg font-semibold flex items-center gap-2">
                <span className="w-2 h-2 rounded-full bg-cyan-400"></span>
                Upload Media
              </h2>
            </div>

            <FileUpload
              onFileSelected={analyzeFile}
              isProcessing={isProcessing}
            />

            {error && (
              <div className="mt-4 p-4 rounded-lg bg-red-500/10 border border-red-500/20 text-red-400 text-sm">
                {error}
              </div>
            )}
          </div>

          {/* Individual Scores */}
          <div className="grid grid-cols-2 gap-4">
            <div className="glass-panel p-5">
              <div className="flex items-center gap-3 mb-3">
                <div className="w-8 h-8 rounded-lg bg-blue-500/20 flex items-center justify-center">
                  <svg className="w-4 h-4 text-blue-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 10l4.553-2.276A1 1 0 0121 8.618v6.764a1 1 0 01-1.447.894L15 14M5 18h8a2 2 0 002-2V8a2 2 0 00-2-2H5a2 2 0 00-2 2v8a2 2 0 002 2z" />
                  </svg>
                </div>
                <span className="text-sm text-gray-400">Video Analysis</span>
              </div>
              <div className="font-mono text-2xl font-bold">
                {result ? `${(result.details.video.score * 100).toFixed(1)}%` : "--.--%"}
              </div>
              <div className="mt-2 metric-bar">
                <div
                  className="metric-bar-fill"
                  style={{
                    width: `${result ? result.details.video.score * 100 : 0}%`,
                    backgroundColor: result ? getScoreColor(result.details.video.score) : "#6b7280"
                  }}
                />
              </div>
            </div>

            <div className="glass-panel p-5">
              <div className="flex items-center gap-3 mb-3">
                <div className="w-8 h-8 rounded-lg bg-purple-500/20 flex items-center justify-center">
                  <svg className="w-4 h-4 text-purple-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 11a7 7 0 01-7 7m0 0a7 7 0 01-7-7m7 7v4m0 0H8m4 0h4m-4-8a3 3 0 01-3-3V5a3 3 0 116 0v6a3 3 0 01-3 3z" />
                  </svg>
                </div>
                <span className="text-sm text-gray-400">Audio Analysis</span>
              </div>
              <div className="font-mono text-2xl font-bold">
                {result ? `${(result.details.audio.score * 100).toFixed(1)}%` : "--.--%"}
              </div>
              <div className="mt-2 metric-bar">
                <div
                  className="metric-bar-fill"
                  style={{
                    width: `${result ? result.details.audio.score * 100 : 0}%`,
                    backgroundColor: result ? getScoreColor(result.details.audio.score) : "#6b7280"
                  }}
                />
              </div>
            </div>
          </div>
        </div>

        {/* Right Panel - Detection Results */}
        <div className="space-y-6">
          <DetectionPanel result={result} />

          {/* Gauge */}
          <div className="glass-panel-strong p-6 flex flex-col items-center">
            <h3 className="text-sm font-medium text-gray-400 mb-4">Deepfake Probability</h3>
            <ProbabilityGauge
              value={result?.probability ?? 0}
              verdict={result?.verdict ?? "UNCERTAIN"}
            />
          </div>

          {/* History */}
          <div className="glass-panel p-5">
            <h3 className="text-sm font-medium text-gray-400 mb-4">Detection History</h3>
            <div className="space-y-2 max-h-[200px] overflow-y-auto">
              {history.length === 0 ? (
                <p className="text-sm text-gray-500 text-center py-4">No detections yet</p>
              ) : (
                history.map((item, idx) => (
                  <div key={idx} className="timeline-item">
                    <div
                      className="w-2 h-2 rounded-full"
                      style={{ backgroundColor: getVerdictColor(item.verdict) }}
                    />
                    <span className="font-mono text-xs text-gray-400">
                      {(item.probability * 100).toFixed(1)}%
                    </span>
                    <span className={`text-xs px-2 py-0.5 rounded ${getVerdictBadgeClass(item.verdict)}`}>
                      {item.verdict}
                    </span>
                  </div>
                ))
              )}
            </div>
          </div>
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

function getVerdictColor(verdict: string): string {
  switch (verdict) {
    case "AUTHENTIC": return "#10b981";
    case "SUSPICIOUS": return "#f59e0b";
    case "DEEPFAKE": return "#ef4444";
    default: return "#6b7280";
  }
}

function getVerdictBadgeClass(verdict: string): string {
  switch (verdict) {
    case "AUTHENTIC": return "bg-emerald-500/20 text-emerald-400";
    case "SUSPICIOUS": return "bg-amber-500/20 text-amber-400";
    case "DEEPFAKE": return "bg-red-500/20 text-red-400";
    default: return "bg-gray-500/20 text-gray-400";
  }
}
