"use client";

import { useCallback, useRef, useState } from "react";

interface UseMediaRecorderOptions {
    onDataAvailable?: (blob: Blob) => void;
    onError?: (error: string) => void;
    timeslice?: number;
    mimeType?: string;
}

interface UseMediaRecorderReturn {
    stream: MediaStream | null;
    isRecording: boolean;
    startRecording: () => Promise<void>;
    stopRecording: () => void;
    error: string | null;
}

export function useMediaRecorder({
    onDataAvailable,
    onError,
    timeslice = 1000,
    mimeType = "video/webm;codecs=vp8,opus",
}: UseMediaRecorderOptions): UseMediaRecorderReturn {
    const [stream, setStream] = useState<MediaStream | null>(null);
    const [isRecording, setIsRecording] = useState(false);
    const [error, setError] = useState<string | null>(null);

    const mediaRecorderRef = useRef<MediaRecorder | null>(null);

    const startRecording = useCallback(async () => {
        try {
            setError(null);

            // Request camera and microphone access
            const mediaStream = await navigator.mediaDevices.getUserMedia({
                video: {
                    width: { ideal: 640 },
                    height: { ideal: 480 },
                    frameRate: { ideal: 30 },
                },
                audio: {
                    echoCancellation: true,
                    noiseSuppression: true,
                    sampleRate: 16000,
                },
            });

            setStream(mediaStream);

            // Find supported mimeType
            let selectedMimeType = mimeType;
            const mimeTypes = [
                "video/webm;codecs=vp8,opus",
                "video/webm;codecs=vp9,opus",
                "video/webm",
                "video/mp4",
            ];

            for (const type of mimeTypes) {
                if (MediaRecorder.isTypeSupported(type)) {
                    selectedMimeType = type;
                    break;
                }
            }

            // Create MediaRecorder
            const mediaRecorder = new MediaRecorder(mediaStream, {
                mimeType: selectedMimeType,
                videoBitsPerSecond: 500000, // 500 kbps for faster transmission
            });

            mediaRecorder.ondataavailable = (event) => {
                if (event.data.size > 0) {
                    onDataAvailable?.(event.data);
                }
            };

            mediaRecorder.onerror = (event) => {
                const errorMessage = "MediaRecorder error occurred";
                setError(errorMessage);
                onError?.(errorMessage);
                console.error("MediaRecorder error:", event);
            };

            mediaRecorder.onstop = () => {
                setIsRecording(false);
            };

            mediaRecorderRef.current = mediaRecorder;
            mediaRecorder.start(timeslice);
            setIsRecording(true);
        } catch (err) {
            let errorMessage = "Failed to access camera/microphone";

            if (err instanceof Error) {
                if (err.name === "NotAllowedError") {
                    errorMessage = "Camera/microphone access denied. Please allow access and try again.";
                } else if (err.name === "NotFoundError") {
                    errorMessage = "No camera or microphone found on this device.";
                } else if (err.name === "NotReadableError") {
                    errorMessage = "Camera or microphone is already in use by another application.";
                } else {
                    errorMessage = err.message;
                }
            }

            setError(errorMessage);
            onError?.(errorMessage);
            throw err;
        }
    }, [onDataAvailable, onError, timeslice, mimeType]);

    const stopRecording = useCallback(() => {
        if (mediaRecorderRef.current && mediaRecorderRef.current.state !== "inactive") {
            mediaRecorderRef.current.stop();
        }

        if (stream) {
            stream.getTracks().forEach((track) => track.stop());
            setStream(null);
        }

        setIsRecording(false);
    }, [stream]);

    return {
        stream,
        isRecording,
        startRecording,
        stopRecording,
        error,
    };
}
