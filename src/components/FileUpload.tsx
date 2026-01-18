"use client";

import React, { useRef, useState } from "react";

interface FileUploadProps {
    onFileSelected: (file: File) => void;
    isProcessing: boolean;
    acceptedTypes?: string;
}

export function FileUpload({
    onFileSelected,
    isProcessing,
    acceptedTypes = "image/*,video/*"
}: FileUploadProps) {
    const fileInputRef = useRef<HTMLInputElement>(null);
    const [preview, setPreview] = useState<string | null>(null);
    const [fileName, setFileName] = useState<string | null>(null);
    const [isDragging, setIsDragging] = useState(false);

    const handleFileChange = (file: File | null) => {
        if (!file) return;

        setFileName(file.name);

        // Create preview
        const url = URL.createObjectURL(file);
        setPreview(url);

        // Notify parent
        onFileSelected(file);
    };

    const handleInputChange = (e: React.ChangeEvent<HTMLInputElement>) => {
        const file = e.target.files?.[0] || null;
        handleFileChange(file);
    };

    const handleDrop = (e: React.DragEvent) => {
        e.preventDefault();
        setIsDragging(false);
        const file = e.dataTransfer.files[0];
        handleFileChange(file);
    };

    const handleDragOver = (e: React.DragEvent) => {
        e.preventDefault();
        setIsDragging(true);
    };

    const handleDragLeave = () => {
        setIsDragging(false);
    };

    const handleClick = () => {
        fileInputRef.current?.click();
    };

    const isVideo = fileName?.match(/\.(mp4|webm|mov|avi)$/i);

    return (
        <div className="space-y-4">
            {/* Drop Zone */}
            <div
                onClick={handleClick}
                onDrop={handleDrop}
                onDragOver={handleDragOver}
                onDragLeave={handleDragLeave}
                className={`
          relative min-h-[300px] rounded-xl border-2 border-dashed cursor-pointer
          transition-all duration-300 flex items-center justify-center
          ${isDragging
                        ? 'border-cyan-400 bg-cyan-400/10'
                        : 'border-white/10 hover:border-white/20 bg-white/[0.02]'
                    }
          ${isProcessing ? 'pointer-events-none opacity-50' : ''}
        `}
            >
                <input
                    ref={fileInputRef}
                    type="file"
                    accept={acceptedTypes}
                    onChange={handleInputChange}
                    className="hidden"
                />

                {preview ? (
                    <div className="absolute inset-0 rounded-xl overflow-hidden">
                        {isVideo ? (
                            <video
                                src={preview}
                                className="w-full h-full object-contain bg-black"
                                controls
                                muted
                            />
                        ) : (
                            <img
                                src={preview}
                                alt="Preview"
                                className="w-full h-full object-contain"
                            />
                        )}
                        <div className="absolute inset-0 bg-gradient-to-t from-black/60 via-transparent to-transparent" />
                        <div className="absolute bottom-4 left-4 right-4">
                            <p className="text-sm text-white/80 font-mono truncate">{fileName}</p>
                        </div>
                    </div>
                ) : (
                    <div className="text-center p-8">
                        <div className="w-16 h-16 mx-auto mb-4 rounded-2xl bg-white/5 flex items-center justify-center">
                            <svg className="w-8 h-8 text-gray-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M4 16l4.586-4.586a2 2 0 012.828 0L16 16m-2-2l1.586-1.586a2 2 0 012.828 0L20 14m-6-6h.01M6 20h12a2 2 0 002-2V6a2 2 0 00-2-2H6a2 2 0 00-2 2v12a2 2 0 002 2z" />
                            </svg>
                        </div>
                        <p className="text-gray-300 font-medium mb-1">
                            Drop an image or video here
                        </p>
                        <p className="text-sm text-gray-500">
                            or click to browse files
                        </p>
                        <p className="text-xs text-gray-600 mt-3">
                            Supports: JPG, PNG, GIF, MP4, WebM
                        </p>
                    </div>
                )}

                {/* Processing overlay */}
                {isProcessing && (
                    <div className="absolute inset-0 bg-black/60 backdrop-blur-sm rounded-xl flex items-center justify-center">
                        <div className="text-center">
                            <div className="w-12 h-12 mx-auto mb-3 border-4 border-cyan-400/30 border-t-cyan-400 rounded-full animate-spin" />
                            <p className="text-cyan-400 font-medium">Analyzing...</p>
                        </div>
                    </div>
                )}
            </div>

            {/* File info */}
            {preview && !isProcessing && (
                <button
                    onClick={(e) => {
                        e.stopPropagation();
                        setPreview(null);
                        setFileName(null);
                        if (fileInputRef.current) fileInputRef.current.value = '';
                    }}
                    className="w-full py-2 text-sm text-gray-400 hover:text-white transition-colors"
                >
                    Clear and upload another file
                </button>
            )}
        </div>
    );
}
