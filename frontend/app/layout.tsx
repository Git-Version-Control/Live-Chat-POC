"use client";
import React from "react";
import "./globals.css";
import { GlobalConfigProvider } from "@/context/GlobalConfig";
import { UserProvider } from "@/context/User";
import Header from "@/components/header/Header";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import ProtectedRoute from "@/components/auth/ProtectedRoute";

const PROTECTED_ROUTES = ["/user", "/agent", "/admin"];

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  const queryClient = new QueryClient({
    defaultOptions: {
      queries: {
        refetchOnWindowFocus: false,
        retry: false,
      },
    },
  });

  return (
    <html lang="en">
      <body className={` antialiased`}>
        <QueryClientProvider client={queryClient}>
          <GlobalConfigProvider>
            <UserProvider>
              <Header />
              <ProtectedRoute routes={PROTECTED_ROUTES}>
                {children}
              </ProtectedRoute>
            </UserProvider>
          </GlobalConfigProvider>
        </QueryClientProvider>
      </body>
    </html>
  );
}
