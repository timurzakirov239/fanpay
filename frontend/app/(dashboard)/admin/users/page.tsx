"use client";

import { useEffect, useState } from "react";
import { adminApi } from "@/lib/api";

interface UserSummary {
    id: string;
    email: string;
    role: string;
    accounts_count: number;
    created_at: string;
}

export default function AdminUsersPage() {
    const [users, setUsers] = useState<UserSummary[]>([]);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        adminApi.users().then((u: any) => setUsers(u)).catch(() => { }).finally(() => setLoading(false));
    }, []);

    return (
        <div>
            <h1 className="text-2xl font-bold mb-2">Пользователи</h1>
            <p className="mb-6" style={{ color: "var(--text-secondary)" }}>
                Управление пользователями платформы (superadmin)
            </p>

            <div className="glass-card overflow-hidden">
                <table className="w-full">
                    <thead>
                        <tr style={{ borderBottom: "1px solid var(--border)" }}>
                            <th className="text-left py-3 px-4 text-sm font-medium" style={{ color: "var(--text-secondary)" }}>Email</th>
                            <th className="text-left py-3 px-4 text-sm font-medium" style={{ color: "var(--text-secondary)" }}>Роль</th>
                            <th className="text-center py-3 px-4 text-sm font-medium" style={{ color: "var(--text-secondary)" }}>Аккаунтов</th>
                            <th className="text-right py-3 px-4 text-sm font-medium" style={{ color: "var(--text-secondary)" }}>Регистрация</th>
                        </tr>
                    </thead>
                    <tbody>
                        {loading ? (
                            <tr><td colSpan={4} className="text-center py-8">Загрузка...</td></tr>
                        ) : users.length > 0 ? (
                            users.map((u) => (
                                <tr key={u.id} style={{ borderBottom: "1px solid rgba(71, 85, 105, 0.2)" }}>
                                    <td className="py-3 px-4 text-sm">
                                        <div className="flex items-center gap-2">
                                            <div className="w-7 h-7 rounded-full bg-gradient-to-br from-blue-400 to-purple-500 flex items-center justify-center text-xs font-bold">
                                                {u.email[0].toUpperCase()}
                                            </div>
                                            {u.email}
                                        </div>
                                    </td>
                                    <td className="py-3 px-4">
                                        <span className={`badge ${u.role === "superadmin" ? "badge-warning" : "badge-success"}`}>
                                            {u.role === "superadmin" ? "Админ" : "Продавец"}
                                        </span>
                                    </td>
                                    <td className="py-3 px-4 text-center text-sm">{u.accounts_count}</td>
                                    <td className="py-3 px-4 text-right text-sm" style={{ color: "var(--text-secondary)" }}>
                                        {new Date(u.created_at).toLocaleDateString("ru-RU")}
                                    </td>
                                </tr>
                            ))
                        ) : (
                            <tr><td colSpan={4} className="text-center py-8">Нет пользователей</td></tr>
                        )}
                    </tbody>
                </table>
            </div>
        </div>
    );
}
