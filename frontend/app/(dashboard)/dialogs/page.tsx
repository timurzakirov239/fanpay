"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { dialogsApi, type ChatSummary } from "@/lib/api";

export default function DialogsPage() {
    const [chats, setChats] = useState<ChatSummary[]>([]);
    const [search, setSearch] = useState("");
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        dialogsApi.list().then(setChats).catch(() => { }).finally(() => setLoading(false));
    }, []);

    const filtered = chats.filter(
        (c) =>
            c.counterparty_name?.toLowerCase().includes(search.toLowerCase()) ||
            c.looking_text?.toLowerCase().includes(search.toLowerCase())
    );

    return (
        <div>
            <h1 className="text-2xl font-bold mb-2">Диалоги</h1>
            <p className="mb-6" style={{ color: "var(--text-secondary)" }}>Все чаты с покупателями FunPay</p>

            {/* Search */}
            <div className="mb-6">
                <input
                    type="text"
                    className="input-field max-w-md"
                    placeholder="🔍 Поиск по имени или товару..."
                    value={search}
                    onChange={(e) => setSearch(e.target.value)}
                />
            </div>

            {/* Chat list */}
            {loading ? (
                <div className="space-y-3">
                    {[1, 2, 3].map((i) => (
                        <div key={i} className="glass-card animate-pulse h-20" />
                    ))}
                </div>
            ) : filtered.length > 0 ? (
                <div className="space-y-3">
                    {filtered.map((chat) => (
                        <Link
                            key={chat.id}
                            href={`/dialogs/${chat.id}`}
                            className="glass-card block"
                        >
                            <div className="flex items-center justify-between">
                                <div className="flex items-center gap-3">
                                    <div className="w-10 h-10 rounded-full bg-gradient-to-br from-blue-400 to-purple-500 flex items-center justify-center text-sm font-bold">
                                        {chat.counterparty_name?.[0]?.toUpperCase() || "?"}
                                    </div>
                                    <div>
                                        <div className="font-medium">{chat.counterparty_name || `Чат ${chat.funpay_chat_id}`}</div>
                                        <div className="text-sm" style={{ color: "var(--text-secondary)" }}>
                                            {chat.looking_text || "Нет описания товара"}
                                        </div>
                                    </div>
                                </div>
                                <div className="text-right">
                                    <div className="text-sm" style={{ color: "var(--text-secondary)" }}>
                                        {chat.last_message_at
                                            ? new Date(chat.last_message_at).toLocaleString("ru-RU", { day: "numeric", month: "short", hour: "2-digit", minute: "2-digit" })
                                            : "—"}
                                    </div>
                                    <div className="badge badge-success mt-1">{chat.message_count} сообщ.</div>
                                </div>
                            </div>
                        </Link>
                    ))}
                </div>
            ) : (
                <div className="glass-card text-center py-12">
                    <div className="text-4xl mb-4">💬</div>
                    <p className="text-lg font-medium">Нет диалогов</p>
                    <p style={{ color: "var(--text-secondary)" }}>
                        Диалоги появятся после подключения FunPay аккаунта и получения первых сообщений
                    </p>
                </div>
            )}
        </div>
    );
}
