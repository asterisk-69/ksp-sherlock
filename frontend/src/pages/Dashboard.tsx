import React, { useState } from "react";
import { useQuery, useMutation } from "@tanstack/react-query";
import { 
  getDashboardSummary, 
  getDashboardTrends, 
  getCrimeDistribution, 
  getRecentFIRs,
  getAIBriefing
} from "../api";
import KPICards from "../components/dashboard/KPICards";
import RecentFIRs from "../components/dashboard/RecentFIRs";
import FIRDrawer from "../components/fir/FIRDrawer";
import DistrictHeatmap from "../components/dashboard/DistrictHeatmap";
import { PageSkeleton } from "../components/common/LoadingSkeleton";
import ErrorState from "../components/common/ErrorState";
import { 
  AreaChart, Area, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer,
  PieChart, Pie, Cell, Legend
} from "recharts";
import { Flame, X, RotateCw, Sparkles, Cpu } from "lucide-react";

const CHART_COLORS = ["#3b82f6", "#10b981", "#8b5cf6", "#f59e0b", "#ef4444", "#06b6d4", "#f97316"];

export const Dashboard: React.FC = () => {
  const [selectedFIRId, setSelectedFIRId] = useState<number | null>(null);
  const [briefingOpen, setBriefingOpen] = useState(false);

  const briefingMutation = useMutation({
    mutationFn: () => getAIBriefing(),
    onSuccess: () => {
      setBriefingOpen(true);
    }
  });

  // Queries
  const { data: summary, isLoading: isSummaryLoading, error: summaryError, refetch: refetchSummary } = useQuery({
    queryKey: ["dashboardSummary"],
    queryFn: getDashboardSummary,
  });

  const { data: trends, isLoading: isTrendsLoading, error: trendsError, refetch: refetchTrends } = useQuery({
    queryKey: ["dashboardTrends"],
    queryFn: getDashboardTrends,
  });

  const { data: crimeDistribution, isLoading: isDistributionLoading, error: distError, refetch: refetchDist } = useQuery({
    queryKey: ["crimeDistribution"],
    queryFn: getCrimeDistribution,
  });

  const { data: recentFIRs, isLoading: isRecentLoading, error: recentError, refetch: refetchRecent } = useQuery({
    queryKey: ["recentFIRs"],
    queryFn: getRecentFIRs,
  });

  const isLoading = isSummaryLoading || isTrendsLoading || isDistributionLoading || isRecentLoading;
  const hasError = summaryError || trendsError || distError || recentError;

  const handleRetryAll = () => {
    refetchSummary();
    refetchTrends();
    refetchDist();
    refetchRecent();
  };

  if (isLoading) {
    return <PageSkeleton />;
  }

  if (hasError) {
    return (
      <ErrorState 
        title="Dashboard Offline" 
        message="Could not establish connection to KSP telemetry database services."
        onRetry={handleRetryAll}
      />
    );
  }

  return (
    <div className="space-y-8 animate-in fade-in-50 duration-500">
      {/* Page Title & AI Action */}
      <div className="flex flex-col md:flex-row md:items-center md:justify-between gap-4">
        <div className="space-y-1">
          <h1 className="text-3xl font-extrabold tracking-tight bg-gradient-to-r from-foreground to-muted-foreground bg-clip-text text-transparent">
            POLICE COMMAND NETWORK
          </h1>
          <p className="text-sm text-muted-foreground">
            Real-time incident streams, criminal demographics, and administrative telemetry for Karnataka Police jurisdictions.
          </p>
        </div>
        <button
          onClick={() => briefingMutation.mutate()}
          disabled={briefingMutation.isPending}
          className="px-4 py-2.5 text-xs font-bold bg-primary text-primary-foreground hover:bg-primary/95 hover:shadow-primary/10 transition-all rounded-lg shadow-lg flex items-center justify-center space-x-1.5 self-start md:self-auto disabled:opacity-50 disabled:pointer-events-none"
        >
          {briefingMutation.isPending ? (
            <>
              <RotateCw size={14} className="animate-spin" />
              <span>Generating Briefing...</span>
            </>
          ) : (
            <>
              <Sparkles size={14} className="text-primary-foreground/95" />
              <span>Executive Briefing</span>
            </>
          )}
        </button>
      </div>

      {/* KPI Cards */}
      {summary && <KPICards summary={summary} />}

      {/* Charts Grid */}
      <div className="grid gap-6 md:grid-cols-2">
        {/* Crime Trend Line Chart */}
        <div className="rounded-xl border border-border bg-card p-5 shadow-md flex flex-col h-[350px]">
          <h3 className="font-bold text-xs tracking-wider text-muted-foreground uppercase mb-4">MONTHLY CASE VOLUMES</h3>
          <div className="flex-1 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={trends || []} margin={{ top: 10, right: 10, left: -20, bottom: 0 }}>
                <defs>
                  <linearGradient id="trendGradient" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="#3b82f6" stopOpacity={0.2}/>
                    <stop offset="95%" stopColor="#3b82f6" stopOpacity={0}/>
                  </linearGradient>
                </defs>
                <CartesianGrid strokeDasharray="3 3" stroke="hsl(var(--border))" opacity={0.5} />
                <XAxis 
                  dataKey="month" 
                  stroke="hsl(var(--muted-foreground))" 
                  fontSize={10} 
                  tickLine={false}
                />
                <YAxis 
                  stroke="hsl(var(--muted-foreground))" 
                  fontSize={10} 
                  tickLine={false}
                />
                <Tooltip 
                  contentStyle={{ 
                    backgroundColor: "hsl(var(--card))", 
                    borderColor: "hsl(var(--border))",
                    borderRadius: "8px",
                    color: "hsl(var(--foreground))"
                  }} 
                />
                <Area 
                  type="monotone" 
                  dataKey="count" 
                  stroke="#3b82f6" 
                  strokeWidth={2}
                  fillOpacity={1} 
                  fill="url(#trendGradient)" 
                  name="FIR Count"
                />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Crime Category Donut Chart */}
        <div className="rounded-xl border border-border bg-card p-5 shadow-md flex flex-col h-[350px]">
          <h3 className="font-bold text-xs tracking-wider text-muted-foreground uppercase mb-4">INCIDENT DENSITY BY CATEGORY</h3>
          <div className="flex-1 w-full flex items-center justify-center">
            {crimeDistribution && (
              <ResponsiveContainer width="100%" height="100%">
                <PieChart>
                  <Pie
                    data={crimeDistribution.by_category}
                    cx="50%"
                    cy="45%"
                    innerRadius={60}
                    outerRadius={85}
                    paddingAngle={3}
                    dataKey="count"
                    nameKey="category"
                  >
                    {crimeDistribution.by_category.map((_, index) => (
                      <Cell key={`cell-${index}`} fill={CHART_COLORS[index % CHART_COLORS.length]} />
                    ))}
                  </Pie>
                  <Tooltip 
                    contentStyle={{ 
                      backgroundColor: "hsl(var(--card))", 
                      borderColor: "hsl(var(--border))",
                      borderRadius: "8px"
                    }} 
                  />
                  <Legend 
                    verticalAlign="bottom" 
                    height={36} 
                    iconType="circle"
                    iconSize={8}
                    wrapperStyle={{ fontSize: "11px", color: "hsl(var(--muted-foreground))" }}
                  />
                </PieChart>
              </ResponsiveContainer>
            )}
          </div>
        </div>
      </div>

      {/* Grid: Heatmap Placeholder & Recent Table */}
      <div className="grid gap-6 lg:grid-cols-3">
        {/* District Crime Heatmap */}
        <DistrictHeatmap />

        {/* Recent Cases */}
        <div className="lg:col-span-2">
          {recentFIRs && (
            <RecentFIRs 
              firs={recentFIRs} 
              onSelectFIR={(id) => setSelectedFIRId(id)} 
            />
          )}
        </div>
      </div>

      {/* Executive Briefing Modal Dialog */}
      {briefingOpen && briefingMutation.data && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-background/80 backdrop-blur-sm animate-in fade-in duration-200 p-4">
          <div className="bg-card border border-border rounded-xl shadow-2xl w-full max-w-3xl max-h-[85vh] flex flex-col overflow-hidden animate-in zoom-in-95 duration-200">
            {/* Modal Header */}
            <div className="p-5 border-b border-border bg-muted/20 flex items-center justify-between">
              <div className="flex items-center space-x-2">
                <Sparkles className="text-primary animate-pulse" size={18} />
                <h3 className="font-bold text-sm tracking-wider text-foreground">AI-GENERATED EXECUTIVE BRIEFING</h3>
              </div>
              <button
                onClick={() => setBriefingOpen(false)}
                className="p-1.5 rounded-lg border border-border bg-muted/40 hover:bg-muted text-muted-foreground transition-colors"
              >
                <X size={16} />
              </button>
            </div>
            
            {/* Modal Body */}
            <div className="flex-1 overflow-y-auto p-6 space-y-4">
              <div className="p-3 mb-2 rounded border border-primary/20 bg-primary/5 text-[10px] text-primary font-mono flex items-center space-x-2">
                <Cpu size={14} className="animate-pulse" />
                <span>[AI-GENERATED STRATEGIC COMMAND INTELLIGENCE ADVISORY]</span>
              </div>
              <div className="space-y-3 text-xs leading-relaxed text-muted-foreground">
                {renderMarkdown(briefingMutation.data.briefing)}
              </div>
            </div>

            {/* Modal Footer */}
            <div className="p-4 border-t border-border bg-muted/10 flex justify-between items-center text-[10px] text-muted-foreground font-mono">
              <span>CONFIDENTIAL • SENIOR ADVISORY LEVEL ONLY</span>
              <button
                onClick={() => setBriefingOpen(false)}
                className="px-4 py-2 bg-muted hover:bg-muted/80 text-foreground rounded text-xs font-semibold border border-border transition-colors"
              >
                Close File
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Case Detail Slider */}
      <FIRDrawer 
        firId={selectedFIRId} 
        onClose={() => setSelectedFIRId(null)} 
      />
    </div>
  );
};

