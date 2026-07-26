import React, { useState } from "react";
import { useQuery, useMutation } from "@tanstack/react-query";
import { getAINLSearch, getAISystemInsights } from "../api";
import FIRDrawer from "../components/fir/FIRDrawer";
import { CardSkeleton, TableSkeleton } from "../components/common/LoadingSkeleton";
import ErrorState from "../components/common/ErrorState";
import { 
  Sparkles, Search, ChevronRight, BrainCircuit, ShieldAlert, Cpu, RotateCw 
} from "lucide-react";

export const AICopilot: React.FC = () => {
  const [queryText, setQueryText] = useState("");
  const [activeQuery, setActiveQuery] = useState("");
  const [selectedFIRId, setSelectedFIRId] = useState<number | null>(null);

  // 1. Fetch system-wide insights
  const { 
    data: systemInsights, 
    isLoading: isInsightsLoading, 
    error: insightsError, 
    refetch: refetchInsights 
  } = useQuery({
    queryKey: ["aiSystemInsights"],
    queryFn: getAISystemInsights,
  });

  // 2. Natural Language Search Mutation
  const nlSearchMutation = useMutation({
    mutationFn: (query: string) => getAINLSearch(query),
    onSuccess: (data) => {
      console.log("NL search parsed successfully", data.filters);
    }
  });

  const handleSearchSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!queryText.trim()) return;
    setActiveQuery(queryText);
    nlSearchMutation.mutate(queryText);
  };

  const getStatusBadge = (status: string) => {
    switch (status) {
      case "Chargesheeted":
        return "bg-green-500/10 text-green-400 border-green-500/20";
      case "Closed":
        return "bg-slate-500/10 text-slate-400 border-slate-500/20";
      case "Under Investigation":
        return "bg-amber-500/10 text-amber-400 border-amber-500/20";
      case "Untraced":
        return "bg-red-500/10 text-red-400 border-red-500/20";
      default:
        return "bg-blue-500/10 text-blue-400 border-blue-500/20";
    }
  };

  // Inline markdown renderer helper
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
      
      // AI Disclaimer label highlighting
      if (trimmed.startsWith("[AI-GENERATED")) {
        return (
          <div key={idx} className="p-3 mb-4 rounded border border-amber-500/20 bg-amber-500/5 text-[10px] text-amber-400 font-mono flex items-center space-x-2">
            <Cpu size={14} className="animate-pulse" />
            <span>{trimmed}</span>
          </div>
        );
      }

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

  // Quick prompt suggestions
  const suggestions = [
    "Show cyber fraud cases in Bengaluru from last month.",
    "Find violent crimes registered in Mysuru this year.",
    "Search for burglary under investigation in Hubballi.",
  ];

  return (
    <div className="grid gap-6 lg:grid-cols-3 h-full items-start animate-in fade-in-50 duration-500">
      {/* Left 2 Cols: NL Search Console */}
      <div className="lg:col-span-2 space-y-6">
        {/* Search Console Header */}
        <div className="space-y-1">
          <h1 className="text-3xl font-extrabold tracking-tight bg-gradient-to-r from-foreground to-muted-foreground bg-clip-text text-transparent flex items-center space-x-2">
            <BrainCircuit size={28} className="text-primary animate-pulse" />
            <span>AI COPILOT COMMAND CENTER</span>
          </h1>
          <p className="text-sm text-muted-foreground">
            Execute natural language requests to query crimes, extract schemas, and compile tactical briefs.
          </p>
        </div>

        {/* Input Bar Card */}
        <div className="rounded-xl border border-border bg-card p-6 shadow-md space-y-4">
          <form onSubmit={handleSearchSubmit} className="space-y-3">
            <label className="text-xs font-bold text-muted-foreground tracking-wider uppercase">Natural Language Query</label>
            <div className="relative flex items-center">
              <Search className="absolute left-3.5 top-3.5 h-5 w-5 text-muted-foreground" />
              <input
                type="text"
                placeholder="Ask e.g. 'Show theft cases in Bengaluru from last month'..."
                value={queryText}
                onChange={(e) => setQueryText(e.target.value)}
                className="w-full pl-11 pr-24 py-3.5 text-sm bg-muted/40 border border-border rounded-xl focus:outline-none focus:ring-2 focus:ring-primary focus:border-primary text-foreground"
              />
              <button
                type="submit"
                disabled={nlSearchMutation.isPending || !queryText.trim()}
                className="absolute right-2 px-4 py-2 text-xs font-bold bg-primary text-primary-foreground hover:bg-primary/90 transition-all rounded-lg disabled:opacity-50 disabled:pointer-events-none flex items-center space-x-1"
              >
                {nlSearchMutation.isPending ? (
                  <>
                    <RotateCw size={12} className="animate-spin" />
                    <span>Parsing...</span>
                  </>
                ) : (
                  <>
                    <Sparkles size={12} />
                    <span>Execute</span>
                  </>
                )}
              </button>
            </div>
          </form>

          {/* Quick Suggestions */}
          <div className="space-y-1.5">
            <span className="text-[10px] font-bold text-muted-foreground/80 tracking-widest uppercase">SUGGESTED COMMANDS</span>
            <div className="flex flex-wrap gap-2">
              {suggestions.map((s, idx) => (
                <button
                  key={idx}
                  onClick={() => {
                    setQueryText(s);
                    setActiveQuery(s);
                    nlSearchMutation.mutate(s);
                  }}
                  className="px-2.5 py-1 rounded bg-muted/60 border border-border text-[11px] text-muted-foreground hover:border-primary/50 hover:text-foreground transition-all duration-200"
                >
                  {s}
                </button>
              ))}
            </div>
          </div>
        </div>

        {/* Results Panel */}
        {nlSearchMutation.isPending && (
          <div className="space-y-4">
            <div className="h-10 bg-card border border-border rounded-xl animate-pulse"></div>
            <TableSkeleton rows={8} />
          </div>
        )}

        {nlSearchMutation.isError && (
          <ErrorState 
            title="Copilot Processing Failed" 
            message={nlSearchMutation.error.message} 
            onRetry={() => nlSearchMutation.mutate(activeQuery)}
          />
        )}

        {nlSearchMutation.isSuccess && (() => {
          const results = Array.isArray(nlSearchMutation.data?.results)
            ? nlSearchMutation.data.results
            : [];
          return (
          <div className="space-y-4 animate-in fade-in-30 duration-300">
            {/* Parsed Filters Display */}
            <div className="rounded-lg border border-primary/20 bg-primary/5 p-4 space-y-2">
              <div className="flex items-center justify-between">
                <span className="text-[10px] font-bold text-primary tracking-widest uppercase flex items-center space-x-1">
                  <Cpu size={12} className="mr-1 animate-pulse" />
                  <span>STRUCTURED QUERY FILTERS PARSED</span>
                </span>
                <span className="text-[10px] text-muted-foreground font-mono">BYPASSED SQL - LOCAL CRUD INCLUDED</span>
              </div>
              <div className="flex flex-wrap gap-2 text-xs">
                {Object.entries(nlSearchMutation.data?.filters || {}).map(([key, val]) => {
                  if (val === null || val === undefined || val === "") return null;
                  return (
                    <span key={key} className="px-2 py-0.5 rounded border border-border bg-card text-muted-foreground font-mono">
                      {key}: <span className="font-bold text-foreground">{String(val)}</span>
                    </span>
                  );
                })}
                {Object.values(nlSearchMutation.data?.filters || {}).every(v => v === null || v === undefined) && (
                  <span className="text-xs text-muted-foreground italic">No filters extracted. Executed broad text search.</span>
                )}
              </div>
            </div>

            {/* Results Table */}
            <div className="rounded-xl border border-border bg-card overflow-hidden shadow-md">
              <div className="p-4 border-b border-border flex items-center justify-between">
                <h3 className="font-bold text-xs tracking-wider text-foreground">MATCHING CASE RECORDS ({results.length})</h3>
                <span className="text-[10px] px-2 py-0.5 rounded bg-red-500/10 border border-red-500/20 text-red-400 font-mono">INTERNAL FILE</span>
              </div>
              
              {results.length === 0 ? (
                <div className="p-12 text-center text-xs text-muted-foreground italic">
                  No cases matched the parsed filters. Try broadening the command query.
                </div>
              ) : (
                <div className="overflow-x-auto">
                  <table className="w-full text-left border-collapse">
                    <thead>
                      <tr className="border-b border-border bg-muted/20 text-[10px] text-muted-foreground uppercase font-bold">
                        <th className="p-3">FIR Number</th>
                        <th className="p-3">Title</th>
                        <th className="p-3">Station</th>
                        <th className="p-3">Date</th>
                        <th className="p-3">Status</th>
                        <th className="p-3 text-right">View</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-border text-xs">
                      {results.map((fir) => (
                        <tr
                          key={fir.id}
                          onClick={() => setSelectedFIRId(fir.id)}
                          className="hover:bg-muted/10 transition-colors cursor-pointer group"
                        >
                          <td className="p-3 font-mono font-bold text-primary">{fir.fir_number}</td>
                          <td className="p-3 font-medium text-foreground max-w-xs truncate">{fir.title}</td>
                          <td className="p-3 text-muted-foreground">{fir.station_name}</td>
                          <td className="p-3 text-muted-foreground font-mono">{fir.incident_date}</td>
                          <td className="p-3">
                            <span className={`px-1.5 py-0.5 rounded text-[10px] font-semibold border ${getStatusBadge(fir.status)}`}>
                              {fir.status}
                            </span>
                          </td>
                          <td className="p-3 text-right" onClick={(e) => e.stopPropagation()}>
                            <button
                              onClick={() => setSelectedFIRId(fir.id)}
                              className="p-1 rounded border border-border bg-muted/40 hover:bg-primary hover:text-primary-foreground text-muted-foreground hover:border-primary transition-all duration-200"
                            >
                              <ChevronRight size={12} />
                            </button>
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              )}
            </div>
          </div>
          );
        })()}
      </div>

      {/* Right Column: System-wide Insights */}
      <div className="lg:col-span-1 space-y-4">
        <div className="rounded-xl border border-border bg-card p-5 shadow-md flex flex-col space-y-4">
          <div className="flex items-center justify-between pb-2 border-b border-border">
            <h3 className="font-bold text-xs tracking-wider text-muted-foreground uppercase flex items-center space-x-2">
              <Sparkles size={14} className="text-primary" />
              <span>SYSTEM-WIDE CRIME PATTERNS</span>
            </h3>
            <button
              onClick={() => refetchInsights()}
              disabled={isInsightsLoading}
              className="p-1.5 rounded-lg border border-border bg-muted/40 hover:bg-muted text-muted-foreground hover:text-primary transition-colors disabled:opacity-50"
              title="Refresh intelligence reports"
            >
              <RotateCw size={12} className={isInsightsLoading ? "animate-spin" : ""} />
            </button>
          </div>

          {isInsightsLoading && (
            <div className="space-y-3">
              <CardSkeleton />
              <CardSkeleton />
            </div>
          )}

          {insightsError && (
            <ErrorState 
              title="Intelligence Offline" 
              message={insightsError.message} 
              onRetry={refetchInsights} 
            />
          )}

          {systemInsights && !isInsightsLoading && !insightsError && (
            <div className="space-y-4 max-h-[580px] overflow-y-auto pr-1">
              <div className="rounded-lg border border-primary/20 bg-primary/5 p-3 text-[10px] text-muted-foreground leading-relaxed flex items-start space-x-2">
                <ShieldAlert size={14} className="text-primary mt-0.5 shrink-0" />
                <p>
                  This dashboard uses Gemini 2.5 Flash operational telemetry analysis. All investigative leads are recommendations and must be verified by local command units.
                </p>
              </div>
              <div className="space-y-3 text-xs leading-relaxed text-muted-foreground">
                {renderMarkdown(systemInsights.insights)}
              </div>
            </div>
          )}
        </div>
      </div>

      {/* Case Details Drawer */}
      <FIRDrawer
        firId={selectedFIRId}
        onClose={() => setSelectedFIRId(null)}
      />
    </div>
  );
};

export default AICopilot;
