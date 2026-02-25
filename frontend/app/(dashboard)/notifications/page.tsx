"use client";

import { useEffect, useState } from "react";
import { notificationsApi, type NotificationData } from "@/lib/api";

export default function NotificationsPage() {
    const [notifications, setNotifications] = useState<NotificationData[]>([]);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        notificationsApi.list().then(setNotifications).catch(() => { }).finally(() => setLoading(false));
    }, []);

    const handleMarkRead = async (id: string) => {
        await notificationsApi.markRead(id);
        setNotifications((prev) => prev.map((n) => (n.id === id ? { ...n, is_read: true } : n)));
    };

    const typeIcons: Record<string, string> = {
        escalation: "🚨",
        system: "⚙️",
        info: "ℹ️",
    };

    return (
        <div>
            <h1 className="text-2xl font-bold mb-2">Уведомления</h1>
            <p className="mb-6" style={{ color: "var(--text-secondary)" }}>
                Эскалации и системные оповещения
            </p>

            {loading ? (
                <div className="space-y-3">
                    {[1, 2, 3].map((i) => (
                        <div key={i} className="glass-card animate-pulse h-20" />
                    ))}
                </div>
            ) : notifications.length > 0 ? (
                <div className="space-y-3">
                    {notifications.map((n) => (
                        <div
                            key={n.id}
                            className="glass-card"
                            style={{ opacity: n.is_read ? 0.6 : 1 }}
                        >
                            <div className="flex items-start gap-4">
                                <span className="text-2xl">{typeIcons[n.type] || "📌"}</span>
                                <div className="flex-1">
                                    <div className="flex items-center gap-2 mb-1">
                                        <span className="font-medium">{n.title}</span>
                                        {!n.is_read && <span className="badge badge-danger">Новое</span>}
                                    </div>
                                    <p className="text-sm" style={{ color: "var(--text-secondary)" }}>{n.body}</p>
                                    <div className="flex items-center gap-4 mt-2 text-xs" style={{ color: "var(--text-secondary)" }}>
                                        <span>{new Date(n.created_at).toLocaleString("ru-RU")}</span>
                                        {n.chat_id && (
                                            <a href={`/dialogs/${n.chat_id}`} className="text-blue-400 hover:underline">
                                                Открыть чат →
                                            </a>
                                        )}
                                    </div>
                                </div>
                                {!n.is_read && (
                                    <button
                                        onClick={() => handleMarkRead(n.id)}
                                        className="btn-secondary text-xs px-3 py-1"
                                    >
                                        Прочитано
                                    </button>
                                )}
                            </div>
                        </div>
                    ))}
                </div>
            ) : (
                <div className="glass-card text-center py-12">
                    <div className="text-4xl mb-4">🔔</div>
                    <p className="text-lg font-medium">Нет уведомлений</p>
                    <p style={{ color: "var(--text-secondary)" }}>
                        Здесь будут появляться эскалации от бота, когда ему понадобится ваша помощь
                    </p>
                </div>
            )}
        </div>
    );
}
