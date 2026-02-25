/**
 * API client — communicates with backend via proxy.
 * JWT token is stored in httpOnly cookie (set by backend).
 */

const API_BASE = "/api";

interface FetchOptions extends RequestInit {
    json?: unknown;
}

async function apiFetch<T = unknown>(
    endpoint: string,
    options: FetchOptions = {}
): Promise<T> {
    const { json, ...rest } = options;

    const headers: HeadersInit = {
        ...(rest.headers || {}),
    };

    if (json) {
        (headers as Record<string, string>)["Content-Type"] = "application/json";
    }

    const res = await fetch(`${API_BASE}${endpoint}`, {
        ...rest,
        headers,
        credentials: "include",
        body: json ? JSON.stringify(json) : rest.body,
    });

    if (!res.ok) {
        const errorData = await res.json().catch(() => ({ detail: res.statusText }));
        throw new ApiError(res.status, errorData.detail || "Unknown error");
    }

    if (res.status === 204) return undefined as T;
    return res.json();
}

export class ApiError extends Error {
    constructor(public status: number, message: string) {
        super(message);
        this.name = "ApiError";
    }
}

// ── Auth ────────────────────────────────────────────────

export const authApi = {
    register: (email: string, password: string) =>
        apiFetch("/auth/register", { method: "POST", json: { email, password } }),

    login: (email: string, password: string) =>
        apiFetch("/auth/login", { method: "POST", json: { email, password } }),

    logout: () => apiFetch("/auth/logout", { method: "POST" }),

    me: () => apiFetch<{ id: string; email: string; role: string; created_at: string }>("/auth/me"),
};

// ── FunPay Account ──────────────────────────────────────

export const funpayApi = {
    getAccount: () => apiFetch("/funpay/account"),
    createAccount: (golden_key: string, user_agent: string) =>
        apiFetch("/funpay/account", { method: "POST", json: { golden_key, user_agent } }),
    testConnection: () => apiFetch("/funpay/test-connection", { method: "POST" }),
};

// ── Settings ────────────────────────────────────────────

export interface Settings {
    autopilot_enabled: boolean;
    requests_delay_sec: number;
    max_reply_len: number;
    tone: string | null;
    forbidden_patterns: Record<string, string> | null;
    confidence_threshold: number;
}

export const settingsApi = {
    get: () => apiFetch<Settings>("/settings"),
    update: (data: Partial<Settings>) => apiFetch<Settings>("/settings", { method: "PUT", json: data }),
};

// ── Dialogs ─────────────────────────────────────────────

export interface ChatSummary {
    id: string;
    funpay_chat_id: string;
    counterparty_name: string | null;
    looking_text: string | null;
    last_message_at: string | null;
    message_count: number;
}

export interface MessageData {
    id: string;
    direction: "inbound" | "outbound";
    author_id: string;
    text: string;
    created_at: string;
    meta: Record<string, unknown> | null;
}

export const dialogsApi = {
    list: () => apiFetch<ChatSummary[]>("/dialogs"),
    messages: (chatId: string) => apiFetch<MessageData[]>(`/dialogs/${chatId}`),
    send: (chatId: string, text: string) =>
        apiFetch(`/dialogs/${chatId}/send`, { method: "POST", json: { text } }),
};

// ── Notifications ───────────────────────────────────────

export interface NotificationData {
    id: string;
    type: string;
    title: string;
    body: string;
    chat_id: string | null;
    is_read: boolean;
    created_at: string;
}

export const notificationsApi = {
    list: () => apiFetch<NotificationData[]>("/notifications"),
    markRead: (id: string) => apiFetch(`/notifications/${id}/read`, { method: "PUT" }),
    unreadCount: () => apiFetch<{ unread_count: number }>("/notifications/unread-count"),
};

// ── Analytics ───────────────────────────────────────────

export interface AnalyticsOverview {
    messages_inbound_24h: number;
    messages_inbound_7d: number;
    messages_outbound_24h: number;
    messages_outbound_7d: number;
    avg_reply_latency_ms: number | null;
    escalation_count_24h: number;
}

export const analyticsApi = {
    overview: () => apiFetch<AnalyticsOverview>("/analytics/overview"),
};

// ── Worker ──────────────────────────────────────────────

export const workerApi = {
    status: () => apiFetch("/worker/status"),
};

// ── Admin ───────────────────────────────────────────────

export const adminApi = {
    users: () => apiFetch("/admin/users"),
    userDialogs: (userId: string) => apiFetch(`/admin/users/${userId}/dialogs`),
    stats: () => apiFetch("/admin/stats"),
};
