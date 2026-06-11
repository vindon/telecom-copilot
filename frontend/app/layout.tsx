import type { Metadata } from "next";
import { Inter } from "next/font/google";
import "./globals.css";
import { Toaster } from "sonner";
import { ThemeProvider } from "./theme-provider";
import Link from "next/link";

const inter = Inter({ subsets: ["latin"], variable: "--font-inter" });

export const metadata: Metadata = {
  title: "Telecom AI Copilot | Intelligent Carrier & Plan Guidance",
  description: "NerdWallet for telecom. Make confident decisions about phones, plans, carriers, and trade-ins with an AI advisor that actually understands your needs.",
  icons: {
    icon: "/favicon.ico",
  },
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en" suppressHydrationWarning>
      <body className={`${inter.variable} font-sans antialiased bg-background text-foreground`}>
        <ThemeProvider attribute="class" defaultTheme="system" enableSystem>
          <div className="min-h-screen flex flex-col">
            {/* Global top nav for all pages */}
            <header className="border-b bg-background/80 backdrop-blur z-50 sticky top-0">
              <div className="mx-auto flex max-w-7xl items-center justify-between px-6 h-16">
                <Link href="/" className="flex items-center gap-3">
                  <div className="h-8 w-8 rounded-xl bg-primary" />
                  <div className="font-semibold tracking-tight">Telecom AI Copilot</div>
                </Link>
                <nav className="flex items-center gap-6 text-sm">
                  <Link href="/onboarding" className="hover:text-primary transition">Onboarding</Link>
                  <Link href="/chat" className="hover:text-primary transition">Chat</Link>
                  <Link href="/compare" className="hover:text-primary transition">Compare</Link>
                  <Link href="/chat" className="rounded-full bg-primary px-4 py-1.5 text-primary-foreground text-xs font-medium">Talk to the AI</Link>
                </nav>
              </div>
            </header>
            <main className="flex-1">{children}</main>
          </div>
          <Toaster position="top-center" richColors closeButton />
        </ThemeProvider>
      </body>
    </html>
  );
}
