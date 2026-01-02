"use client";

import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { ThemeProvider } from "next-themes";
import { Toaster } from "sonner";
import { useState, useEffect } from "react";
import { ClerkProvider } from "@clerk/nextjs";
import { dark } from "@clerk/themes";

export function Providers({ children }: { children: React.ReactNode }) {
  const [mounted, setMounted] = useState(false);
  const [queryClient] = useState(
    () =>
      new QueryClient({
        defaultOptions: {
          queries: {
            staleTime: 60 * 1000,
            refetchOnWindowFocus: false,
          },
        },
      })
  );

  useEffect(() => {
    setMounted(true);
  }, []);

  if (!mounted) {
    return null;
  }

  return (
    <ClerkProvider
      appearance={{
        baseTheme: dark,
        variables: {
          colorPrimary: "#8B5CF6",
          colorBackground: "#0F172A",
          colorInputBackground: "#1E293B",
          colorText: "#F1F5F9",
          borderRadius: "0.75rem",
          fontFamily: '"Inter", sans-serif',
        },
        elements: {
          formButtonPrimary: 
            "bg-gradient-to-r from-purple-600 to-pink-600 hover:from-purple-700 hover:to-pink-700 text-white shadow-lg",
          card: "backdrop-blur-xl bg-white/10 border border-white/20",
          headerTitle: "text-2xl font-bold",
          headerSubtitle: "text-gray-400",
          socialButtonsBlockButton: 
            "border border-gray-700 hover:bg-gray-800 transition-colors",
          formFieldInput: 
            "bg-gray-900/50 border-gray-700 focus:border-purple-500 transition-all",
          footerActionLink: "text-purple-400 hover:text-purple-300",
        },
      }}
    >
      <QueryClientProvider client={queryClient}>
        <ThemeProvider
          attribute="class"
          defaultTheme="light"
          enableSystem={false}
          disableTransitionOnChange
        >
          {children}
          <Toaster 
            position="bottom-right"
            richColors
            closeButton
            toastOptions={{
              style: {
                background: "var(--background)",
                color: "var(--foreground)",
                border: "1px solid var(--border)",
              },
            }}
          />
        </ThemeProvider>
      </QueryClientProvider>
    </ClerkProvider>
  );
}