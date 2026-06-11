import { ChatInterface } from "@/components/chat/ChatInterface";

export default function ChatPage() {
  return (
    <div className="h-screen flex flex-col">
      <div className="border-b px-6 py-4 flex items-center justify-between bg-background/80 backdrop-blur">
        <div className="font-semibold tracking-tight">Telecom AI Copilot</div>
        <div className="text-xs text-muted-foreground">Multi-agent • Grounded in real carrier data • Full trace in LangSmith</div>
        <a href="/onboarding" className="text-sm hover:text-primary">Restart Onboarding</a>
      </div>
      <ChatInterface />
    </div>
  );
}
