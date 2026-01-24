"use client";

import React, { useRef } from "react";
import gsap from "gsap";
import { useGSAP } from "@gsap/react";

interface DetectionResult {
    probability: number;
    verdict: "AUTHENTIC" | "SUSPICIOUS" | "DEEPFAKE" | "UNCERTAIN";
    confidence: number;
    details: {
        video: { score: number; confidence: number };
        audio: { score: number; confidence: number };
    };
    file_type?: "image" | "video";
}

interface DetectionPanelProps {
    result: DetectionResult | null;
}

export function DetectionPanel({ result }: DetectionPanelProps) {
    const containerRef = useRef<HTMLDivElement>(null);

    useGSAP(() => {
        if (!result) return;

        const tl = gsap.timeline();

        // Verdict Badge Pop
        tl.from(".verdict-badge", {
            scale: 0.5,
            opacity: 0,
            duration: 0.6,
            ease: "back.out(1.7)"
        })
            // Text description fade
            .from(".verdict-desc", {
                y: 10,
                opacity: 0,
                duration: 0.4
            }, "-=0.4")
            // Bar growth
            .from(".main-confidence-bar", {
                width: 0,
                duration: 1,
                ease: "power2.out"
            }, "-=0.2")
            // Grid items stagger
            .from(".analysis-item", {
                y: 20,
                opacity: 0,
                duration: 0.5,
                stagger: 0.1
            }, "-=0.8");

    }, { scope: containerRef, dependencies: [result] });
    const getVerdictStyles = (verdict: string) => {
        switch (verdict) {
            case "AUTHENTIC":
                return {
                    badge: "verdict-authentic",
                    icon: (
                        <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
                        </svg>
                    ),
                    label: "Authentic",
                    description: "No deepfake artifacts detected"
                };
            case "SUSPICIOUS":
                return {
                    badge: "verdict-suspicious",
                    icon: (
                        <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z" />
                        </svg>
                    ),
                    label: "Suspicious",
                    description: "Possible manipulation detected"
                };
            case "DEEPFAKE":
                return {
                    badge: "verdict-deepfake",
                    icon: (
                        <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8v4m0 4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
                        </svg>
                    ),
                    label: "Deepfake Detected",
                    description: "High probability of synthetic media"
                };
            default:
                return {
                    badge: "verdict-uncertain",
                    icon: (
                        <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M8.228 9c.549-1.165 2.03-2 3.772-2 2.21 0 4 1.343 4 3 0 1.4-1.278 2.575-3.006 2.907-.542.104-.994.54-.994 1.093m0 3h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
                        </svg>
                    ),
                    label: "Uncertain",
                    description: "Waiting for media input"
                };
        }
    };

    const styles = getVerdictStyles(result?.verdict ?? "UNCERTAIN");

    return (
        <div className="glass-panel-strong p-6" ref={containerRef}>
            <h3 className="text-sm font-medium text-gray-400 mb-4">Detection Result</h3>

            {/* Verdict Badge */}
            <div className={`verdict-badge ${styles.badge} mb-4`}>
                {styles.icon}
                <span>{styles.label}</span>
            </div>

            {/* Description */}
            <p className="text-sm text-gray-400 mb-6 verdict-desc">{styles.description}</p>

            {/* Confidence Meter */}
            <div className="space-y-3">
                <div className="flex items-center justify-between text-sm">
                    <span className="text-gray-400">Model Confidence</span>
                    <span className="font-mono text-gray-300">
                        {result ? `${(result.confidence * 100).toFixed(0)}%` : "--%"}
                    </span>
                </div>
                <div className="metric-bar">
                    <div
                        className="metric-bar-fill bg-cyan-400 main-confidence-bar"
                        style={{ width: `${result ? result.confidence * 100 : 0}%` }}
                    />
                </div>
            </div>

            {/* Separator */}
            <div className="border-t border-white/5 my-5" />

            {/* Technical Details */}
            <div className="space-y-4">
                <h4 className="text-xs font-medium text-gray-500 uppercase tracking-wider">
                    Analysis Breakdown
                </h4>

                <div className="grid grid-cols-2 gap-4 text-sm">
                    <div className="analysis-item">
                        <span className="text-gray-500">Video Score</span>
                        <p className="font-mono text-gray-300">
                            {result ? `${(result.details.video.score * 100).toFixed(2)}%` : "--.--% "}
                        </p>
                    </div>
                    <div className="analysis-item">
                        <span className="text-gray-500">Audio Score</span>
                        <p className="font-mono text-gray-300">
                            {result?.file_type === "image" ? "N/A" : result ? `${(result.details.audio.score * 100).toFixed(2)}%` : "--.--%"}
                        </p>
                    </div>
                    <div className="analysis-item">
                        <span className="text-gray-500">Video Conf.</span>
                        <p className="font-mono text-gray-300">
                            {result ? `${(result.details.video.confidence * 100).toFixed(0)}%` : "--%"}
                        </p>
                    </div>
                    <div className="analysis-item">
                        <span className="text-gray-500">Audio Conf.</span>
                        <p className="font-mono text-gray-300">
                            {result?.file_type === "image" ? "N/A" : result ? `${(result.details.audio.confidence * 100).toFixed(0)}%` : "--%"}
                        </p>
                    </div>
                </div>
            </div>
        </div>
    );
}
