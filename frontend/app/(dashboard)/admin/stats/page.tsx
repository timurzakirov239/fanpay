"use client";

import { useEffect, useState } from "react";
import { adminApi } from "@/lib/api";

interface PlatformStats {
    total_users: number;
    total_accounts: number;
    total_chats: number;
    total_messages: number;
}

export default function AdminStatsPage() {
    const [stats, setStats] = useState<PlatformStats | null>(null);

    useEffect(() => {
        adminApi.stats().then((s: any) => setStats(s)).catch(() => { });
    }, []);

    const cards = stats
        ? [
            { label: "Пользователей", value: stats.total_users, icon: "👥" },
            { label: "FunPay аккаунтов", value: stats.total_accounts, icon: "🔑" },
            { label: "Чатов", value: stats.total_chats, icon: "💬" },
            { label: "Сообщений", value: stats.total_messages, icon: "📨" },
        ]
        : [];

    return (
        <div>
            <h1 className="text-2xl font-bold mb-2">Статистика платформы</h1>
            <p className="mb-8" style={{ color: "var(--text-secondary)" }}>Общие метрики SaaS-платформы (superadmin)</p>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                {cards.map((c) => (
                    <div key={c.label} className="glass-card">
                        <div className="flex items-center gap-3 mb-3">
                            <span className="text-2xl">{c.icon}</span>
                            <span className="text-sm" style={{ color: "var(--text-secondary)" }}>{c.label}</span>
                        </div>
                        <div className="metric-value">{c.value}</div>
                    </div>
                ))}
            </div>

            {!stats && (
                <div className="glass-card text-center py-12">
                    <div className="text-4xl mb-4">🏢</div>
                    <p>Загрузка статистики...</p>
                </div>
            )}
        </div>
    );
}
