"use client";

import { useCallback, useRef, useState, useEffect } from "react";

type ConnectionStatus = "connected" | "disconnected" | "connecting";

interface UseWebSocketOptions<T = unknown> {
    url: string;
    onMessage?: (data: T) => void;
    onError?: (error: Event) => void;
    reconnectAttempts?: number;
    reconnectInterval?: number;
}

interface UseWebSocketReturn {
    status: ConnectionStatus;
    sendBlob: (blob: Blob) => void;
    sendJson: (data: unknown) => void;
    connect: () => Promise<void>;
    disconnect: () => void;
}

export function useWebSocket<T = unknown>({
    url,
    onMessage,
    onError,
    reconnectAttempts = 3,
    reconnectInterval = 2000,
}: UseWebSocketOptions<T>): UseWebSocketReturn {
    const [status, setStatus] = useState<ConnectionStatus>("disconnected");
    const wsRef = useRef<WebSocket | null>(null);
    const reconnectCountRef = useRef(0);
    const reconnectTimeoutRef = useRef<NodeJS.Timeout | null>(null);

    // Clear reconnect timeout on unmount
    useEffect(() => {
        return () => {
            if (reconnectTimeoutRef.current) {
                clearTimeout(reconnectTimeoutRef.current);
            }
        };
    }, []);

    const connect = useCallback((): Promise<void> => {
        return new Promise((resolve, reject) => {
            if (wsRef.current?.readyState === WebSocket.OPEN) {
                resolve();
                return;
            }

            setStatus("connecting");

            try {
                const ws = new WebSocket(url);
                wsRef.current = ws;

                ws.onopen = () => {
                    setStatus("connected");
                    reconnectCountRef.current = 0;
                    resolve();
                };

                ws.onmessage = (event) => {
                    try {
                        const data = JSON.parse(event.data);
                        onMessage?.(data);
                    } catch {
                        console.error("Failed to parse WebSocket message");
                    }
                };

                ws.onerror = (error) => {
                    console.error("WebSocket error:", error);
                    onError?.(error);
                    reject(error);
                };

                ws.onclose = () => {
                    setStatus("disconnected");
                    wsRef.current = null;

                    // Attempt reconnection
                    if (reconnectCountRef.current < reconnectAttempts) {
                        reconnectCountRef.current++;
                        reconnectTimeoutRef.current = setTimeout(() => {
                            connect().catch(console.error);
                        }, reconnectInterval);
                    }
                };
            } catch (error) {
                setStatus("disconnected");
                reject(error);
            }
        });
    }, [url, onMessage, onError, reconnectAttempts, reconnectInterval]);

    const disconnect = useCallback(() => {
        if (reconnectTimeoutRef.current) {
            clearTimeout(reconnectTimeoutRef.current);
        }
        reconnectCountRef.current = reconnectAttempts; // Prevent reconnection

        if (wsRef.current) {
            wsRef.current.close();
            wsRef.current = null;
        }
        setStatus("disconnected");
    }, [reconnectAttempts]);

    const sendBlob = useCallback((blob: Blob) => {
        if (wsRef.current?.readyState === WebSocket.OPEN) {
            blob.arrayBuffer().then((buffer) => {
                wsRef.current?.send(buffer);
            });
        }
    }, []);

    const sendJson = useCallback((data: unknown) => {
        if (wsRef.current?.readyState === WebSocket.OPEN) {
            wsRef.current.send(JSON.stringify(data));
        }
    }, []);

    return {
        status,
        sendBlob,
        sendJson,
        connect,
        disconnect,
    };
}
