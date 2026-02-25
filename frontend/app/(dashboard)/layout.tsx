"use client";

import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import { authApi, notificationsApi, ApiError } from "@/lib/api";

const NAV_ITEMS = [
    { href: "/dashboard", icon: "📊", label: "Дашборд" },
    { href: "/dialogs", icon: "💬", label: "Диалоги" },
    { href: "/settings", icon: "⚙️", label: "Настройки" },
    { href: "/notifications", icon: "🔔", label: "Уведомления" },
    { href: "/analytics", icon: "📈", label: "Аналитика" },
    { href: "/worker", icon: "🤖", label: "Воркер" },
];

const ADMIN_NAV = [
    { href: "/admin/users", icon: "👥", label: "Пользователи" },
    { href: "/admin/stats", icon: "🏢", label: "Статистика" },
];

export default function DashboardLayout({ children }: { children: React.ReactNode }) {
    const pathname = usePathname();
    const router = useRouter();
    const [user, setUser] = useState<{ email: string; role: string } | null>(null);
    const [unread, setUnread] = useState(0);

    useEffect(() => {
        authApi.me().then(setUser).catch(() => router.replace("/login"));
        notificationsApi.unreadCount().then((r) => setUnread(r.unread_count)).catch(() => { });
    }, [router]);

    const handleLogout = async () => {
        await authApi.logout();
        router.replace("/login");
    };

    return (
        <div className="flex">
            {/* Sidebar */}
            <aside className="sidebar">
                {/* Brand */}
                <div className="flex items-center gap-3 px-2 mb-6">
                    <div className="w-9 h-9 rounded-xl bg-gradient-to-br from-blue-500 to-purple-600 flex items-center justify-center text-lg">
                        🤖
                    </div>
                    <div>
                        <div className="text-sm font-bold">FunPay AI</div>
                        <div className="text-xs" style={{ color: "var(--text-secondary)" }}>Seller Panel</div>
                    </div>
                </div>

                {/* Nav */}
                <nav className="flex-1 space-y-1">
                    {NAV_ITEMS.map((item) => (
                        <Link
                            key={item.href}
                            href={item.href}
                            className={`sidebar-link ${pathname === item.href ? "active" : ""}`}
                        >
                            <span>{item.icon}</span>
                            <span>{item.label}</span>
                            {item.href === "/notifications" && unread > 0 && (
                                <span className="ml-auto badge badge-danger">{unread}</span>
                            )}
                        </Link>
                    ))}

                    {user?.role === "superadmin" && (
                        <>
                            <div className="my-3 border-t" style={{ borderColor: "var(--border)" }} />
                            <div className="px-3 mb-1 text-xs font-semibold uppercase" style={{ color: "var(--text-secondary)" }}>
                                Админ
                            </div>
                            {ADMIN_NAV.map((item) => (
                                <Link
                                    key={item.href}
                                    href={item.href}
                                    className={`sidebar-link ${pathname === item.href ? "active" : ""}`}
                                >
                                    <span>{item.icon}</span>
                                    <span>{item.label}</span>
                                </Link>
                            ))}
                        </>
                    )}
                </nav>

                {/* User */}
                <div className="mt-auto pt-4 border-t" style={{ borderColor: "rgba(71, 85, 105, 0.3)" }}>
                    <div className="flex items-center gap-3 px-2">
                        <div className="w-8 h-8 rounded-full bg-gradient-to-br from-blue-400 to-purple-500 flex items-center justify-center text-sm font-bold">
                            {user?.email?.[0]?.toUpperCase() || "?"}
                        </div>
                        <div className="flex-1 min-w-0">
                            <div className="text-sm font-medium truncate">{user?.email || "..."}</div>
                            <div className="text-xs" style={{ color: "var(--text-secondary)" }}>
                                {user?.role === "superadmin" ? "Администратор" : "Продавец"}
                            </div>
                        </div>
                        <button
                            onClick={handleLogout}
                            className="text-sm p-1 rounded-lg hover:bg-red-500/10 transition-colors"
                            title="Выйти"
                        >
                            🚪
                        </button>
                    </div>
                </div>
            </aside>

            {/* Main Content */}
            <main className="main-content fade-in">{children}</main>
        </div>
    );
}
