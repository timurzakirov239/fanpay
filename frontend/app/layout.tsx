import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
    title: "FunPay AI Seller",
    description: "AI-powered seller assistant for FunPay — 24/7 automated responses",
};

export default function RootLayout({
    children,
}: {
    children: React.ReactNode;
}) {
    return (
        <html lang="ru" className="dark">
            <body>{children}</body>
        </html>
    );
}
