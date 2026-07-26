import React, { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import {
  getAIBriefing,
  getAISystemInsights,
  getSuspects,
  getRecentFIRs
} from "../api";
import { Shield, Sparkles, Cpu, User, Eye, Terminal } from "lucide-react";
import TrendAlerts from "../components/dashboard/TrendAlerts";
import TimeHeatmap from "../components/dashboard/TimeHeatmap";
import FIRDrawer from "../components/fir/FIRDrawer";
import OffenderProfileDrawer from "../components/suspect/OffenderProfileDrawer";

export const IntelligenceCenter: React.FC = () => {
  const [selectedFIRId, setSelectedFIRId] = useState<number | null>(null);
  const [selectedSuspectId, setSelectedSuspectId] = useState<number | null>(null);

  // Fetch AI Briefing
  const { data: briefingData, isLoading: isBriefingLoading, error: briefingError } = useQuery({
    queryKey: ["aiBriefingIntel"],
    queryFn: () => getAIBriefing(),
    retry: false,
  });

  // Fetch AI System Insights
  const { data: insightsData, isLoading: isInsightsLoading, error: insightsError } = useQuery({
    queryKey: ["aiSystemInsightsIntel"],
    queryFn: () => getAISystemInsights(),
    retry: false,
  });

  // Fetch High Risk Suspects
  const { data: suspects = [], isLoading: isSuspectsLoading } = useQuery({
    queryKey: ["highRiskSuspectsIntel"],
    queryFn: () => getSuspects(undefined, 6), // fetch top 6 highest risk suspects
  });

  // Fetch Recent Cases
  const { data: recentFIRs = [], isLoading: isRecentLoading } = useQuery({
    queryKey: ["recentFIRsIntel"],
    queryFn: () => getRecentFIRs(),
  });

  const getStatusColor = (status: string) => {
    switch (status) {
      case "Chargesheeted":
        return "text-green-400 bg-green-500/10 border-green-500/20";
      case "Closed":
        return "text-slate-400 bg-slate-500/10 border-slate-500/20";
      case "Under Investigation":
        return "text-amber-400 bg-amber-500/10 border-amber-500/20";
      default:
        return "text-red-400 bg-red-500/10 border-red-500/20";
    }
  };

  const getRiskColor = (level: string) => {
    switch (level) {
      case "CRITICAL":
        return "text-red-400 bg-red-500/10 border-red-500/30";
      case "HIGH":
        return "text-orange-400 bg-orange-500/10 border-orange-500/30";
      case "MEDIUM":
        return "text-amber-400 bg-amber-500/10 border-amber-500/30";
      default:
        return "text-green-400 bg-green-500/10 border-green-500/30";
    }
  };

  // Helper to render markdown format in dark theme
  const renderBriefing = (text?: any) => {
    if (typeof text !== "string" || !text.trim()) {
      return (
        <div className="rounded-lg border border-dashed border-border bg-card/10 p-4 text-center text-xs text-muted-foreground">
          AI briefing temporarily unavailable. Please try again later.
        </div>
      );
    }
    return text.split("\n").map((line, idx) => {
      const trimmed = line.trim();
      if (trimmed.startsWith("### ")) {
        return <h5 key={idx} className="text-xs font-bold text-foreground mt-3 mb-1 uppercase tracking-wider">{trimmed.replace("### ", "")}</h5>;
      }
      if (trimmed.startsWith("## ") || trimmed.startsWith("# ")) {
        return <h4 key={idx} className="text-xs font-extrabold text-primary mt-4 mb-1.5 uppercase tracking-widest border-b border-border/30 pb-1">{trimmed.replace(/^#+\s+/, "")}</h4>;
      }
      if (trimmed.startsWith("- ") || trimmed.startsWith("* ")) {
        return <li key={idx} className="text-[11px] text-muted-foreground list-disc list-inside ml-2 my-0.5 leading-relaxed">{trimmed.replace(/^[-*]\s+/, "")}</li>;
      }
      if (!trimmed) return <div key={idx} className="h-1"></div>;
      return <p key={idx} className="text-[11px] text-muted-foreground leading-relaxed my-0.5">{trimmed}</p>;
    });
  };

  return (
    <div className="space-y-8 animate-in fade-in duration-500 select-none">
      {/* Page Header */}
      <div className="space-y-1">
        <h1 className="text-3xl font-extrabold tracking-tight bg-gradient-to-r from-foreground to-muted-foreground bg-clip-text text-transparent flex items-center space-x-2">
          <Terminal className="text-primary shrink-0 animate-pulse" size={28} />
          <span>INTELLIGENCE & COMMAND CENTER</span>
        </h1>
        <p className="text-sm text-muted-foreground">
          Statewide real-time operations console. Review briefings, investigate hot zones, track repeat offenders, and coordinate patrols.
        </p>
      </div>

      {/* Spatiotemporal Anomaly Alert Grid */}
      <section className="space-y-3">
        <TrendAlerts />
      </section>

      {/* Dashboard Main Grid split */}
      <div className="grid gap-6 lg:grid-cols-3">
        {/* Left Column: Briefing & High Risk suspects */}
        <div className="lg:col-span-2 space-y-6">
          {/* Executive Briefing card */}
          <div className="rounded-xl border border-border bg-card p-6 shadow-md space-y-4">
            <div className="flex items-center justify-between border-b border-border/50 pb-2">
              <div className="flex items-center space-x-1.5">
                <Sparkles size={16} className="text-primary animate-pulse" />
                <h3 className="font-extrabold text-sm tracking-widest text-muted-foreground uppercase">
                  AI EXECUTIVE BRIEFING (COMMAND LEADERSHIP)
                </h3>
              </div>
              <span className="text-[9px] font-mono text-muted-foreground bg-muted px-2 py-0.5 rounded border border-border">CONFIDENTIAL</span>
            </div>

            <div className="max-h-[350px] overflow-y-auto pr-2 space-y-1">
              {isBriefingLoading ? (
                <div className="space-y-3 animate-pulse">
                  <div className="h-4 bg-muted/50 rounded w-3/4"></div>
                  <div className="h-4 bg-muted/40 rounded"></div>
                  <div className="h-4 bg-muted/40 rounded w-5/6"></div>
                </div>
              ) : briefingError ? (
                <div className="rounded-lg border border-red-500/20 bg-red-500/5 p-4 text-center text-xs text-red-400">
                  AI briefing temporarily unavailable.
                </div>
              ) : (
                renderBriefing(briefingData?.briefing)
              )}
            </div>
          </div>

          {/* Spatiotemporal Time Heatmap card */}
          <TimeHeatmap />
        </div>

        {/* Right Column: Suspect Profiles & General System Insights */}
        <div className="space-y-6">
          {/* High Risk Suspects list */}
          <div className="rounded-xl border border-border bg-card p-6 shadow-md space-y-4 flex flex-col justify-between">
            <div className="space-y-4">
              <div className="flex items-center justify-between border-b border-border/50 pb-2">
                <div className="flex items-center space-x-1.5">
                  <User size={16} className="text-primary" />
                  <h3 className="font-extrabold text-sm tracking-widest text-muted-foreground uppercase">
                    HIGH RISK SUSPECT MATRIX
                  </h3>
                </div>
                <span className="text-[10px] text-muted-foreground font-mono">Top {suspects.length} Active</span>
              </div>

              <div className="space-y-2.5 max-h-[350px] overflow-y-auto pr-1">
                {isSuspectsLoading ? (
                  [1, 2, 3, 4].map((i) => (
                    <div key={i} className="h-12 bg-muted/30 rounded-lg animate-pulse"></div>
                  ))
                ) : suspects.length === 0 ? (
                  <div className="text-center py-6 text-xs text-muted-foreground italic border border-dashed border-border rounded-lg">
                    No active high-risk suspects found.
                  </div>
                ) : (
                  suspects.map((s: any) => (
                    <div
                      key={s.id}
                      onClick={() => setSelectedSuspectId(s.id)}
                      className="p-3 rounded-lg border border-border/50 hover:border-primary bg-card/65 flex items-center justify-between cursor-pointer transition-colors group"
                      >
                      <div className="space-y-0.5">
                        <p className="text-xs font-bold text-foreground group-hover:text-primary transition-colors">{s.name}</p>
                        <p className="text-[10px] text-muted-foreground">Cases: {s.total_firs} • Districts: {s.district_count}</p>
                      </div>
                      <span className={`text-[9px] font-bold px-2 py-0.5 rounded border ${getRiskColor(s.risk_level)}`}>
                        {s.risk_score} risk
                      </span>
                    </div>
                  ))
                )}
              </div>
            </div>
          </div>

          {/* Statewide Threat pattern / AI system insights */}
          <div className="rounded-xl border border-border bg-card p-6 shadow-md space-y-4">
            <div className="flex items-center justify-between border-b border-border/50 pb-2">
              <div className="flex items-center space-x-1.5">
                <Cpu size={16} className="text-primary animate-pulse" />
                <h3 className="font-extrabold text-sm tracking-widest text-muted-foreground uppercase">
                  STATEWIDE CRIME THREAT INSIGHTS
                </h3>
              </div>
              <span className="text-[9px] font-mono text-muted-foreground bg-muted px-2 py-0.5 rounded border border-border">AI PROJECTION</span>
            </div>

            <div className="max-h-[350px] overflow-y-auto pr-2 space-y-1">
              {isInsightsLoading ? (
                <div className="space-y-3 animate-pulse">
                  <div className="h-4 bg-muted/50 rounded w-3/4"></div>
                  <div className="h-4 bg-muted/40 rounded"></div>
                  <div className="h-4 bg-muted/40 rounded w-5/6"></div>
                </div>
              ) : insightsError ? (
                <div className="rounded-lg border border-red-500/20 bg-red-500/5 p-4 text-center text-xs text-red-400">
                  AI crime threat insights temporarily unavailable.
                </div>
              ) : (
                renderBriefing(insightsData?.insights)
              )}
            </div>
          </div>
        </div>
      </div>

      {/* Bottom Section: Recent cases feed */}
      <section className="rounded-xl border border-border bg-card p-6 shadow-md space-y-4">
        <div className="flex items-center justify-between border-b border-border/50 pb-2">
          <div className="flex items-center space-x-1.5">
            <Shield size={16} className="text-primary" />
            <h3 className="font-extrabold text-sm tracking-widest text-muted-foreground uppercase">
              LATEST CRIME REGISTER INCIDENTS (LIVE COUNTER)
            </h3>
          </div>
          <span className="text-[10px] text-muted-foreground font-mono">Operations Log</span>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full text-left border-collapse text-xs">
            <thead>
              <tr className="border-b border-border/60 bg-muted/20 text-muted-foreground uppercase font-bold text-[10px] select-none">
                <th className="p-3">FIR Number</th>
                <th className="p-3">Incident Title</th>
                <th className="p-3">Jurisdiction</th>
                <th className="p-3">Classification</th>
                <th className="p-3">Date</th>
                <th className="p-3">Status</th>
                <th className="p-3 text-right">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-border/40 text-sm">
              {isRecentLoading ? (
                [1, 2, 3].map((i) => (
                  <tr key={i} className="animate-pulse">
                    <td colSpan={7} className="p-3 h-8 bg-muted/10"></td>
                  </tr>
                ))
              ) : recentFIRs.length === 0 ? (
                <tr>
                  <td colSpan={7} className="p-8 text-center text-xs text-muted-foreground italic">
                    No recent crime incidents logged.
                  </td>
                </tr>
              ) : (
                recentFIRs.slice(0, 5).map((fir: any) => (
                  <tr
                    key={fir.id}
                    onClick={() => setSelectedFIRId(fir.id)}
                    className="hover:bg-muted/10 transition-colors cursor-pointer"
                  >
                    <td className="p-3 font-mono font-bold text-primary">{fir.fir_number}</td>
                    <td className="p-3 text-foreground truncate max-w-xs font-semibold">{fir.title}</td>
                    <td className="p-3 text-muted-foreground">{fir.station} ({fir.district})</td>
                    <td className="p-3 text-muted-foreground">{fir.crime_type}</td>
                    <td className="p-3 text-muted-foreground font-mono text-xs">{fir.incident_date}</td>
                    <td className="p-3">
                      <span className={`inline-block px-2 py-0.5 rounded text-[10px] font-bold border ${getStatusColor(fir.status)}`}>
                        {fir.status}
                      </span>
                    </td>
                    <td className="p-3 text-right" onClick={(e) => e.stopPropagation()}>
                      <button
                        onClick={() => setSelectedFIRId(fir.id)}
                        className="p-1 rounded border border-border bg-muted/40 hover:bg-primary text-muted-foreground hover:text-primary-foreground hover:border-primary transition-all duration-200"
                      >
                        <Eye size={12} />
                      </button>
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </section>

      {/* Drawer components */}
      <FIRDrawer
        firId={selectedFIRId}
        onClose={() => setSelectedFIRId(null)}
      />

      <OffenderProfileDrawer
        suspectId={selectedSuspectId}
        onClose={() => setSelectedSuspectId(null)}
        onSelectSuspect={(id) => setSelectedSuspectId(id)}
      />
    </div>
  );
};

export default IntelligenceCenter;
