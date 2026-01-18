"use client";

import React from "react";

type ConnectionStatus = "connected" | "disconnected" | "connecting";

interface StatusIndicatorProps {
    status: ConnectionStatus;
}

export function StatusIndicator({ status }: StatusIndicatorProps) {
    const getStatusConfig = () => {
        switch (status) {
            case "connected":
                return {
                    dotClass: "status-dot connected",
                    label: "Connected",
                    labelClass: "text-emerald-400"
                };
            case "connecting":
                return {
                    dotClass: "status-dot connecting",
                    label: "Connecting...",
                    labelClass: "text-amber-400"
                };
            default:
                return {
                    dotClass: "status-dot disconnected",
                    label: "Disconnected",
                    labelClass: "text-gray-400"
                };
        }
    };

    const config = getStatusConfig();

    return (
        <div className="glass-panel px-4 py-2 flex items-center gap-3">
            <div className={config.dotClass} />
            <div className="flex flex-col">
                <span className={`text-xs font-medium ${config.labelClass}`}>
                    {config.label}
                </span>
                <span className="text-[10px] text-gray-500 font-mono">
                    ws://localhost:8000
                </span>
            </div>
        </div>
    );
}
