"use client";

import Link from "next/link";
import { motion } from "framer-motion";
import { ArrowRight, Shield, Users, Zap } from "lucide-react";
import { Button } from "@/components/ui/Button";

export default function LandingPage() {
  return (
    <div className="min-h-screen bg-background">
      {/* Nav */}
      <nav className="border-b">
        <div className="mx-auto flex max-w-7xl items-center justify-between px-6 py-5">
          <div className="flex items-center gap-3">
            <div className="h-9 w-9 rounded-xl bg-primary" />
            <div>
              <div className="font-semibold tracking-tight text-xl">Telecom AI Copilot</div>
              <div className="text-[10px] text-muted-foreground -mt-1">FORTUNE 100 GRADE</div>
            </div>
          </div>
          <div className="flex items-center gap-4 text-sm">
            <Link href="/chat" className="hover:text-primary transition">Open Chat</Link>
            <Link href="/onboarding" className="hover:text-primary transition">Start Onboarding</Link>
            <Link href="/compare">
              <Button size="sm" variant="outline">Compare Plans</Button>
            </Link>
          </div>
        </div>
      </nav>

      {/* Hero */}
      <div className="mx-auto max-w-5xl px-6 pt-20 pb-16 text-center">
        <div className="inline-flex items-center gap-2 rounded-full border px-4 py-1 text-xs tracking-[1.5px] text-muted-foreground mb-6">
          NOT A SUPPORT BOT — A STRATEGIC DECISION ADVISOR
        </div>

        <h1 className="text-7xl font-semibold tracking-tighter leading-none">
          Make the right telecom<br />decision. Every time.
        </h1>
        <p className="mx-auto mt-6 max-w-2xl text-xl text-muted-foreground">
          Like NerdWallet for plans, Kayak for carriers, and a world-class shopping assistant — 
          all in one grounded AI system that never fabricates pricing or promotions.
        </p>

        <div className="mt-10 flex justify-center gap-4">
          <Link href="/onboarding">
            <Button size="lg" className="h-14 px-9 text-base">
              Start your recommendation <ArrowRight className="ml-2 h-5 w-5" />
            </Button>
          </Link>
          <Link href="/chat">
            <Button size="lg" variant="outline" className="h-14 px-9 text-base">
              Talk to the Copilot
            </Button>
          </Link>
        </div>

        <div className="mt-8 text-xs text-muted-foreground">
          Grounded in Verizon • T-Mobile • AT&T data • Multi-agent reasoning • Full observability
        </div>
      </div>

      {/* Trust / Personas */}
      <div className="border-y bg-muted/30 py-12">
        <div className="mx-auto grid max-w-6xl grid-cols-2 md:grid-cols-4 gap-8 px-6 text-center text-sm">
          {["Families", "Seniors 55+", "Military & First Responders", "Gen Z & Gamers", "Frequent Travelers", "Students & Budget", "Heavy Streamers", "Rural Users"].map((p, i) => (
            <div key={i} className="font-medium text-muted-foreground">{p}</div>
          ))}
        </div>
      </div>

      {/* Value props */}
      <div className="mx-auto max-w-6xl px-6 py-20 grid md:grid-cols-3 gap-8">
        {[
          { icon: Shield, title: "Grounded & Honest", desc: "Every recommendation cites real retrieved data. Never fabricates prices or promos." },
          { icon: Users, title: "Understands Real Life", desc: "Family optimization, trade-ins, eligibility programs, rural coverage, international needs — all modeled." },
          { icon: Zap, title: "Multi-Agent Reasoning", desc: "17 specialized agents (Intent, Retrieval, Cost Optimization, Eligibility, Safety, etc.) collaborate deterministically." },
        ].map((v, i) => (
          <div key={i} className="rounded-3xl border p-8">
            <v.icon className="h-9 w-9 text-primary mb-6" />
            <div className="text-2xl font-semibold tracking-tight mb-3">{v.title}</div>
            <p className="text-muted-foreground leading-relaxed">{v.desc}</p>
          </div>
        ))}
      </div>

      <footer className="border-t py-12 text-center text-xs text-muted-foreground">
        Sample data for demonstration. Always verify final offers directly with carriers. Built as a reference enterprise-grade multi-agent platform.
      </footer>
    </div>
  );
}
