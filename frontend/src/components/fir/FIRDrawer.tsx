import React, { useState, useEffect } from "react";
import { useQuery } from "@tanstack/react-query";
import { getFIRDetail, getAISummary, getAICaseInsights, getAISimilarCases, getModusOperandi } from "../../api";
import { X, Calendar, MapPin, User, FileText, AlertCircle, Shield, Briefcase, Sparkles, Cpu, Bot } from "lucide-react";
import { DetailSkeleton } from "../common/LoadingSkeleton";
import { ErrorState } from "../common/ErrorState";
import OffenderProfileDrawer from "../suspect/OffenderProfileDrawer";

interface FIRDrawerProps {
  firId: number | null;
  onClose: () => void;
}

export const FIRDrawer: React.FC<FIRDrawerProps> = ({ firId, onClose }) => {
  const [activeTab, setActiveTab] = useState<"case-info" | "ai-summary" | "ai-insights" | "similar-cases">("case-info");
  const [selectedSuspectId, setSelectedSuspectId] = useState<number | null>(null);

  // Reset tab selection when database focus shifts
  useEffect(() => {
    setActiveTab("case-info");
    setSelectedSuspectId(null);
  }, [firId]);

  const { data: fir, isLoading, error, refetch } = useQuery({
    queryKey: ["firDetail", firId],
    queryFn: () => getFIRDetail(firId!),
    enabled: firId !== null,
  });

  const summaryQuery = useQuery({
    queryKey: ["aiSummary", firId],
    queryFn: () => getAISummary(firId!),
    enabled: activeTab === "ai-summary" && firId !== null,
    retry: false,
  });

  const moQuery = useQuery({
    queryKey: ["aiMO", firId],
    queryFn: () => getModusOperandi(firId!),
    enabled: activeTab === "ai-summary" && firId !== null,
    retry: false,
  });

  const insightsQuery = useQuery({
    queryKey: ["aiInsights", firId],
    queryFn: () => getAICaseInsights(firId!),
    enabled: activeTab === "ai-insights" && firId !== null,
    retry: false,
  });

  const similarQuery = useQuery({
    queryKey: ["aiSimilar", firId],
    queryFn: () => getAISimilarCases(firId!),
    enabled: activeTab === "similar-cases" && firId !== null,
    retry: false,
  });

  if (firId === null) return null;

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

  return (
    <div className="fixed inset-0 z-50 flex justify-end bg-background/80 backdrop-blur-sm transition-opacity duration-300">
      {/* Backdrop Closer */}
      <div className="absolute inset-0" onClick={onClose}></div>

      {/* Drawer Body */}
      <div className="relative w-full max-w-2xl h-full bg-card border-l border-border shadow-2xl flex flex-col z-10 animate-in slide-in-from-right duration-300">
        {/* Header */}
        <div className="p-6 border-b border-border flex items-center justify-between bg-muted/20">
          <div>
            <span className="text-[10px] font-bold text-primary tracking-widest uppercase">CASE DETAILS FILE</span>
            <h2 className="text-xl font-extrabold tracking-tight mt-1 flex items-center space-x-2">
              <span className="text-primary font-mono">{fir?.fir_number || "Loading..."}</span>
            </h2>
          </div>
          <button
            onClick={onClose}
            className="p-2 rounded-lg border border-border bg-muted/40 hover:bg-muted text-muted-foreground transition-colors"
          >
            <X size={18} />
          </button>
        </div>

        {/* Content */}
        <div className="flex-1 overflow-y-auto p-6 space-y-6">
          {isLoading && <DetailSkeleton />}
          
          {error && (
            <ErrorState 
              title="Failed to load details" 
              message={error.message} 
              onRetry={refetch} 
            />
          )}

          {fir && !isLoading && !error && (
            <div className="space-y-6">
              {/* AI Navigation Tabs bar */}
              <div className="flex border border-border bg-muted/10 p-1 rounded-lg">
                <button
                  onClick={() => setActiveTab("case-info")}
                  className={`flex-1 py-1.5 text-xs font-semibold rounded-md transition-colors ${
                    activeTab === "case-info"
                      ? "bg-card text-foreground shadow-sm border border-border/20"
                      : "text-muted-foreground hover:text-foreground"
                  }`}
                >
                  Case File
                </button>
                <button
                  onClick={() => setActiveTab("ai-summary")}
                  className={`flex-1 py-1.5 text-xs font-semibold rounded-md transition-colors flex items-center justify-center space-x-1 ${
                    activeTab === "ai-summary"
                      ? "bg-primary/10 border border-primary/20 text-primary"
                      : "text-muted-foreground hover:text-foreground border border-transparent"
                  }`}
                >
                  <Sparkles size={11} />
                  <span>AI Summary</span>
                </button>
                <button
                  onClick={() => setActiveTab("ai-insights")}
                  className={`flex-1 py-1.5 text-xs font-semibold rounded-md transition-colors flex items-center justify-center space-x-1 ${
                    activeTab === "ai-insights"
                      ? "bg-primary/10 border border-primary/20 text-primary"
                      : "text-muted-foreground hover:text-foreground border border-transparent"
                  }`}
                >
                  <Bot size={11} />
                  <span>AI Insights</span>
                </button>
                <button
                  onClick={() => setActiveTab("similar-cases")}
                  className={`flex-1 py-1.5 text-xs font-semibold rounded-md transition-colors flex items-center justify-center space-x-1 ${
                    activeTab === "similar-cases"
                      ? "bg-primary/10 border border-primary/20 text-primary"
                      : "text-muted-foreground hover:text-foreground border border-transparent"
                  }`}
                >
                  <Cpu size={11} />
                  <span>Similar Cases</span>
                </button>
              </div>

              {/* Conditionally Render Content Blocks */}
              {activeTab === "case-info" && (
                <div className="space-y-6">
                  {/* Overview Section */}
                  <div className="rounded-xl border border-border bg-muted/10 p-5 space-y-4">
                    <div className="flex flex-wrap items-center justify-between gap-2">
                      <h3 className="text-base font-bold text-foreground">{fir.title}</h3>
                      <span className={`inline-flex items-center px-2.5 py-0.5 rounded text-xs font-semibold border ${getStatusBadge(fir.status)}`}>
                        {fir.status}
                      </span>
                    </div>

                    <p className="text-sm text-muted-foreground leading-relaxed italic">
                      "{fir.description}"
                    </p>

                    <div className="grid gap-3 sm:grid-cols-2 text-xs border-t border-border/50 pt-3 text-muted-foreground">
                      <div className="flex items-center space-x-2">
                        <Calendar size={14} className="text-primary" />
                        <span>Incident: {fir.incident_date} at {fir.incident_time}</span>
                      </div>
                      <div className="flex items-center space-x-2">
                        <MapPin size={14} className="text-primary" />
                        <span>Station: {fir.station?.name || "N/A"}, {fir.district?.name || "N/A"}</span>
                      </div>
                    </div>
                  </div>

                  {/* Officer in Charge */}
                  <div className="space-y-3">
                    <h4 className="text-xs font-bold tracking-widest text-muted-foreground uppercase flex items-center space-x-2">
                      <Briefcase size={12} className="text-primary" />
                      <span>INVESTIGATION OFFICER</span>
                    </h4>
                    {fir.officer ? (
                      <div className="rounded-lg border border-border bg-card p-4 flex items-center space-x-3 shadow-sm hover:border-primary/30 transition-colors">
                        <div className="w-10 h-10 rounded-full bg-primary/10 flex items-center justify-center text-primary">
                          <User size={18} />
                        </div>
                        <div>
                          <p className="font-semibold text-sm text-foreground">{fir.officer.full_name}</p>
                          <p className="text-xs text-muted-foreground">
                            {fir.officer.rank} • Badge: <span className="font-mono text-[11px] font-bold text-primary">{fir.officer.badge_number}</span>
                          </p>
                        </div>
                      </div>
                    ) : (
                      <div className="rounded-lg border border-dashed border-border bg-card/10 p-4 text-center text-xs text-muted-foreground flex items-center justify-center space-x-2">
                        <AlertCircle size={14} />
                        <span>No officer assigned to this case file.</span>
                      </div>
                    )}
                  </div>

                  {/* Crime Type Details */}
                  <div className="space-y-3">
                    <h4 className="text-xs font-bold tracking-widest text-muted-foreground uppercase flex items-center space-x-2">
                      <Shield size={12} className="text-primary" />
                      <span>CLASSIFICATION</span>
                    </h4>
                    <div className="rounded-lg border border-border bg-card p-4 space-y-1">
                      <p className="text-sm font-semibold text-foreground">{fir.crime_type?.name || "N/A"}</p>
                      <p className="text-xs text-muted-foreground">Category: {fir.crime_type?.category || "N/A"}</p>
                    </div>
                  </div>

                  {/* Victims */}
                  <div className="space-y-3">
                    <h4 className="text-xs font-bold tracking-widest text-muted-foreground uppercase flex items-center space-x-2">
                      <User size={12} className="text-primary" />
                      <span>VICTIMS ({(fir.victims || []).length})</span>
                    </h4>
                    {(fir.victims || []).length > 0 ? (
                      <div className="grid gap-3 sm:grid-cols-2">
                        {(fir.victims || []).map((v) => (
                          <div key={v.id} className="rounded-lg border border-border bg-card p-3 text-xs space-y-1">
                            <p className="font-semibold text-foreground">{v.name}</p>
                            <p className="text-muted-foreground">Gender: {v.gender} • Age: {v.age ?? "N/A"}</p>
                          </div>
                        ))}
                      </div>
                    ) : (
                      <div className="text-xs text-muted-foreground">No victims listed.</div>
                    )}
                  </div>

                  {/* Suspects */}
                  <div className="space-y-3">
                    <h4 className="text-xs font-bold tracking-widest text-muted-foreground uppercase flex items-center space-x-2">
                      <User size={12} className="text-primary" />
                      <span>SUSPECTS ({(fir.suspects || []).length})</span>
                    </h4>
                    {(fir.suspects || []).length > 0 ? (
                      <div className="grid gap-3 sm:grid-cols-2">
                        {(fir.suspects || []).map((s) => (
                          <div
                            key={s.id}
                            onClick={() => setSelectedSuspectId(s.id)}
                            className="rounded-lg border border-border bg-card p-3 text-xs flex justify-between items-start cursor-pointer hover:border-primary/50 hover:bg-muted/10 transition-all duration-150"
                          >
                            <div className="space-y-1">
                              <p className="font-semibold text-foreground group-hover:text-primary transition-colors">{s.name}</p>
                              <p className="text-muted-foreground">Gender: {s.gender} • Age: {s.age ?? "N/A"}</p>
                            </div>
                            <span className={`px-1.5 py-0.5 rounded text-[10px] font-bold ${
                              s.status === "Arrested" ? "bg-green-500/10 text-green-400 border border-green-500/20" :
                              s.status === "Absconding" ? "bg-red-500/10 text-red-400 border border-red-500/20" :
                              "bg-amber-500/10 text-amber-400 border border-amber-500/20"
                            }`}>
                              {s.status}
                            </span>
                          </div>
                        ))}
                      </div>
                    ) : (
                      <div className="text-xs text-muted-foreground">No suspects listed.</div>
                    )}
                  </div>

                  {/* Evidence */}
                  <div className="space-y-3">
                    <h4 className="text-xs font-bold tracking-widest text-muted-foreground uppercase flex items-center space-x-2">
                      <FileText size={12} className="text-primary" />
                      <span>EVIDENCE CATALOG ({(fir.evidences || []).length})</span>
                    </h4>
                    {(fir.evidences || []).length > 0 ? (
                      <div className="space-y-3">
                        {(fir.evidences || []).map((e) => (
                          <div key={e.id} className="rounded-lg border border-border bg-card p-4 space-y-1.5 shadow-sm">
                            <div className="flex items-center justify-between">
                              <span className="text-xs font-bold text-primary tracking-wider uppercase bg-primary/10 px-2 py-0.5 rounded">
                                {e.type}
                              </span>
                              <span className="text-[10px] text-muted-foreground font-mono">
                                Collected: {new Date(e.collected_at).toLocaleDateString()}
                              </span>
                            </div>
                            <p className="text-xs text-muted-foreground leading-relaxed">
                              {e.description}
                            </p>
                          </div>
                        ))}
                      </div>
                    ) : (
                      <div className="text-xs text-muted-foreground">No evidence logged.</div>
                    )}
                  </div>
                </div>
              )}

              {activeTab === "ai-summary" && (
                <div className="space-y-4 animate-in fade-in duration-200">
                  {/* Modus Operandi card */}
                  {moQuery.isLoading && <DetailSkeleton />}
                  {moQuery.data?.mo_analysis && (
                    <div className="rounded-xl border border-border bg-muted/10 p-5 space-y-3 mb-4 shadow-sm select-none">
                      <div className="flex items-center justify-between border-b border-border/50 pb-2">
                        <div className="flex items-center space-x-1.5 text-xs font-bold text-primary tracking-wider uppercase">
                          <Sparkles size={14} className="animate-pulse" />
                          <span>AI MODUS OPERANDI DETECTION</span>
                        </div>
                        <span className={`text-[9px] font-bold px-2 py-0.5 rounded border tracking-wide ${
                          moQuery.data.mo_analysis.confidence === "HIGH" ? "bg-green-500/10 text-green-400 border-green-500/20" :
                          moQuery.data.mo_analysis.confidence === "MEDIUM" ? "bg-amber-500/10 text-amber-400 border-amber-500/20" :
                          "bg-red-500/10 text-red-400 border-red-500/20"
                        }`}>
                          {moQuery.data.mo_analysis.confidence} CONF
                        </span>
                      </div>
                      <div className="grid gap-4 sm:grid-cols-2 text-xs">
                        <div className="space-y-0.5">
                          <span className="text-[10px] text-muted-foreground uppercase font-bold">Entry Method</span>
                          <p className="text-foreground">{moQuery.data.mo_analysis.entry_method}</p>
                        </div>
                        <div className="space-y-0.5">
                          <span className="text-[10px] text-muted-foreground uppercase font-bold">Weapons / Tools</span>
                          <p className="text-foreground">{moQuery.data.mo_analysis.weapons}</p>
                        </div>
                        <div className="space-y-0.5">
                          <span className="text-[10px] text-muted-foreground uppercase font-bold">Victim Profile</span>
                          <p className="text-foreground">{moQuery.data.mo_analysis.victim_profile}</p>
                        </div>
                        <div className="space-y-0.5">
                          <span className="text-[10px] text-muted-foreground uppercase font-bold">Crime Timing</span>
                          <p className="text-foreground">{moQuery.data.mo_analysis.crime_timing}</p>
                        </div>
                        <div className="space-y-0.5">
                          <span className="text-[10px] text-muted-foreground uppercase font-bold">Escape Method</span>
                          <p className="text-foreground">{moQuery.data.mo_analysis.escape_method}</p>
                        </div>
                        <div className="space-y-0.5 col-span-2 border-t border-border/30 pt-2">
                          <span className="text-[10px] text-muted-foreground uppercase font-bold">Recurring Behavior</span>
                          <p className="text-foreground leading-relaxed">{moQuery.data.mo_analysis.recurring_behavior}</p>
                        </div>
                      </div>
                    </div>
                  )}

                  {summaryQuery.isLoading && <DetailSkeleton />}
                  {summaryQuery.error && (
                    <ErrorState 
                      title="Failed to compile summary" 
                      message={summaryQuery.error.message} 
                      onRetry={summaryQuery.refetch} 
                    />
                  )}
                  {summaryQuery.data && (
                    <div className="space-y-3 text-xs leading-relaxed text-muted-foreground border-t border-border/30 pt-4">
                      <div className="flex items-center space-x-1.5 text-xs font-bold text-primary tracking-wider uppercase mb-2">
                        <FileText size={14} />
                        <span>AI INVESTIGATIVE CASE DOSSIER</span>
                      </div>
                      {renderMarkdown(summaryQuery.data.summary)}
                    </div>
                  )}
                </div>
              )}

              {activeTab === "ai-insights" && (
                <div className="space-y-4 animate-in fade-in duration-200">
                  {insightsQuery.isLoading && <DetailSkeleton />}
                  {insightsQuery.error && (
                    <ErrorState 
                      title="Failed to compile insights" 
                      message={insightsQuery.error.message} 
                      onRetry={insightsQuery.refetch} 
                    />
                  )}
                  {insightsQuery.data && (
                    <div className="space-y-3 text-xs leading-relaxed text-muted-foreground">
                      {renderMarkdown(insightsQuery.data.insights)}
                    </div>
                  )}
                </div>
              )}

              {activeTab === "similar-cases" && (
                <div className="space-y-6 animate-in fade-in duration-200">
                  {similarQuery.isLoading && <DetailSkeleton />}
                  {similarQuery.error && (
                    <ErrorState 
                      title="Failed to compile similarity matching" 
                      message={similarQuery.error.message} 
                      onRetry={similarQuery.refetch} 
                    />
                  )}
                  {similarQuery.data && (
                    <>
                      {/* Similarity Explanation */}
                      <div className="rounded-xl border border-border bg-muted/10 p-4 space-y-3">
                        <div className="flex items-center space-x-1.5 text-xs font-bold text-primary tracking-wider uppercase border-b border-border/50 pb-2">
                          <Cpu size={12} className="animate-pulse" />
                          <span>AI COMPARATIVE SUMMARY</span>
                        </div>
                        <div className="text-xs leading-relaxed text-muted-foreground">
                          {renderMarkdown(similarQuery.data.explanation)}
                        </div>
                      </div>

                      {/* Matching Cases List */}
                      <div className="space-y-3">
                        <h4 className="text-[10px] font-bold tracking-widest text-muted-foreground uppercase">DETAILED LINK RELATIONSHIP ANALYSIS</h4>
                        <div className="space-y-3">
                          {similarQuery.data.cases.map((match, index) => (
                            <div key={index} className="rounded-lg border border-border bg-card p-4 space-y-3 shadow-sm hover:border-primary/30 transition-colors">
                              <div className="flex items-center justify-between">
                                <span className="font-mono font-bold text-xs text-primary">
                                  {match.fir.fir_number}
                                </span>
                                <div className="flex items-center space-x-2">
                                  <span className="text-[9px] font-mono text-muted-foreground bg-muted px-2 py-0.5 rounded border border-border">
                                    L2 Dist: {match.similarity_score.toFixed(3)}
                                  </span>
                                  <span className={`text-[9px] font-bold px-2 py-0.5 rounded border ${
                                    match.connection_strength >= 80 ? "bg-red-500/10 text-red-400 border-red-500/30" :
                                    match.connection_strength >= 50 ? "bg-orange-500/10 text-orange-400 border-orange-500/30" :
                                    "bg-blue-500/10 text-blue-400 border-blue-500/30"
                                  }`}>
                                    Strength: {match.connection_strength}%
                                  </span>
                                </div>
                              </div>
                              
                              <div>
                                <p className="font-semibold text-xs text-foreground">{match.fir.title}</p>
                                <p className="text-[10px] text-muted-foreground mt-0.5">Station: {match.fir.station_name} • Date: {match.fir.incident_date}</p>
                              </div>

                              {/* Shared badges */}
                              {match.shared_attributes && match.shared_attributes.length > 0 && (
                                <div className="flex flex-wrap gap-1">
                                  {match.shared_attributes.map((attr: string, i: number) => (
                                    <span key={i} className="px-1.5 py-0.5 rounded bg-primary/10 border border-primary/20 text-[8px] font-semibold text-primary">
                                      ✓ {attr}
                                    </span>
                                  ))}
                                </div>
                              )}

                              {/* Reasons card */}
                              {match.reasons && match.reasons.length > 0 && (
                                <div className="bg-muted/30 border border-border/50 rounded-lg p-2.5 text-[10px] leading-relaxed text-muted-foreground space-y-1">
                                  {match.reasons.map((r: string, i: number) => (
                                    <div key={i} className="flex items-start">
                                      <span className="text-primary mr-1 font-bold">•</span>
                                      <span>{r}</span>
                                    </div>
                                  ))}
                                </div>
                              )}

                              <span className={`inline-block px-1.5 py-0.5 rounded text-[9px] font-bold ${getStatusBadge(match.fir.status)}`}>
                                {match.fir.status}
                              </span>
                            </div>
                          ))}
                          {similarQuery.data.cases.length === 0 && (
                            <div className="text-center py-6 text-xs text-muted-foreground italic">No historical matches registered.</div>
                          )}
                        </div>
                      </div>
                    </>
                  )}
                </div>
              )}
            </div>
          )}
        </div>

        {/* Footer */}
        <div className="p-4 border-t border-border bg-muted/10 text-center text-[10px] text-muted-foreground font-mono">
          CONFIDENTIAL • LAW ENFORCEMENT INTERNAL RECORD ONLY
        </div>
      </div>

      {/* Offender profile drawer click trail */}
      <OffenderProfileDrawer
        suspectId={selectedSuspectId}
        onClose={() => setSelectedSuspectId(null)}
        onSelectSuspect={(id) => setSelectedSuspectId(id)}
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
    
    // Check disclaimer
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

export default FIRDrawer;
