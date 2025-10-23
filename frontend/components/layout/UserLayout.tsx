import { ReactNode } from "react";

export default function UserLayout({ children }: { children: ReactNode }) {
  return (
    <div className="min-h-screen bg-background flex flex-col">
      <header className="p-4 shadow bg-primary text-white">User Portal</header>
      <main className="flex-1 flex flex-col items-center justify-center">
        {children}
      </main>
      <footer className="p-2 text-center text-xs text-muted-foreground">
        &copy; 2025 Live Chat
      </footer>
    </div>
  );
}
