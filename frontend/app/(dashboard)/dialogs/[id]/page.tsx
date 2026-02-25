"use client";

import { useEffect, useState } from "react";
import { useParams, useRouter } from "next/navigation";
import { dialogsApi, type MessageData } from "@/lib/api";

export default function DialogDetailPage() {
    const params = useParams();
    const router = useRouter();
    const chatId = params.id as string;

    const [messages, setMessages] = useState<MessageData[]>([]);
    const [reply, setReply] = useState("");
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        if (chatId) {
            dialogsApi.messages(chatId).then(setMessages).catch(() => { }).finally(() => setLoading(false));
        }
    }, [chatId]);

    const handleSend = async (e: React.FormEvent) => {
        e.preventDefault();
        if (!reply.trim()) return;

        try {
            await dialogsApi.send(chatId, reply);
            setReply("");
            // Refresh messages
            const updated = await dialogsApi.messages(chatId);
            setMessages(updated);
        } catch {
            alert("Ошибка отправки");
        }
    };

    return (
        <div className="flex flex-col h-[calc(100vh-64px)]">
            {/* Header */}
            <div className="flex items-center gap-4 mb-4">
                <button onClick={() => router.back()} className="btn-secondary px-3 py-2">
                    ← Назад
                </button>
                <h1 className="text-xl font-bold">Диалог</h1>
                <span className="badge badge-success">{messages.length} сообщ.</span>
            </div>

            {/* Messages */}
            <div className="flex-1 overflow-y-auto space-y-3 px-2 mb-4">
                {loading ? (
                    <div className="space-y-3">
                        {[1, 2, 3].map((i) => (
                            <div key={i} className="h-12 rounded-2xl animate-pulse" style={{ background: "var(--bg-tertiary)", width: "60%" }} />
                        ))}
                    </div>
                ) : messages.length > 0 ? (
                    <div className="flex flex-col gap-3">
                        {messages.map((msg) => (
                            <div
                                key={msg.id}
                                className={`message-bubble ${msg.direction}`}
                            >
                                <div className="text-xs mb-1 opacity-60">
                                    {msg.direction === "inbound" ? "Покупатель" : "🤖 Бот"} ·{" "}
                                    {new Date(msg.created_at).toLocaleTimeString("ru-RU", { hour: "2-digit", minute: "2-digit" })}
                                </div>
                                <div>{msg.text}</div>
                            </div>
                        ))}
                    </div>
                ) : (
                    <div className="text-center py-12" style={{ color: "var(--text-secondary)" }}>
                        Сообщений пока нет
                    </div>
                )}
            </div>

            {/* Reply form */}
            <form onSubmit={handleSend} className="flex gap-3">
                <input
                    type="text"
                    className="input-field flex-1"
                    placeholder="Написать ответ вручную..."
                    value={reply}
                    onChange={(e) => setReply(e.target.value)}
                />
                <button type="submit" className="btn-primary px-6">
                    Отправить
                </button>
            </form>
        </div>
    );
}
