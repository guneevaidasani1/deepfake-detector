"use client";

import React from "react";

interface ProbabilityGaugeProps {
    value: number; // 0-1
    verdict: "AUTHENTIC" | "SUSPICIOUS" | "DEEPFAKE" | "UNCERTAIN";
    size?: number;
}

export function ProbabilityGauge({
    value,
    verdict,
    size = 220
}: ProbabilityGaugeProps) {
    const strokeWidth = 12;
    const radius = (size - strokeWidth) / 2;
    const circumference = 2 * Math.PI * radius;
    const progress = Math.min(Math.max(value, 0), 1);
    const offset = circumference - (progress * circumference);

    // Determine color based on value
    const getColor = () => {
        if (value < 0.3) return { stroke: "#10b981", glow: "rgba(16, 185, 129, 0.3)" };
        if (value < 0.7) return { stroke: "#f59e0b", glow: "rgba(245, 158, 11, 0.3)" };
        return { stroke: "#ef4444", glow: "rgba(239, 68, 68, 0.3)" };
    };

    const colors = getColor();
    const percentage = (value * 100).toFixed(1);

    return (
        <div className="relative" style={{ width: size, height: size }}>
            {/* Glow effect */}
            <div
                className="absolute inset-0 rounded-full blur-[40px] opacity-30 transition-all duration-500"
                style={{ backgroundColor: colors.stroke }}
            />

            {/* SVG Gauge */}
            <svg
                width={size}
                height={size}
                className="transform -rotate-90"
            >
                {/* Background ring */}
                <circle
                    cx={size / 2}
                    cy={size / 2}
                    r={radius}
                    className="gauge-ring gauge-bg"
                />

                {/* Progress ring */}
                <circle
                    cx={size / 2}
                    cy={size / 2}
                    r={radius}
                    className="gauge-ring gauge-fill"
                    style={{
                        stroke: colors.stroke,
                        strokeDasharray: circumference,
                        strokeDashoffset: offset,
                        filter: `drop-shadow(0 0 8px ${colors.glow})`,
                    }}
                />
            </svg>

            {/* Center content */}
            <div className="absolute inset-0 flex flex-col items-center justify-center">
                <span
                    className="font-mono text-4xl font-bold transition-colors duration-300"
                    style={{ color: colors.stroke }}
                >
                    {percentage}%
                </span>
                <span className="text-xs text-gray-500 mt-1 uppercase tracking-wider">
                    {verdict}
                </span>
            </div>

            {/* Tick marks */}
            <svg
                width={size}
                height={size}
                className="absolute inset-0"
                style={{ transform: 'rotate(-90deg)' }}
            >
                {[0, 0.25, 0.5, 0.75, 1].map((tick, i) => {
                    const angle = tick * 360;
                    const x1 = size / 2 + (radius - 20) * Math.cos((angle * Math.PI) / 180);
                    const y1 = size / 2 + (radius - 20) * Math.sin((angle * Math.PI) / 180);
                    const x2 = size / 2 + (radius - 12) * Math.cos((angle * Math.PI) / 180);
                    const y2 = size / 2 + (radius - 12) * Math.sin((angle * Math.PI) / 180);

                    return (
                        <line
                            key={i}
                            x1={x1}
                            y1={y1}
                            x2={x2}
                            y2={y2}
                            stroke="rgba(255,255,255,0.2)"
                            strokeWidth={2}
                            strokeLinecap="round"
                        />
                    );
                })}
            </svg>
        </div>
    );
}
