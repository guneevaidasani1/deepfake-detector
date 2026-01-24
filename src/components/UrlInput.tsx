"use client";

import React, { useState } from "react";

interface UrlInputProps {
    onUrlSubmit: (url: string) => void;
    isProcessing: boolean;
}

// Platform icons and colors
const PLATFORMS = [
    { name: "YouTube", icon: "▶", color: "#FF0000", domains: ["youtube.com", "youtu.be"] },
    { name: "Instagram", icon: "📷", color: "#E4405F", domains: ["instagram.com"] },
    { name: "TikTok", icon: "♪", color: "#00F2EA", domains: ["tiktok.com"] },
    { name: "Twitter", icon: "𝕏", color: "#1DA1F2", domains: ["twitter.com", "x.com"] },
];

export function UrlInput({ onUrlSubmit, isProcessing }: UrlInputProps) {
    const [url, setUrl] = useState("");
    const [error, setError] = useState<string | null>(null);
    const [detectedPlatform, setDetectedPlatform] = useState<typeof PLATFORMS[0] | null>(null);

    const detectPlatform = (inputUrl: string) => {
        const lowercaseUrl = inputUrl.toLowerCase();
        for (const platform of PLATFORMS) {
            if (platform.domains.some(domain => lowercaseUrl.includes(domain))) {
                return platform;
            }
        }
        return null;
    };

    const handleUrlChange = (e: React.ChangeEvent<HTMLInputElement>) => {
        const newUrl = e.target.value;
        setUrl(newUrl);
        setError(null);
        setDetectedPlatform(detectPlatform(newUrl));
    };

    const validateUrl = (inputUrl: string): boolean => {
        if (!inputUrl.trim()) {
            setError("Please enter a URL");
            return false;
        }

        const urlLower = inputUrl.toLowerCase().trim();
        if (!urlLower.startsWith("http://") && !urlLower.startsWith("https://")) {
            setError("URL must start with http:// or https://");
            return false;
        }

        // Check if it's a known platform
        const knownDomains = [
            "youtube.com", "youtu.be",
            "instagram.com",
            "tiktok.com",
            "twitter.com", "x.com",
            "facebook.com", "fb.watch",
            "vimeo.com",
            "reddit.com",
            "dailymotion.com",
        ];

        if (!knownDomains.some(domain => urlLower.includes(domain))) {
            setError("Please enter a URL from a supported platform (YouTube, Instagram, TikTok, Twitter/X, Facebook, etc.)");
            return false;
        }

        return true;
    };

    const handleSubmit = (e: React.FormEvent) => {
        e.preventDefault();
        if (isProcessing) return;

        if (validateUrl(url)) {
            onUrlSubmit(url.trim());
        }
    };

    const handlePaste = async () => {
        try {
            const text = await navigator.clipboard.readText();
            setUrl(text);
            setDetectedPlatform(detectPlatform(text));
            setError(null);
        } catch {
            setError("Unable to paste from clipboard");
        }
    };

    return (
        <div className="space-y-6">
            {/* Supported Platforms */}
            <div className="flex items-center justify-center gap-4 mb-2">
                {PLATFORMS.map((platform) => (
                    <div
                        key={platform.name}
                        className={`flex items-center gap-2 px-3 py-1.5 rounded-full transition-all duration-300 ${detectedPlatform?.name === platform.name
                            ? "bg-white/10 ring-2 ring-offset-2 ring-offset-transparent"
                            : "bg-white/5 opacity-60 hover:opacity-100"
                            }`}
                        style={{
                            borderColor: detectedPlatform?.name === platform.name ? platform.color : "transparent",
                            boxShadow: detectedPlatform?.name === platform.name ? `0 0 20px ${platform.color}40` : "none"
                        }}
                    >
                        <span className="text-lg">{platform.icon}</span>
                        <span className="text-xs font-mono text-gray-300">{platform.name}</span>
                    </div>
                ))}
            </div>

            {/* URL Input Form */}
            <form onSubmit={handleSubmit} className="space-y-4">
                <div className="relative">
                    <div className="absolute left-4 top-1/2 -translate-y-1/2 text-gray-400">
                        <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M13.828 10.172a4 4 0 00-5.656 0l-4 4a4 4 0 105.656 5.656l1.102-1.101m-.758-4.899a4 4 0 005.656 0l4-4a4 4 0 00-5.656-5.656l-1.1 1.1" />
                        </svg>
                    </div>
                    <input
                        type="text"
                        value={url}
                        onChange={handleUrlChange}
                        placeholder="Paste video URL here..."
                        disabled={isProcessing}
                        className={`
                            w-full pl-12 pr-24 py-4 rounded-xl
                            bg-white/5 border border-white/10
                            text-white placeholder-gray-500
                            focus:outline-none focus:border-cyan-400/50 focus:ring-2 focus:ring-cyan-400/20
                            transition-all duration-300
                            font-mono text-sm
                            ${isProcessing ? "opacity-50 cursor-not-allowed" : ""}
                            ${error ? "border-red-500/50 ring-2 ring-red-500/20" : ""}
                        `}
                    />
                    <button
                        type="button"
                        onClick={handlePaste}
                        disabled={isProcessing}
                        className="absolute right-3 top-1/2 -translate-y-1/2 px-3 py-1.5 text-xs font-mono text-gray-400 hover:text-cyan-400 bg-white/5 hover:bg-white/10 rounded-lg transition-all duration-200"
                    >
                        PASTE
                    </button>
                </div>

                {/* Error Message */}
                {error && (
                    <div className="flex items-center gap-2 text-red-400 text-sm font-mono">
                        <div className="w-2 h-2 bg-red-500 rounded-full animate-pulse" />
                        {error}
                    </div>
                )}

                {/* Detected Platform Indicator */}
                {detectedPlatform && !error && (
                    <div className="flex items-center gap-2 text-sm">
                        <div
                            className="w-2 h-2 rounded-full"
                            style={{ backgroundColor: detectedPlatform.color }}
                        />
                        <span className="text-gray-400">
                            Detected: <span className="text-white font-medium">{detectedPlatform.name}</span>
                        </span>
                    </div>
                )}

                {/* Submit Button */}
                <button
                    type="submit"
                    disabled={isProcessing || !url.trim()}
                    className={`
                        w-full py-4 rounded-xl font-medium text-sm
                        transition-all duration-300 transform
                        ${isProcessing
                            ? "bg-cyan-500/20 text-cyan-400/50 cursor-not-allowed"
                            : url.trim()
                                ? "bg-gradient-to-r from-cyan-500 to-blue-500 text-white hover:scale-[1.02] hover:shadow-[0_0_30px_rgba(34,211,238,0.3)] active:scale-[0.98]"
                                : "bg-white/5 text-gray-500 cursor-not-allowed"
                        }
                    `}
                >
                    {isProcessing ? (
                        <span className="flex items-center justify-center gap-3">
                            <div className="w-5 h-5 border-2 border-cyan-400/30 border-t-cyan-400 rounded-full animate-spin" />
                            Downloading & Analyzing...
                        </span>
                    ) : (
                        <span className="flex items-center justify-center gap-2">
                            <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
                            </svg>
                            Analyze Video
                        </span>
                    )}
                </button>
            </form>

            {/* Help Text */}
            <p className="text-center text-xs text-gray-500 font-mono">
                Supports YouTube, Instagram, TikTok, Twitter/X, Facebook, Vimeo & more
            </p>
        </div>
    );
}
