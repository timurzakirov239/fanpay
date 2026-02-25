"use client";

import { useEffect, useState } from "react";
import { analyticsApi, type AnalyticsOverview } from "@/lib/api";

export default function AnalyticsPage() {
    const [data, setData] = useState<AnalyticsOverview | null>(null);

    useEffect(() => {
        analyticsApi.overview().then(setData).catch(() => { });
    }, []);

    if (!data) {
        return (
            <div>
                <h1 className="text-2xl font-bold mb-6">Аналитика</h1>
                <div className="glass-card text-center py-12">
                    <div className="text-4xl mb-4">📈</div>
                    <p>Загрузка данных...</p>
                </div>
            </div>
        );
    }

    const rows = [
        { label: "Входящие сообщения (24ч)", value: data.messages_inbound_24h },
        { label: "Исходящие сообщения (24ч)", value: data.messages_outbound_24h },
        { label: "Входящие сообщения (7д)", value: data.messages_inbound_7d },
        { label: "Исходящие сообщения (7д)", value: data.messages_outbound_7d },
        { label: "Средняя задержка ответа", value: data.avg_reply_latency_ms ? `${data.avg_reply_latency_ms} мс` : "—" },
        { label: "Эскалации (24ч)", value: data.escalation_count_24h },
    ];

    const responseRate = data.messages_inbound_24h > 0
        ? Math.round((data.messages_outbound_24h / data.messages_inbound_24h) * 100)
        : 0;

    return (
        <div>
            <h1 className="text-2xl font-bold mb-2">Аналитика</h1>
            <p className="mb-8" style={{ color: "var(--text-secondary)" }}>Детальная статистика работы AI-продавца</p>

            {/* Response rate */}
            <div className="glass-card mb-6">
                <div className="flex items-center gap-4">
                    <div className="w-20 h-20 rounded-full border-4 flex items-center justify-center" style={{ borderColor: responseRate > 80 ? "var(--success)" : responseRate > 50 ? "var(--warning)" : "var(--danger)" }}>
                        <span className="text-xl font-bold">{responseRate}%</span>
                    </div>
                    <div>
                        <div className="text-lg font-semibold">Процент ответов</div>
                        <div className="text-sm" style={{ color: "var(--text-secondary)" }}>
                            Доля входящих сообщений, на которые бот ответил за 24 часа
                        </div>
                    </div>
                </div>
            </div>

            {/* Table */}
            <div className="glass-card overflow-hidden">
                <table className="w-full">
                    <thead>
                        <tr style={{ borderBottom: "1px solid var(--border)" }}>
                            <th className="text-left py-3 px-4 text-sm font-medium" style={{ color: "var(--text-secondary)" }}>Метрика</th>
                            <th className="text-right py-3 px-4 text-sm font-medium" style={{ color: "var(--text-secondary)" }}>Значение</th>
                        </tr>
                    </thead>
                    <tbody>
                        {rows.map((row) => (
                            <tr key={row.label} style={{ borderBottom: "1px solid rgba(71, 85, 105, 0.2)" }}>
                                <td className="py-3 px-4 text-sm">{row.label}</td>
                                <td className="py-3 px-4 text-sm text-right font-semibold">{row.value}</td>
                            </tr>
                        ))}
                    </tbody>
                </table>
            </div>
        </div>
    );
}
