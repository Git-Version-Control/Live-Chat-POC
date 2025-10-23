import { ReactNode } from "react";

export default function AgentLayout({ children }: { children: ReactNode }) {
  return (
    <div className="min-h-screen bg-background flex flex-col">
      <header className="p-4 shadow bg-secondary text-primary">
        Agent Dashboard
      </header>
      <main className="flex-1 flex flex-col items-center justify-center">
        {children}
      </main>
      <footer className="p-2 text-center text-xs text-muted-foreground">
        &copy; 2025 Live Chat
      </footer>
    </div>
  );
}
