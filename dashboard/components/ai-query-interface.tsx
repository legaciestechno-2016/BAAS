"use client";

import { useState } from "react";
import { motion, AnimatePresence } from "framer-motion";
import {
  Sparkles,
  Send,
  Database,
  Code,
  FileText,
  Download,
  Copy,
  Check,
  Brain,
  MessageSquare,
  ChevronDown
} from "lucide-react";
import { useApiClient } from "@/lib/api-client";
import { toast } from "sonner";

interface QueryResult {
  query: string;
  sql: string;
  explanation: string;
  results: any[];
}

export function AIQueryInterface({ databaseId }: { databaseId?: string }) {
  const api = useApiClient();
  const [query, setQuery] = useState("");
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<QueryResult | null>(null);
  const [showSQL, setShowSQL] = useState(false);
  const [copied, setCopied] = useState(false);
  
  // Sample queries for inspiration
  const sampleQueries = [
    "Show me all users who signed up last week",
    "What's our total revenue this month?",
    "Find customers who haven't made a purchase in 30 days",
    "Which products are low in stock?",
    "Show me the top 10 best selling products",
    "How many orders were placed today?"
  ];

  const handleQuery = async () => {
    if (!query.trim()) {
      toast.error("Please enter a query");
      return;
    }

    setLoading(true);
    try {
      const response = await fetch(`${process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'}/api/v1/query`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ query, database_id: databaseId }),
      });

      const data = await response.json();
      setResult(data);
      toast.success("Query executed successfully!");
    } catch (error) {
      toast.error("Failed to execute query");
      console.error(error);
    } finally {
      setLoading(false);
    }
  };

  const copySQL = () => {
    if (result?.sql) {
      navigator.clipboard.writeText(result.sql);
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
      toast.success("SQL copied to clipboard!");
    }
  };

  const exportResults = () => {
    if (result?.results) {
      const csv = convertToCSV(result.results);
      const blob = new Blob([csv], { type: 'text/csv' });
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = 'query-results.csv';
      a.click();
      toast.success("Results exported!");
    }
  };

  const convertToCSV = (data: any[]) => {
    if (data.length === 0) return '';
    const headers = Object.keys(data[0]);
    const rows = data.map(row => headers.map(h => row[h]).join(','));
    return [headers.join(','), ...rows].join('\n');
  };

  return (
    <div className="w-full max-w-6xl mx-auto p-6">
      {/* Header */}
      <div className="mb-8">
        <div className="flex items-center space-x-3 mb-4">
          <div className="p-2 bg-purple-100 dark:bg-purple-900/30 rounded-xl">
            <Brain className="w-6 h-6 text-purple-600 dark:text-purple-400" />
          </div>
          <div>
            <h2 className="text-2xl font-bold">AI Query Assistant</h2>
            <p className="text-gray-600 dark:text-gray-400">
              Ask questions about your data in plain English
            </p>
          </div>
        </div>
      </div>

      {/* Query Input */}
      <div className="glass glass-border rounded-2xl p-6 mb-6">
        <div className="flex items-start space-x-4">
          <MessageSquare className="w-5 h-5 text-gray-400 mt-3" />
          <div className="flex-1">
            <textarea
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder="Ask anything about your data... e.g., 'Show me all customers from Dubai who spent over $1000'"
              className="w-full p-3 bg-transparent border-0 focus:ring-0 resize-none text-lg placeholder-gray-400"
              rows={3}
              onKeyDown={(e) => {
                if (e.key === 'Enter' && !e.shiftKey) {
                  e.preventDefault();
                  handleQuery();
                }
              }}
            />
          </div>
          <button
            onClick={handleQuery}
            disabled={loading || !query.trim()}
            className="p-3 bg-gradient-to-r from-purple-600 to-pink-600 text-white rounded-xl hover:shadow-lg transition-all disabled:opacity-50"
          >
            {loading ? (
              <div className="w-5 h-5 border-2 border-white border-t-transparent rounded-full animate-spin" />
            ) : (
              <Send className="w-5 h-5" />
            )}
          </button>
        </div>

        {/* Sample Queries */}
        <div className="mt-4 pt-4 border-t border-gray-200 dark:border-gray-800">
          <p className="text-sm text-gray-500 mb-2">Try asking:</p>
          <div className="flex flex-wrap gap-2">
            {sampleQueries.map((sample, i) => (
              <button
                key={i}
                onClick={() => setQuery(sample)}
                className="px-3 py-1 text-sm bg-gray-100 dark:bg-gray-800 rounded-lg hover:bg-gray-200 dark:hover:bg-gray-700 transition-colors"
              >
                {sample}
              </button>
            ))}
          </div>
        </div>
      </div>

      {/* Results */}
      <AnimatePresence>
        {result && (
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -20 }}
            className="space-y-6"
          >
            {/* Explanation */}
            <div className="glass glass-border rounded-2xl p-6">
              <div className="flex items-start space-x-3 mb-4">
                <Sparkles className="w-5 h-5 text-purple-600 dark:text-purple-400 mt-1" />
                <div>
                  <h3 className="font-semibold mb-2">AI Explanation</h3>
                  <p className="text-gray-600 dark:text-gray-400">
                    {result.explanation}
                  </p>
                </div>
              </div>
            </div>

            {/* SQL Query */}
            <div className="glass glass-border rounded-2xl overflow-hidden">
              <button
                onClick={() => setShowSQL(!showSQL)}
                className="w-full px-6 py-4 flex items-center justify-between hover:bg-gray-50 dark:hover:bg-gray-800/50 transition-colors"
              >
                <div className="flex items-center space-x-3">
                  <Code className="w-5 h-5 text-gray-400" />
                  <span className="font-medium">Generated SQL Query</span>
                </div>
                <ChevronDown className={`w-5 h-5 text-gray-400 transition-transform ${showSQL ? 'rotate-180' : ''}`} />
              </button>
              
              <AnimatePresence>
                {showSQL && (
                  <motion.div
                    initial={{ height: 0 }}
                    animate={{ height: "auto" }}
                    exit={{ height: 0 }}
                    className="overflow-hidden"
                  >
                    <div className="px-6 pb-6">
                      <div className="relative">
                        <pre className="p-4 bg-gray-900 text-green-400 rounded-xl overflow-x-auto">
                          <code>{result.sql}</code>
                        </pre>
                        <button
                          onClick={copySQL}
                          className="absolute top-2 right-2 p-2 bg-gray-800 hover:bg-gray-700 rounded-lg transition-colors"
                        >
                          {copied ? (
                            <Check className="w-4 h-4 text-green-400" />
                          ) : (
                            <Copy className="w-4 h-4 text-gray-400" />
                          )}
                        </button>
                      </div>
                    </div>
                  </motion.div>
                )}
              </AnimatePresence>
            </div>

            {/* Data Results */}
            {result.results && result.results.length > 0 && (
              <div className="glass glass-border rounded-2xl p-6">
                <div className="flex items-center justify-between mb-4">
                  <div className="flex items-center space-x-3">
                    <Database className="w-5 h-5 text-gray-400" />
                    <h3 className="font-semibold">
                      Results ({result.results.length} rows)
                    </h3>
                  </div>
                  <button
                    onClick={exportResults}
                    className="flex items-center space-x-2 px-3 py-1.5 text-sm bg-gray-100 dark:bg-gray-800 rounded-lg hover:bg-gray-200 dark:hover:bg-gray-700 transition-colors"
                  >
                    <Download className="w-4 h-4" />
                    <span>Export CSV</span>
                  </button>
                </div>

                <div className="overflow-x-auto">
                  <table className="w-full">
                    <thead>
                      <tr className="border-b border-gray-200 dark:border-gray-800">
                        {Object.keys(result.results[0]).map((key) => (
                          <th key={key} className="px-4 py-3 text-left text-sm font-medium text-gray-700 dark:text-gray-300">
                            {key}
                          </th>
                        ))}
                      </tr>
                    </thead>
                    <tbody>
                      {result.results.slice(0, 10).map((row, i) => (
                        <tr key={i} className="border-b border-gray-100 dark:border-gray-800/50">
                          {Object.values(row).map((value: any, j) => (
                            <td key={j} className="px-4 py-3 text-sm">
                              {typeof value === 'object' ? JSON.stringify(value) : String(value)}
                            </td>
                          ))}
                        </tr>
                      ))}
                    </tbody>
                  </table>
                  {result.results.length > 10 && (
                    <div className="mt-4 text-center text-sm text-gray-500">
                      Showing first 10 of {result.results.length} results
                    </div>
                  )}
                </div>
              </div>
            )}
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
}