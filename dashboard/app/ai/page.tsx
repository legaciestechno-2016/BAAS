"use client";

import { useState, useEffect } from "react";
import { AIQueryInterface } from "@/components/ai-query-interface";
import { motion } from "framer-motion";
import { 
  Brain, 
  Sparkles, 
  Zap, 
  Database,
  Moon,
  Sun,
  Code2,
  BarChart3,
  Layers,
  CreditCard
} from "lucide-react";
import { useTheme } from "next-themes";
import { UserButton } from "@/components/user-button";
import { toast } from "sonner";

export default function AIPage() {
  const [mounted, setMounted] = useState(false);
  const { theme, setTheme } = useTheme();

  useEffect(() => {
    setMounted(true);
  }, []);

  if (!mounted) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-gray-50 via-white to-purple-50/20 flex items-center justify-center">
        <div className="text-center">
          <div className="w-12 h-12 mx-auto mb-4 border-4 border-purple-600 border-t-transparent rounded-full animate-spin" />
          <p className="text-gray-600">Loading AI Studio...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-gray-50 via-white to-purple-50/20 dark:from-gray-950 dark:via-gray-900 dark:to-purple-950/10">
      {/* Premium Navigation */}
      <nav className="fixed top-0 left-0 right-0 z-40 glass glass-border">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex items-center justify-between h-16">
            <div className="flex items-center space-x-8">
              <div className="flex items-center space-x-2">
                <div className="w-8 h-8 bg-gradient-to-br from-purple-600 to-pink-600 rounded-xl flex items-center justify-center">
                  <Layers className="w-5 h-5 text-white" />
                </div>
                <span className="font-semibold text-lg">LyntX</span>
              </div>
              
              <div className="hidden md:flex space-x-1">
                {[
                  { icon: Database, label: "Databases", href: "/" },
                  { icon: Brain, label: "AI Studio", active: true, href: "/ai" },
                  { icon: CreditCard, label: "Billing", href: "/billing" },
                  { icon: Code2, label: "API", external: true },
                  { icon: BarChart3, label: "Analytics" },
                ].map((item) => (
                  <button
                    key={item.label}
                    onClick={() => {
                      if (item.external) {
                        window.open("https://lyntx-api-1076381664461.asia-south1.run.app/docs", "_blank");
                      } else if (item.href) {
                        window.location.href = item.href;
                      } else if (!item.active) {
                        toast.info(`${item.label} coming soon!`);
                      }
                    }}
                    className={`px-4 py-2 rounded-xl text-sm font-medium transition-all ${
                      item.active
                        ? "bg-purple-100 dark:bg-purple-900/30 text-purple-700 dark:text-purple-300"
                        : "hover:bg-gray-100 dark:hover:bg-gray-800 text-gray-600 dark:text-gray-400"
                    }`}
                  >
                    <item.icon className="w-4 h-4 inline-block mr-2" />
                    {item.label}
                  </button>
                ))}
              </div>
            </div>

            <div className="flex items-center space-x-4">
              <button
                onClick={() => setTheme(theme === "dark" ? "light" : "dark")}
                className="p-2 rounded-lg hover:bg-gray-100 dark:hover:bg-gray-800 transition-colors"
              >
                {theme === "dark" ? (
                  <Sun className="w-5 h-5 text-gray-600 dark:text-gray-400" />
                ) : (
                  <Moon className="w-5 h-5 text-gray-600 dark:text-gray-400" />
                )}
              </button>
              <UserButton />
            </div>
          </div>
        </div>
      </nav>

      <div className="container mx-auto px-4 pt-24 pb-8">
        {/* Hero Section */}
        <motion.div 
          initial={{ opacity: 0, y: -20 }}
          animate={{ opacity: 1, y: 0 }}
          className="text-center mb-12"
        >
          <div className="flex items-center justify-center mb-6">
            <div className="relative">
              <div className="absolute inset-0 animate-pulse bg-gradient-to-r from-purple-400 to-pink-400 rounded-full blur-2xl opacity-30" />
              <div className="relative p-4 bg-gradient-to-br from-purple-100 to-pink-100 dark:from-purple-900/30 dark:to-pink-900/30 rounded-2xl">
                <Brain className="w-12 h-12 text-purple-600 dark:text-purple-400" />
              </div>
            </div>
          </div>
          
          <h1 className="text-4xl font-bold mb-4 bg-gradient-to-r from-purple-600 to-pink-600 bg-clip-text text-transparent">
            AI Database Assistant
          </h1>
          <p className="text-xl text-gray-600 dark:text-gray-400 max-w-2xl mx-auto">
            The only backend that thinks. Query your database in plain English.
          </p>
        </motion.div>

        {/* Features Grid */}
        <motion.div 
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ delay: 0.2 }}
          className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-12 max-w-4xl mx-auto"
        >
          <div className="glass glass-border rounded-2xl p-6 text-center">
            <Sparkles className="w-8 h-8 text-purple-500 mx-auto mb-3" />
            <h3 className="font-semibold mb-2">Natural Language</h3>
            <p className="text-sm text-gray-600 dark:text-gray-400">
              Ask questions in plain English, get SQL automatically
            </p>
          </div>
          
          <div className="glass glass-border rounded-2xl p-6 text-center">
            <Zap className="w-8 h-8 text-yellow-500 mx-auto mb-3" />
            <h3 className="font-semibold mb-2">Instant Results</h3>
            <p className="text-sm text-gray-600 dark:text-gray-400">
              Execute complex queries in milliseconds
            </p>
          </div>
          
          <div className="glass glass-border rounded-2xl p-6 text-center">
            <Database className="w-8 h-8 text-blue-500 mx-auto mb-3" />
            <h3 className="font-semibold mb-2">Smart Analysis</h3>
            <p className="text-sm text-gray-600 dark:text-gray-400">
              AI explains what your data means
            </p>
          </div>
        </motion.div>

        {/* AI Query Interface */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.4 }}
        >
          <AIQueryInterface />
        </motion.div>
      </div>
    </div>
  );
}