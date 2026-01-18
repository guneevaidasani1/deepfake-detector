"use client";

import React, { useRef, useEffect } from "react";

interface VideoPreviewProps {
    stream: MediaStream | null;
    isRecording: boolean;
}

export function VideoPreview({ stream, isRecording }: VideoPreviewProps) {
    const videoRef = useRef<HTMLVideoElement>(null);

    useEffect(() => {
        if (videoRef.current && stream) {
            videoRef.current.srcObject = stream;
        }
    }, [stream]);

    return (
        <div className="video-preview">
            {stream ? (
                <>
                    <video
                        ref={videoRef}
                        autoPlay
                        muted
                        playsInline
                        className="mirror"
                        style={{ transform: "scaleX(-1)" }}
                    />
                    <div className="video-overlay" />

                    {/* Scanline effect when recording */}
                    {isRecording && <div className="scanline" />}

                    {/* Corner brackets */}
                    <svg className="absolute inset-0 w-full h-full pointer-events-none">
                        {/* Top Left */}
                        <path
                            d="M24 8 L8 8 L8 24"
                            fill="none"
                            stroke="rgba(34, 211, 238, 0.5)"
                            strokeWidth="2"
                        />
                        {/* Top Right */}
                        <path
                            d="M100% - 24 8 L100% - 8 8 L100% - 8 24"
                            fill="none"
                            stroke="rgba(34, 211, 238, 0.5)"
                            strokeWidth="2"
                            style={{ transform: "translateX(calc(100% - 32px))" }}
                        />
                        {/* Bottom Left */}
                        <path
                            d="M24 100% - 8 L8 100% - 8 L8 100% - 24"
                            fill="none"
                            stroke="rgba(34, 211, 238, 0.5)"
                            strokeWidth="2"
                            style={{ transform: "translateY(calc(100% - 32px))" }}
                        />
                    </svg>

                    {/* Crosshair center */}
                    <div className="absolute top-1/2 left-1/2 transform -translate-x-1/2 -translate-y-1/2 pointer-events-none">
                        <div className="relative w-16 h-16">
                            <div className="absolute top-1/2 left-0 w-full h-px bg-cyan-400/30" />
                            <div className="absolute top-0 left-1/2 w-px h-full bg-cyan-400/30" />
                            <div className="absolute top-1/2 left-1/2 w-2 h-2 -translate-x-1/2 -translate-y-1/2 border border-cyan-400/50 rounded-full" />
                        </div>
                    </div>
                </>
            ) : (
                <div className="absolute inset-0 flex flex-col items-center justify-center text-gray-500">
                    <svg className="w-16 h-16 mb-4 opacity-50" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1} d="M15 10l4.553-2.276A1 1 0 0121 8.618v6.764a1 1 0 01-1.447.894L15 14M5 18h8a2 2 0 002-2V8a2 2 0 00-2-2H5a2 2 0 00-2 2v8a2 2 0 002 2z" />
                    </svg>
                    <p className="text-sm">Camera feed will appear here</p>
                    <p className="text-xs mt-2 text-gray-600">Click "Start Detection" to begin</p>
                </div>
            )}
        </div>
    );
}
