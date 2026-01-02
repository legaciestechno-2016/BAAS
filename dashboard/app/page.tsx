"use client";

import { useState, useEffect } from "react";
import { motion } from "framer-motion";
import { 
  Database, 
  Zap, 
  Globe, 
  Shield, 
  Activity,
  Plus,
  Search,
  Settings,
  Moon,
  Sun,
  ChevronRight,
  Sparkles,
  Cpu,
  BarChart3,
  Code2,
  Terminal,
  Brain,
  Layers,
  Trash2,
  Copy,
  ExternalLink,
  CreditCard
} from "lucide-react";
import { useTheme } from "next-themes";
import { useApiClient, Database as DatabaseType } from "@/lib/api-client";
import { CreateDatabaseModal } from "@/components/create-database-modal";
import { UserButton } from "@/components/user-button";
import { toast } from "sonner";

export default function Dashboard() {
  const api = useApiClient();
  const [mounted, setMounted] = useState(false);
  const [databases, setDatabases] = useState<DatabaseType[]>([]);
  const [isCreateModalOpen, setIsCreateModalOpen] = useState(false);
  const [isLoading, setIsLoading] = useState(true);
  const [searchQuery, setSearchQuery] = useState("");
  const { theme, setTheme } = useTheme();

  useEffect(() => {
    setMounted(true);
    fetchDatabases();
  }, []);

  const fetchDatabases = async () => {
    setIsLoading(true);
    try {
      const response = await api.listDatabases();
      setDatabases(response.databases);
    } catch (error) {
      console.error("Failed to fetch databases:", error);
      toast.error("Failed to load databases");
    } finally {
      setIsLoading(false);
    }
  };

  const handleDeleteDatabase = async (id: string, name: string) => {
    if (!confirm(`Are you sure you want to delete "${name}"?`)) return;
    
    try {
      await api.deleteDatabase(id);
      toast.success(`Database "${name}" deleted`);
      fetchDatabases();
    } catch (error) {
      toast.error("Failed to delete database");
    }
  };

  const copyConnectionString = (connectionString: string) => {
    navigator.clipboard.writeText(connectionString);
    toast.success("Connection string copied!");
  };

  // Calculate real stats based on actual databases
  const uniqueRegions = new Set(databases.map(db => db.region));
  const stats = [
    { label: "Total Databases", value: databases.length.toString(), change: "", icon: Database },
    { label: "Active Databases", value: databases.filter(db => db.status === 'active').length.toString(), change: "", icon: Activity },
    { label: "Total Storage", value: databases.length > 0 ? "Calculating..." : "0 GB", change: "", icon: BarChart3 },
    { label: "Regions", value: uniqueRegions.size.toString(), change: "", icon: Globe },
  ];

  const filteredDatabases = databases.filter(db => 
    db.name.toLowerCase().includes(searchQuery.toLowerCase())
  );

  if (!mounted) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-gray-50 via-white to-purple-50/20 flex items-center justify-center">
        <div className="text-center">
          <div className="w-12 h-12 mx-auto mb-4 border-4 border-purple-600 border-t-transparent rounded-full animate-spin" />
          <p className="text-gray-600">Loading LyntX...</p>
        </div>
      </div>
    );
  }

  return (
    <>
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
                    { icon: Database, label: "Databases", active: true, href: "/" },
                    { icon: Brain, label: "AI Studio", active: true, href: "/ai" },
                    { icon: CreditCard, label: "Billing", active: true, href: "/billing" },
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
                          ? "hover:bg-purple-100 dark:hover:bg-purple-900/30 text-gray-700 dark:text-gray-300"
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
                <div className="relative">
                  <Search className="w-5 h-5 text-gray-400 absolute left-3 top-1/2 -translate-y-1/2" />
                  <input
                    type="text"
                    placeholder="Search databases..."
                    value={searchQuery}
                    onChange={(e) => setSearchQuery(e.target.value)}
                    className="pl-10 pr-4 py-2 w-64 rounded-lg bg-gray-100 dark:bg-gray-800 border-0 focus:ring-2 focus:ring-purple-500 transition-all"
                  />
                </div>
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

        <main className="pt-24 pb-8 px-4 sm:px-6 lg:px-8 max-w-7xl mx-auto">
          {/* Hero Section */}
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            className="mb-8"
          >
            <h1 className="text-4xl font-bold mb-2">
              Welcome back to{" "}
              <span className="gradient-text">LyntX</span>
            </h1>
            <p className="text-gray-600 dark:text-gray-400">
              Your AI-powered database platform is running smoothly
            </p>
          </motion.div>

          {/* Stats Grid */}
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4 mb-8">
            {stats.map((stat, i) => (
              <motion.div
                key={stat.label}
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: i * 0.1 }}
                className="glass glass-border rounded-2xl p-6 hover-lift cursor-pointer"
              >
                <div className="flex items-start justify-between mb-4">
                  <div className="p-2 bg-purple-100 dark:bg-purple-900/30 rounded-xl">
                    <stat.icon className="w-5 h-5 text-purple-600 dark:text-purple-400" />
                  </div>
                  {stat.change && (
                    <span className={`text-xs font-medium ${
                      stat.change.startsWith("+") ? "text-green-600" : "text-gray-600"
                    }`}>
                      {stat.change}
                    </span>
                  )}
                </div>
                <p className="text-2xl font-bold mb-1">{stat.value}</p>
                <p className="text-sm text-gray-600 dark:text-gray-400">{stat.label}</p>
              </motion.div>
            ))}
          </div>

          {/* Databases Section */}
          <div className="mb-8">
            <div className="flex items-center justify-between mb-6">
              <h2 className="text-2xl font-bold">Your Databases</h2>
              <button 
                onClick={() => setIsCreateModalOpen(true)}
                className="flex items-center space-x-2 px-4 py-2 bg-gradient-to-r from-purple-600 to-pink-600 text-white rounded-xl font-medium hover:shadow-lg transition-all"
              >
                <Plus className="w-4 h-4" />
                <span>New Database</span>
              </button>
            </div>

            {isLoading ? (
              <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
                {[1, 2].map((i) => (
                  <div key={i} className="glass glass-border rounded-2xl p-6 animate-pulse">
                    <div className="h-6 bg-gray-200 dark:bg-gray-700 rounded w-1/3 mb-4" />
                    <div className="h-4 bg-gray-200 dark:bg-gray-700 rounded w-1/2 mb-4" />
                    <div className="h-20 bg-gray-200 dark:bg-gray-700 rounded" />
                  </div>
                ))}
              </div>
            ) : filteredDatabases.length === 0 ? (
              <div className="glass glass-border rounded-2xl p-12 text-center">
                <Database className="w-12 h-12 mx-auto mb-4 text-gray-400" />
                <h3 className="text-lg font-medium mb-2">No databases yet</h3>
                <p className="text-gray-600 dark:text-gray-400 mb-4">
                  Create your first database to get started
                </p>
                <button 
                  onClick={() => setIsCreateModalOpen(true)}
                  className="px-4 py-2 bg-gradient-to-r from-purple-600 to-pink-600 text-white rounded-xl font-medium hover:shadow-lg transition-all"
                >
                  Create Database
                </button>
              </div>
            ) : (
              <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
                {filteredDatabases.map((db, i) => (
                  <motion.div
                    key={db.database_id}
                    initial={{ opacity: 0, x: -20 }}
                    animate={{ opacity: 1, x: 0 }}
                    transition={{ delay: i * 0.1 }}
                    className="glass glass-border rounded-2xl p-6 hover-lift"
                  >
                    <div className="flex items-start justify-between mb-4">
                      <div>
                        <h3 className="font-semibold text-lg mb-1">{db.name}</h3>
                        <div className="flex items-center space-x-4 text-sm text-gray-600 dark:text-gray-400">
                          <span className="flex items-center">
                            <Globe className="w-3 h-3 mr-1" />
                            {db.region}
                          </span>
                          <span className="flex items-center">
                            <Shield className="w-3 h-3 mr-1" />
                            {db.tier.charAt(0).toUpperCase() + db.tier.slice(1)}
                          </span>
                        </div>
                      </div>
                      <div className="flex items-center space-x-1">
                        <div className="status-dot status-online" />
                        <span className="text-xs text-green-600 font-medium">Online</span>
                      </div>
                    </div>

                    <div className="grid grid-cols-2 gap-4 mb-4">
                      <div className="space-y-3">
                        <div>
                          <p className="text-xs text-gray-500 dark:text-gray-500 mb-1">Connections</p>
                          <p className="font-semibold">{db.connections || "N/A"}</p>
                        </div>
                        <div>
                          <p className="text-xs text-gray-500 dark:text-gray-500 mb-1">Storage</p>
                          <p className="font-semibold">{db.storage || "N/A"}</p>
                        </div>
                      </div>
                      <div className="space-y-3">
                        <div>
                          <p className="text-xs text-gray-500 dark:text-gray-500 mb-1">CPU Usage</p>
                          <p className="font-semibold">{db.cpu || "N/A"}</p>
                        </div>
                        <div>
                          <p className="text-xs text-gray-500 dark:text-gray-500 mb-1">Queries</p>
                          <p className="font-semibold">{db.queries || "N/A"}</p>
                        </div>
                      </div>
                    </div>

                    <div className="flex items-center justify-between pt-4 border-t border-gray-200 dark:border-gray-800">
                      <div className="flex space-x-2">
                        <button 
                          onClick={() => copyConnectionString(db.connection_string)}
                          className="p-2 hover:bg-gray-100 dark:hover:bg-gray-800 rounded-lg transition-colors"
                          title="Copy connection string"
                        >
                          <Copy className="w-4 h-4 text-gray-600 dark:text-gray-400" />
                        </button>
                        <button 
                          onClick={() => toast.info("Terminal coming soon!")}
                          className="p-2 hover:bg-gray-100 dark:hover:bg-gray-800 rounded-lg transition-colors"
                          title="Open terminal"
                        >
                          <Terminal className="w-4 h-4 text-gray-600 dark:text-gray-400" />
                        </button>
                        <button 
                          onClick={() => toast.info("Settings coming soon!")}
                          className="p-2 hover:bg-gray-100 dark:hover:bg-gray-800 rounded-lg transition-colors"
                          title="Settings"
                        >
                          <Settings className="w-4 h-4 text-gray-600 dark:text-gray-400" />
                        </button>
                        <button 
                          onClick={() => handleDeleteDatabase(db.database_id, db.name)}
                          className="p-2 hover:bg-red-100 dark:hover:bg-red-900/20 rounded-lg transition-colors"
                          title="Delete database"
                        >
                          <Trash2 className="w-4 h-4 text-red-600 dark:text-red-400" />
                        </button>
                      </div>
                      <button 
                        onClick={() => window.open(db.dashboard_url, "_blank")}
                        className="flex items-center text-sm text-purple-600 dark:text-purple-400 font-medium"
                      >
                        View Details
                        <ExternalLink className="w-4 h-4 ml-1" />
                      </button>
                    </div>
                  </motion.div>
                ))}
              </div>
            )}
          </div>

          {/* AI Features Card */}
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.3 }}
            className="glass glass-border rounded-2xl p-8 bg-gradient-to-br from-purple-600/5 to-pink-600/5"
          >
            <div className="flex items-center space-x-2 mb-4">
              <Sparkles className="w-6 h-6 text-purple-600" />
              <h3 className="text-xl font-bold">AI-Powered Features</h3>
            </div>
            <p className="text-gray-600 dark:text-gray-400 mb-6">
              Your databases come with built-in AI capabilities. No additional setup required.
            </p>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
              {[
                { icon: Brain, title: "Natural Language Queries", desc: "Query your data in plain English" },
                { icon: Cpu, title: "Vector Search", desc: "Built-in pgvector for AI embeddings" },
                { icon: Zap, title: "RAG Pipeline", desc: "Automatic document processing" },
              ].map((feature) => (
                <div key={feature.title} className="p-4 rounded-xl bg-white/50 dark:bg-gray-900/50 hover-lift cursor-pointer">
                  <feature.icon className="w-5 h-5 text-purple-600 mb-2" />
                  <h4 className="font-medium mb-1">{feature.title}</h4>
                  <p className="text-sm text-gray-600 dark:text-gray-400">{feature.desc}</p>
                </div>
              ))}
            </div>
          </motion.div>
        </main>
      </div>

      {/* Create Database Modal */}
      <CreateDatabaseModal
        isOpen={isCreateModalOpen}
        onClose={() => setIsCreateModalOpen(false)}
        onSuccess={fetchDatabases}
      />
    </>
  );
}