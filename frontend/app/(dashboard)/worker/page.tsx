"use client";

import { useEffect, useState } from "react";
import { workerApi } from "@/lib/api";

export default function WorkerPage() {
    const [status, setStatus] = useState<any>(null);

    useEffect(() => {
        const load = () => workerApi.status().then(setStatus).catch(() => { });
        load();
        const interval = setInterval(load, 10000); // Poll every 10s
        return () => clearInterval(interval);
    }, []);

    return (
        <div>
            <h1 className="text-2xl font-bold mb-2">Воркер</h1>
            <p className="mb-8" style={{ color: "var(--text-secondary)" }}>Статус фонового процесса AI-продавца</p>

            {/* Status card */}
            <div className="glass-card mb-6">
                <div className="flex items-center gap-4 mb-4">
                    <span className={`status-dot ${status?.running ? "active" : "inactive"}`} />
                    <span className="text-lg font-semibold">
                        {status?.running ? "Воркер работает" : "Воркер остановлен"}
                    </span>
                </div>

                <div className="grid grid-cols-2 gap-4">
                    <div>
                        <div className="text-sm" style={{ color: "var(--text-secondary)" }}>Активных аккаунтов</div>
                        <div className="text-2xl font-bold" style={{ color: "var(--accent)" }}>{status?.accounts_active ?? 0}</div>
                    </div>
                    <div>
                        <div className="text-sm" style={{ color: "var(--text-secondary)" }}>Последний heartbeat</div>
                        <div className="text-sm font-medium">
                            {status?.last_heartbeat
                                ? new Date(status.last_heartbeat).toLocaleString("ru-RU")
                                : "—"}
                        </div>
                    </div>
                </div>
            </div>

            {/* Info */}
            <div className="glass-card">
                <h2 className="text-lg font-semibold mb-3">ℹ️ Как запустить воркер</h2>
                <div className="text-sm space-y-2" style={{ color: "var(--text-secondary)" }}>
                    <p>Воркер — отдельный процесс, который слушает события FunPay и генерирует ответы.</p>
                    <pre className="p-3 rounded-lg text-xs" style={{ background: "var(--bg-primary)" }}>
                        cd backend{"\n"}python -m app.worker.run_worker
                    </pre>
                    <p>При первом запуске воркер загружает все активные аккаунты из базы данных.</p>
                </div>
            </div>
        </div>
    );
}
