"use client";

import { useEffect, useState } from "react";
import { analyticsApi, workerApi, type AnalyticsOverview } from "@/lib/api";

export default function DashboardPage() {
    const [analytics, setAnalytics] = useState<AnalyticsOverview | null>(null);
    const [worker, setWorker] = useState<{ running: boolean; accounts_active: number } | null>(null);

    useEffect(() => {
        analyticsApi.overview().then(setAnalytics).catch(() => { });
        workerApi.status().then((s: any) => setWorker(s)).catch(() => { });
    }, []);

    const metrics = analytics
        ? [
            { label: "Входящих за 24ч", value: analytics.messages_inbound_24h, icon: "📥" },
            { label: "Исходящих за 24ч", value: analytics.messages_outbound_24h, icon: "📤" },
            { label: "Входящих за 7д", value: analytics.messages_inbound_7d, icon: "📊" },
            { label: "Исходящих за 7д", value: analytics.messages_outbound_7d, icon: "📈" },
            { label: "Ср. задержка (мс)", value: analytics.avg_reply_latency_ms ?? "—", icon: "⚡" },
            { label: "Эскалаций за 24ч", value: analytics.escalation_count_24h, icon: "🚨" },
        ]
        : [];

    return (
        <div>
            <h1 className="text-2xl font-bold mb-2">Дашборд</h1>
            <p className="mb-8" style={{ color: "var(--text-secondary)" }}>Обзор активности вашего AI-продавца</p>

            {/* Worker Status */}
            <div className="glass-card mb-6 flex items-center gap-4">
                <span className={`status-dot ${worker?.running ? "active" : "inactive"}`} />
                <div>
                    <span className="font-medium">Воркер: </span>
                    <span style={{ color: worker?.running ? "var(--success)" : "var(--text-secondary)" }}>
                        {worker?.running ? `Работает (${worker.accounts_active} акк.)` : "Остановлен"}
                    </span>
                </div>
            </div>

            {/* Metrics Grid */}
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                {metrics.map((m) => (
                    <div key={m.label} className="glass-card">
                        <div className="flex items-center gap-3 mb-3">
                            <span className="text-xl">{m.icon}</span>
                            <span className="text-sm" style={{ color: "var(--text-secondary)" }}>
                                {m.label}
                            </span>
                        </div>
                        <div className="metric-value">{m.value}</div>
                    </div>
                ))}
            </div>

            {/* Empty state */}
            {!analytics && (
                <div className="glass-card text-center py-12">
                    <div className="text-4xl mb-4">📊</div>
                    <p className="text-lg font-medium">Нет данных</p>
                    <p style={{ color: "var(--text-secondary)" }}>
                        Подключите FunPay аккаунт в разделе «Настройки»
                    </p>
                </div>
            )}
        </div>
    );
}