// Inline markdown formatting helpers
const parseBold = (text: string) => {
  const parts = text.split(/(\*\*.*?\*\*)/g);
  return parts.map((part, i) => {
    if (part.startsWith("**") && part.endsWith("**")) {
      return <strong key={i} className="font-extrabold text-foreground">{part.slice(2, -2)}</strong>;
    }
    return part;
  });
};

const renderMarkdown = (text: string) => {
  if (!text) return null;
  return text.split("\n").map((line, idx) => {
    const trimmed = line.trim();
    if (trimmed.startsWith("### ")) {
      return <h4 key={idx} className="text-xs font-bold text-foreground mt-4 mb-1 uppercase tracking-widest">{trimmed.replace("### ", "")}</h4>;
    }
    if (trimmed.startsWith("## ")) {
      return <h3 key={idx} className="text-sm font-extrabold text-foreground mt-5 mb-2 uppercase tracking-wider border-b border-border/50 pb-1">{trimmed.replace("## ", "")}</h3>;
    }
    if (trimmed.startsWith("# ")) {
      return <h2 key={idx} className="text-base font-black text-foreground mt-6 mb-3 uppercase tracking-tight">{trimmed.replace("# ", "")}</h2>;
    }
    if (trimmed.startsWith("- ") || trimmed.startsWith("* ")) {
      const content = trimmed.replace(/^[-*]\s+/, "");
      return (
        <li key={idx} className="list-disc list-inside text-[11px] text-muted-foreground ml-3 my-1 leading-relaxed">
          {parseBold(content)}
        </li>
      );
    }
    if (!trimmed) return <div key={idx} className="h-2"></div>;
    return <p key={idx} className="text-[11px] text-muted-foreground leading-relaxed my-1">{parseBold(trimmed)}</p>;
  });
};

export default Dashboard;
