"use client";

import { useState } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { X, Database, Globe, Shield, Sparkles } from "lucide-react";
import { useApiClient, CreateDatabaseRequest } from "@/lib/api-client";
import { toast } from "sonner";

interface CreateDatabaseModalProps {
  isOpen: boolean;
  onClose: () => void;
  onSuccess: () => void;
}

export function CreateDatabaseModal({ isOpen, onClose, onSuccess }: CreateDatabaseModalProps) {
  const api = useApiClient();
  const [formData, setFormData] = useState<CreateDatabaseRequest>({
    name: "",
    region: "asia-south1",
    tier: "free",
  });
  const [isCreating, setIsCreating] = useState(false);

  const regions = [
    { value: "asia-south1", label: "Mumbai", flag: "🇮🇳" },
    { value: "asia-south1", label: "Dubai", flag: "🇦🇪" },
    { value: "asia-south1", label: "Singapore", flag: "🇸🇬" },
  ];

  const tiers = [
    {
      value: "free",
      label: "Free",
      price: "$0",
      features: ["500 MB Storage", "1 GB Bandwidth", "Community Support"],
    },
    {
      value: "pro",
      label: "Pro",
      price: "$19/mo",
      features: ["8 GB Storage", "50 GB Bandwidth", "Email Support", "Auto Backups"],
    },
    {
      value: "scale",
      label: "Scale",
      price: "$69/mo",
      features: ["32 GB Storage", "500 GB Bandwidth", "Priority Support", "HA & Backups"],
    },
  ];

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    
    if (!formData.name.trim()) {
      toast.error("Please enter a database name");
      return;
    }

    setIsCreating(true);
    
    try {
      const database = await api.createDatabase(formData);
      toast.success(`Database "${database.name}" created successfully!`);
      onSuccess();
      onClose();
      setFormData({ name: "", region: "asia-south1", tier: "free" });
    } catch (error) {
      console.error("Database creation error:", error);
      toast.error(error instanceof Error ? error.message : "Failed to create database. Please try again.");
    } finally {
      setIsCreating(false);
    }
  };

  return (
    <AnimatePresence>
      {isOpen && (
        <>
          {/* Backdrop */}
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            onClick={onClose}
            className="fixed inset-0 bg-black/50 backdrop-blur-sm z-50"
          />
          
          {/* Modal */}
          <motion.div
            initial={{ opacity: 0, scale: 0.95, y: 20 }}
            animate={{ opacity: 1, scale: 1, y: 0 }}
            exit={{ opacity: 0, scale: 0.95, y: 20 }}
            className="fixed left-1/2 top-1/2 -translate-x-1/2 -translate-y-1/2 w-full max-w-2xl z-50"
          >
            <div className="bg-white dark:bg-gray-900 rounded-2xl shadow-2xl overflow-hidden">
              {/* Header */}
              <div className="px-8 py-6 border-b border-gray-200 dark:border-gray-800">
                <div className="flex items-center justify-between">
                  <div className="flex items-center space-x-3">
                    <div className="p-2 bg-purple-100 dark:bg-purple-900/30 rounded-xl">
                      <Database className="w-5 h-5 text-purple-600 dark:text-purple-400" />
                    </div>
                    <h2 className="text-xl font-semibold">Create New Database</h2>
                  </div>
                  <button
                    onClick={onClose}
                    className="p-2 hover:bg-gray-100 dark:hover:bg-gray-800 rounded-lg transition-colors"
                  >
                    <X className="w-5 h-5 text-gray-500" />
                  </button>
                </div>
              </div>

              {/* Form */}
              <form onSubmit={handleSubmit} className="p-8">
                {/* Database Name */}
                <div className="mb-6">
                  <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                    Database Name
                  </label>
                  <input
                    type="text"
                    value={formData.name}
                    onChange={(e) => setFormData({ ...formData, name: e.target.value })}
                    placeholder="Enter database name"
                    className="w-full px-4 py-2 border border-gray-300 dark:border-gray-700 rounded-xl bg-white dark:bg-gray-800 focus:ring-2 focus:ring-purple-500 focus:border-transparent transition-all"
                    disabled={isCreating}
                  />
                </div>

                {/* Region Selection */}
                <div className="mb-6">
                  <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                    <Globe className="w-4 h-4 inline mr-1" />
                    Region
                  </label>
                  <div className="grid grid-cols-3 gap-3">
                    {regions.map((region) => (
                      <button
                        key={region.value}
                        type="button"
                        onClick={() => setFormData({ ...formData, region: region.value })}
                        className={`flex flex-col items-center justify-center p-4 rounded-xl border-2 transition-all min-h-[100px] ${
                          formData.region === region.value
                            ? "border-purple-500 bg-purple-50 dark:bg-purple-900/20"
                            : "border-gray-200 dark:border-gray-700 hover:border-gray-300 dark:hover:border-gray-600"
                        }`}
                        disabled={isCreating}
                      >
                        <div className="text-3xl mb-2">{region.flag}</div>
                        <div className="text-sm font-medium">{region.label}</div>
                      </button>
                    ))}
                  </div>
                </div>

                {/* Tier Selection */}
                <div className="mb-6">
                  <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                    <Shield className="w-4 h-4 inline mr-1" />
                    Tier
                  </label>
                  <div className="grid grid-cols-3 gap-3">
                    {tiers.map((tier) => (
                      <button
                        key={tier.value}
                        type="button"
                        onClick={() => setFormData({ ...formData, tier: tier.value })}
                        className={`relative p-4 rounded-xl border-2 transition-all text-left min-h-[180px] flex flex-col ${
                          formData.tier === tier.value
                            ? "border-purple-500 bg-purple-50 dark:bg-purple-900/20"
                            : "border-gray-200 dark:border-gray-700 hover:border-gray-300 dark:hover:border-gray-600"
                        }`}
                        disabled={isCreating}
                      >
                        <div className="font-semibold text-sm mb-2">{tier.label}</div>
                        <div className="text-2xl font-bold mb-3">{tier.price}</div>
                        <div className="space-y-1 flex-grow">
                          {tier.features.map((feature, i) => (
                            <div key={i} className="flex items-start text-xs text-gray-600 dark:text-gray-400">
                              <span className="text-green-500 mr-1">✓</span>
                              <span>{feature}</span>
                            </div>
                          ))}
                        </div>
                      </button>
                    ))}
                  </div>
                </div>

                {/* AI Features Notice */}
                <div className="mb-6 p-4 bg-purple-50 dark:bg-purple-900/20 rounded-xl">
                  <div className="flex items-start space-x-3">
                    <Sparkles className="w-5 h-5 text-purple-600 mt-0.5" />
                    <div>
                      <div className="font-medium text-purple-900 dark:text-purple-100">
                        AI Features Included
                      </div>
                      <div className="text-sm text-purple-700 dark:text-purple-300 mt-1">
                        Every database comes with built-in vector search, natural language queries, 
                        and RAG pipeline support. No additional setup required!
                      </div>
                    </div>
                  </div>
                </div>

                {/* Submit Button */}
                <button
                  type="submit"
                  disabled={isCreating}
                  className="w-full py-3 bg-gradient-to-r from-purple-600 to-pink-600 text-white font-medium rounded-xl hover:shadow-lg transition-all disabled:opacity-50 disabled:cursor-not-allowed"
                >
                  {isCreating ? (
                    <div className="flex items-center justify-center space-x-2">
                      <div className="w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin" />
                      <span>Creating Database...</span>
                    </div>
                  ) : (
                    "Create Database"
                  )}
                </button>
              </form>
            </div>
          </motion.div>
        </>
      )}
    </AnimatePresence>
  );
}