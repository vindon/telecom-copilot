"use client";

import React, { useState } from "react";
import { useRouter } from "next/navigation";
import { motion } from "framer-motion";
import { Button } from "@/components/ui/Button";
import { Card } from "@/components/ui/Card";
import { Badge } from "@/components/ui/Badge";

const PERSONAS = [
  "Family (3-6 lines)", "Senior (55+)", "Military / Veteran", "First Responder",
  "Gen Z", "Student", "Frequent International Traveler", "Gamer / Heavy Streamer",
  "Budget-Conscious", "Rural Coverage Priority"
];

const NEEDS = [
  "Unlimited data + streaming", "Strong hotspot for gaming/work", "International roaming (no daily fees)",
  "Best rural / highway coverage", "New flagship phone with trade-in", "Keep monthly under $180 total",
  "Multiple lines (family optimization)", "Simple plan — hate complexity", "Current iPhone 13/14 to trade",
  "Military or first responder discount"
];

export default function Onboarding() {
  const router = useRouter();
  const [selectedPersona, setSelectedPersona] = useState<string | null>(null);
  const [selectedNeeds, setSelectedNeeds] = useState<string[]>([]);
  const [budget, setBudget] = useState(220);
  const [lines, setLines] = useState(2);

  const toggleNeed = (need: string) => {
    setSelectedNeeds(prev =>
      prev.includes(need) ? prev.filter(n => n !== need) : [...prev, need]
    );
  };

  const startChat = () => {
    const context = {
      persona: selectedPersona,
      num_lines: lines,
      budget_monthly_max: budget,
      needs: selectedNeeds,
    };
    // Pass context via URL or localStorage for the chat page
    localStorage.setItem("onboarding_context", JSON.stringify(context));
    router.push("/chat");
  };

  return (
    <div className="min-h-screen bg-background py-10">
      <div className="mx-auto max-w-3xl px-6">
        <div className="mb-10">
          <Badge>STEP 1 OF 2</Badge>
          <h1 className="mt-3 text-5xl font-semibold tracking-tighter">Tell us about your situation</h1>
          <p className="mt-2 text-lg text-muted-foreground">The more precise you are, the better the agent team can personalize.</p>
        </div>

        {/* Persona */}
        <Card className="mb-8 p-8">
          <div className="font-medium mb-3 text-sm tracking-widest text-muted-foreground">WHO ARE YOU?</div>
          <div className="grid grid-cols-2 sm:grid-cols-3 gap-2">
            {PERSONAS.map((p) => (
              <button
                key={p}
                onClick={() => setSelectedPersona(p)}
                className={`rounded-xl border px-4 py-3 text-left text-sm transition-all ${selectedPersona === p ? "border-primary bg-primary/5 font-medium" : "hover:border-border"}`}
              >
                {p}
              </button>
            ))}
          </div>
        </Card>

        {/* Lines + Budget */}
        <Card className="mb-8 p-8">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
            <div>
              <div className="font-medium mb-3 text-sm tracking-widest text-muted-foreground">NUMBER OF LINES</div>
              <input
                type="range"
                min={1}
                max={8}
                value={lines}
                onChange={(e) => setLines(parseInt(e.target.value))}
                className="w-full accent-primary"
              />
              <div className="mt-1 text-3xl font-semibold tabular-nums">{lines} lines</div>
            </div>
            <div>
              <div className="font-medium mb-3 text-sm tracking-widest text-muted-foreground">MAX MONTHLY BUDGET (ALL-IN)</div>
              <input
                type="range"
                min={40}
                max={350}
                step={5}
                value={budget}
                onChange={(e) => setBudget(parseInt(e.target.value))}
                className="w-full accent-primary"
              />
              <div className="mt-1 text-3xl font-semibold tabular-nums">${budget}/mo</div>
            </div>
          </div>
        </Card>

        {/* Needs */}
        <Card className="mb-8 p-8">
          <div className="font-medium mb-3 text-sm tracking-widest text-muted-foreground">WHAT MATTERS MOST RIGHT NOW?</div>
          <div className="flex flex-wrap gap-2">
            {NEEDS.map((need) => (
              <button
                key={need}
                onClick={() => toggleNeed(need)}
                className={`rounded-full border px-4 py-1.5 text-sm transition-all ${selectedNeeds.includes(need) ? "bg-primary text-primary-foreground border-primary" : "hover:bg-muted"}`}
              >
                {need}
              </button>
            ))}
          </div>
        </Card>

        <div className="flex justify-end">
          <Button size="lg" onClick={startChat} disabled={!selectedPersona}>
            Continue to the AI Copilot <span className="ml-2">→</span>
          </Button>
        </div>
      </div>
    </div>
  );
}
