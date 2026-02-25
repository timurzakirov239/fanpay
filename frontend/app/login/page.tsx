"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { authApi, ApiError } from "@/lib/api";

export default function LoginPage() {
    const router = useRouter();
    const [isRegister, setIsRegister] = useState(false);
    const [email, setEmail] = useState("");
    const [password, setPassword] = useState("");
    const [error, setError] = useState("");
    const [loading, setLoading] = useState(false);

    const handleSubmit = async (e: React.FormEvent) => {
        e.preventDefault();
        setError("");
        setLoading(true);

        try {
            if (isRegister) {
                await authApi.register(email, password);
            }
            await authApi.login(email, password);
            router.push("/dashboard");
        } catch (err) {
            if (err instanceof ApiError) {
                setError(err.message);
            } else {
                setError("Ошибка соединения с сервером");
            }
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="min-h-screen flex items-center justify-center p-4" style={{ background: "radial-gradient(ellipse at top, #1e3a5f 0%, #0f172a 60%)" }}>
            <div className="fade-in glass-card w-full max-w-md">
                {/* Logo */}
                <div className="text-center mb-8">
                    <div className="inline-flex items-center justify-center w-16 h-16 rounded-2xl bg-gradient-to-br from-blue-500 to-purple-600 mb-4">
                        <span className="text-2xl">🤖</span>
                    </div>
                    <h1 className="text-2xl font-bold">FunPay AI Seller</h1>
                    <p className="text-sm mt-1" style={{ color: "var(--text-secondary)" }}>
                        AI-помощник продавца 24/7
                    </p>
                </div>

                {/* Tabs */}
                <div className="flex gap-1 p-1 rounded-xl mb-6" style={{ background: "var(--bg-primary)" }}>
                    <button
                        onClick={() => setIsRegister(false)}
                        className={`flex-1 py-2 rounded-lg text-sm font-medium transition-all ${!isRegister ? "bg-gradient-to-r from-blue-500 to-blue-600 text-white" : ""}`}
                        style={isRegister ? { color: "var(--text-secondary)" } : {}}
                    >
                        Вход
                    </button>
                    <button
                        onClick={() => setIsRegister(true)}
                        className={`flex-1 py-2 rounded-lg text-sm font-medium transition-all ${isRegister ? "bg-gradient-to-r from-blue-500 to-blue-600 text-white" : ""}`}
                        style={!isRegister ? { color: "var(--text-secondary)" } : {}}
                    >
                        Регистрация
                    </button>
                </div>

                {/* Form */}
                <form onSubmit={handleSubmit} className="space-y-4">
                    <div>
                        <label className="form-label">Email</label>
                        <input
                            type="email"
                            className="input-field"
                            placeholder="seller@example.com"
                            value={email}
                            onChange={(e) => setEmail(e.target.value)}
                            required
                        />
                    </div>

                    <div>
                        <label className="form-label">Пароль</label>
                        <input
                            type="password"
                            className="input-field"
                            placeholder="••••••••"
                            value={password}
                            onChange={(e) => setPassword(e.target.value)}
                            required
                            minLength={6}
                        />
                    </div>

                    {error && (
                        <div className="p-3 rounded-lg text-sm" style={{ background: "rgba(239, 68, 68, 0.1)", color: "var(--danger)" }}>
                            {error}
                        </div>
                    )}

                    <button type="submit" className="btn-primary w-full" disabled={loading}>
                        {loading ? (
                            <span className="inline-block w-4 h-4 border-2 border-white/30 border-t-white rounded-full animate-spin" />
                        ) : isRegister ? (
                            "Создать аккаунт"
                        ) : (
                            "Войти"
                        )}
                    </button>
                </form>

                <p className="text-center text-xs mt-6" style={{ color: "var(--text-secondary)" }}>
                    Безопасное подключение к FunPay через сессионный токен
                </p>
            </div>
        </div>
    );
}
