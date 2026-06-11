"use client";

import React, { useState, useRef, useEffect } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { Send, Loader2, User, Bot } from "lucide-react";
import { Button } from "../ui/Button";
import { RecommendationCard } from "./RecommendationCard";
import { streamChat, ChatResponse, Recommendation } from "@/lib/api";
import { cn } from "@/lib/utils";

interface Message {
  id: string;
  role: "user" | "assistant";
  content: string;
  recommendations?: Recommendation[];
  comparison?: any;
}

export function ChatInterface({ initialPersona }: { initialPersona?: string }) {
  const [messages, setMessages] = useState<Message[]>([
    {
      id: "welcome",
      role: "assistant",
      content:
        "Hi, I'm your Telecom AI Copilot. Tell me your situation (e.g. 'family of 4, trading 2 iPhone 14s, ~$200/mo, heavy streaming') and I'll give proactive recommendations with effective monthly costs after credits, sources, and dates right away.",
    },
  ]);
  const [input, setInput] = useState("");
  const [isStreaming, setIsStreaming] = useState(false);
  const [sessionId, setSessionId] = useState<string | undefined>();
  const scrollRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    scrollRef.current?.scrollTo({ top: scrollRef.current.scrollHeight, behavior: "smooth" });
  }, [messages]);

  const sendMessage = async () => {
    if (!input.trim() || isStreaming) return;

    const userMessage: Message = {
      id: crypto.randomUUID(),
      role: "user",
      content: input.trim(),
    };

    setMessages((prev) => [...prev, userMessage]);
    const currentInput = input.trim();
    setInput("");
    setIsStreaming(true);

    let assistantText = "";
    let finalRecs: Recommendation[] = [];
    let finalComparison: any = null;
    let finalSession = sessionId;

    try {
      for await (const chunk of streamChat(currentInput, sessionId)) {
        if (chunk.type === "token" && chunk.content) {
          assistantText += chunk.content;
          // live update last assistant message
          setMessages((prev) => {
            const last = prev[prev.length - 1];
            if (last?.role === "assistant" && last.id.startsWith("stream")) {
              return [...prev.slice(0, -1), { ...last, content: assistantText }];
            }
            return [
              ...prev,
              { id: "stream-" + Date.now(), role: "assistant", content: assistantText },
            ];
          });
        }
        if (chunk.type === "final") {
          const finalPayload = chunk.payload || chunk;
          assistantText = finalPayload.message || assistantText;
          finalRecs = finalPayload.recommendations || [];
          finalComparison = finalPayload.comparison;
          finalSession = finalPayload.session_id;
          setSessionId(finalSession);
        }
      }

      // Finalize the assistant message with rich content
      setMessages((prev) => {
        const filtered = prev.filter((m) => !m.id.startsWith("stream"));
        return [
          ...filtered,
          {
            id: crypto.randomUUID(),
            role: "assistant",
            content: assistantText,
            recommendations: finalRecs,
            comparison: finalComparison,
          },
        ];
      });
    } catch (e) {
      setMessages((prev) => [
        ...prev,
        {
          id: crypto.randomUUID(),
          role: "assistant",
          content: "I'm having trouble reaching the recommendation engine right now. Please try again in a moment.",
        },
      ]);
    } finally {
      setIsStreaming(false);
    }
  };

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      sendMessage();
    }
  };

  return (
    <div className="flex h-[calc(100vh-4rem)] flex-col">
      {/* Messages */}
      <div ref={scrollRef} className="flex-1 overflow-y-auto px-4 py-8 space-y-6">
        <AnimatePresence>
          {messages.map((msg, index) => (
            <div key={msg.id} className={cn("flex gap-3", msg.role === "user" && "justify-end")}>
              {msg.role === "assistant" && (
                <div className="mt-1 flex h-8 w-8 shrink-0 items-center justify-center rounded-full bg-primary/10 text-primary">
                  <Bot size={18} />
                </div>
              )}
              <div className={cn("max-w-[82%]", msg.role === "user" && "max-w-[70%]")}>
                <div
                  className={cn(
                    "message-bubble",
                    msg.role === "user" ? "message-user" : "message-assistant"
                  )}
                >
                  {msg.content}
                </div>

                {/* Rich recommendations */}
                {msg.recommendations && msg.recommendations.length > 0 && (
                  <div className="mt-4 grid gap-3">
                    {msg.recommendations.map((rec) => (
                      <RecommendationCard
                        key={rec.id}
                        rec={rec}
                        onCompare={(id) => {
                          // In real app: navigate to /compare with state or query
                          window.location.href = `/compare?plans=${id}`;
                        }}
                        onSelect={() => {
                          window.location.href = `/recommendations/${rec.id}`;
                        }}
                      />
                    ))}
                  </div>
                )}
              </div>
              {msg.role === "user" && (
                <div className="mt-1 flex h-8 w-8 shrink-0 items-center justify-center rounded-full bg-primary text-primary-foreground">
                  <User size={16} />
                </div>
              )}
            </div>
          ))}
        </AnimatePresence>

        {isStreaming && (
          <div className="flex items-center gap-2 pl-11 text-sm text-muted-foreground">
            <Loader2 className="h-4 w-4 animate-spin" /> Thinking through options with the agent team...
          </div>
        )}
      </div>

      {/* Composer */}
      <div className="border-t bg-background/95 backdrop-blur p-4">
        <div className="mx-auto flex max-w-3xl items-end gap-2">
          <textarea
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={handleKeyDown}
            placeholder="Tell me about your situation (number of lines, phones, budget, travel, etc.)"
            className="min-h-[56px] max-h-40 flex-1 resize-y rounded-2xl border bg-background px-5 py-3.5 text-[15px] focus:outline-none focus:ring-2 focus:ring-primary"
            disabled={isStreaming}
          />
          <Button
            size="lg"
            onClick={sendMessage}
            disabled={!input.trim() || isStreaming}
            className="h-14 w-14 shrink-0 rounded-2xl"
          >
            {isStreaming ? <Loader2 className="h-5 w-5 animate-spin" /> : <Send className="h-5 w-5" />}
          </Button>
        </div>
        <p className="mx-auto mt-2 max-w-3xl text-center text-[10px] text-muted-foreground">
          Responses are grounded in current sample carrier data. Always verify final pricing and eligibility directly with the carrier.
        </p>
      </div>
    </div>
  );
}
