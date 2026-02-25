"use client";

import { useEffect, useState } from "react";
import { settingsApi, funpayApi, type Settings, ApiError } from "@/lib/api";

export default function SettingsPage() {
    const [settings, setSettings] = useState<Settings | null>(null);
    const [goldenKey, setGoldenKey] = useState("");
    const [userAgent, setUserAgent] = useState("");
    const [saving, setSaving] = useState(false);
    const [message, setMessage] = useState<{ type: "ok" | "error"; text: string } | null>(null);

    useEffect(() => {
        settingsApi.get().then(setSettings).catch(() => { });
    }, []);

    const handleSaveAccount = async (e: React.FormEvent) => {
        e.preventDefault();
        setSaving(true);
        setMessage(null);
        try {
            await funpayApi.createAccount(goldenKey, userAgent || "Mozilla/5.0");
            setMessage({ type: "ok", text: "FunPay аккаунт подключён!" });
            setGoldenKey("");
            // Reload settings
            settingsApi.get().then(setSettings).catch(() => { });
        } catch (err) {
            setMessage({ type: "error", text: err instanceof ApiError ? err.message : "Ошибка сохранения" });
        } finally {
            setSaving(false);
        }
    };

    const handleSaveSettings = async () => {
        if (!settings) return;
        setSaving(true);
        setMessage(null);
        try {
            const updated = await settingsApi.update(settings);
            setSettings(updated);
            setMessage({ type: "ok", text: "Настройки сохранены" });
        } catch (err) {
            setMessage({ type: "error", text: err instanceof ApiError ? err.message : "Ошибка" });
        } finally {
            setSaving(false);
        }
    };

    return (
        <div>
            <h1 className="text-2xl font-bold mb-2">Настройки</h1>
            <p className="mb-8" style={{ color: "var(--text-secondary)" }}>Конфигурация FunPay аккаунта и AI-бота</p>

            {message && (
                <div
                    className="p-3 rounded-lg text-sm mb-6"
                    style={{
                        background: message.type === "ok" ? "rgba(34, 197, 94, 0.1)" : "rgba(239, 68, 68, 0.1)",
                        color: message.type === "ok" ? "var(--success)" : "var(--danger)",
                    }}
                >
                    {message.text}
                </div>
            )}

            {/* FunPay Account Section */}
            <div className="glass-card mb-6">
                <h2 className="text-lg font-semibold mb-4">🔑 Подключение FunPay</h2>
                <form onSubmit={handleSaveAccount} className="space-y-4">
                    <div>
                        <label className="form-label">Golden Key (сессионный токен)</label>
                        <input
                            type="password"
                            className="input-field"
                            placeholder="Вставьте golden_key из cookie FunPay"
                            value={goldenKey}
                            onChange={(e) => setGoldenKey(e.target.value)}
                            required
                        />
                        <p className="text-xs mt-1" style={{ color: "var(--text-secondary)" }}>
                            Токен будет зашифрован и безопасно сохранён
                        </p>
                    </div>
                    <div>
                        <label className="form-label">User-Agent</label>
                        <input
                            type="text"
                            className="input-field"
                            placeholder="Mozilla/5.0 ..."
                            value={userAgent}
                            onChange={(e) => setUserAgent(e.target.value)}
                        />
                    </div>
                    <button type="submit" className="btn-primary" disabled={saving}>
                        {saving ? "Сохранение..." : "Подключить аккаунт"}
                    </button>
                </form>
            </div>

            {/* Bot Settings */}
            {settings && (
                <div className="glass-card">
                    <h2 className="text-lg font-semibold mb-4">🤖 Настройки бота</h2>
                    <div className="space-y-5">
                        {/* Autopilot */}
                        <div className="flex items-center justify-between">
                            <div>
                                <div className="font-medium">Автопилот</div>
                                <div className="text-sm" style={{ color: "var(--text-secondary)" }}>Автоматически отвечать покупателям</div>
                            </div>
                            <input
                                type="checkbox"
                                className="toggle-switch"
                                checked={settings.autopilot_enabled}
                                onChange={(e) => setSettings({ ...settings, autopilot_enabled: e.target.checked })}
                            />
                        </div>

                        {/* Response delay */}
                        <div>
                            <label className="form-label">Задержка ответа (сек.)</label>
                            <input
                                type="number"
                                className="input-field max-w-xs"
                                min={1}
                                max={30}
                                value={settings.requests_delay_sec}
                                onChange={(e) => setSettings({ ...settings, requests_delay_sec: parseInt(e.target.value) || 4 })}
                            />
                        </div>

                        {/* Max reply len */}
                        <div>
                            <label className="form-label">Макс. длина ответа</label>
                            <input
                                type="number"
                                className="input-field max-w-xs"
                                min={100}
                                max={2000}
                                value={settings.max_reply_len}
                                onChange={(e) => setSettings({ ...settings, max_reply_len: parseInt(e.target.value) || 600 })}
                            />
                        </div>

                        {/* Tone */}
                        <div>
                            <label className="form-label">Тон общения</label>
                            <select
                                className="input-field max-w-xs"
                                value={settings.tone || "friendly"}
                                onChange={(e) => setSettings({ ...settings, tone: e.target.value })}
                            >
                                <option value="friendly">Дружелюбный</option>
                                <option value="professional">Профессиональный</option>
                                <option value="concise">Краткий</option>
                                <option value="enthusiastic">Энтузиастичный</option>
                            </select>
                        </div>

                        {/* Confidence threshold */}
                        <div>
                            <label className="form-label">Порог эскалации: {settings.confidence_threshold}</label>
                            <input
                                type="range"
                                className="w-full max-w-xs"
                                min={0.1}
                                max={1.0}
                                step={0.05}
                                value={settings.confidence_threshold}
                                onChange={(e) => setSettings({ ...settings, confidence_threshold: parseFloat(e.target.value) })}
                            />
                            <p className="text-xs" style={{ color: "var(--text-secondary)" }}>
                                Ниже — чаще эскалирует продавцу, выше — отвечает самостоятельнее
                            </p>
                        </div>

                        <button onClick={handleSaveSettings} className="btn-primary" disabled={saving}>
                            {saving ? "Сохранение..." : "Сохранить настройки"}
                        </button>
                    </div>
                </div>
            )}
        </div>
    );
}
