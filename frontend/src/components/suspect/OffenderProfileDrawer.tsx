import React from "react";
import { useQuery } from "@tanstack/react-query";
import { getSuspectDetail } from "../../api";
import { X, Calendar, MapPin, Shield, Users, Landmark, UserMinus } from "lucide-react";

interface OffenderProfileDrawerProps {
  suspectId: number | null;
  onClose: () => void;
  onSelectSuspect?: (id: number) => void;
}

export const OffenderProfileDrawer: React.FC<OffenderProfileDrawerProps> = ({
  suspectId,
  onClose,
  onSelectSuspect,
}) => {
  const { data: suspect, isLoading, error } = useQuery({
    queryKey: ["suspectDetail", suspectId],
    queryFn: () => getSuspectDetail(suspectId!),
    enabled: suspectId !== null,
  });

  if (suspectId === null) return null;

  const getRiskLevelBadge = (level: string) => {
    switch (level) {
      case "CRITICAL":
        return "bg-red-500/10 text-red-400 border-red-500/30";
      case "HIGH":
        return "bg-orange-500/10 text-orange-400 border-orange-500/30";
      case "MEDIUM":
        return "bg-amber-500/10 text-amber-400 border-amber-500/30";
      default:
        return "bg-green-500/10 text-green-400 border-green-500/30";
    }
  };

  const getRiskLevelColor = (level: string) => {
    switch (level) {
      case "CRITICAL":
        return "text-red-500";
      case "HIGH":
        return "text-orange-500";
      case "MEDIUM":
        return "text-amber-500";
      default:
        return "text-green-500";
    }
  };

  const getStatusBadge = (status: string) => {
    switch (status) {
      case "Arrested":
        return "bg-green-500/10 text-green-400 border-green-500/20";
      case "Absconding":
        return "bg-red-500/10 text-red-400 border-red-500/20";
      default:
        return "bg-amber-500/10 text-amber-400 border-amber-500/20";
    }
  };

  return (
    <div className="fixed inset-0 z-50 flex justify-end bg-background/80 backdrop-blur-sm transition-opacity duration-300">
      {/* Backdrop Closer */}
      <div className="absolute inset-0" onClick={onClose}></div>

      {/* Drawer Body */}
      <div className="relative w-full max-w-xl h-full bg-card border-l border-border shadow-2xl flex flex-col z-10 animate-in slide-in-from-right duration-300">
        {/* Header */}
        <div className="p-6 border-b border-border flex items-center justify-between bg-muted/20">
          <div>
            <span className="text-[10px] font-bold text-primary tracking-widest uppercase">CRIMINAL INTEL RISK PROFILE</span>
            <h2 className="text-xl font-extrabold tracking-tight mt-1 text-foreground flex items-center space-x-2">
              <span>{suspect?.name || "Loading suspect..."}</span>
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
          {isLoading ? (
            <div className="space-y-4 animate-pulse">
              <div className="h-20 bg-muted/60 rounded-xl"></div>
              <div className="h-32 bg-muted/60 rounded-xl"></div>
              <div className="h-48 bg-muted/60 rounded-xl"></div>
            </div>
          ) : error ? (
            <div className="text-center py-8 text-red-400">
              <p>Failed to load offender intelligence telemetry.</p>
              <span className="text-xs text-muted-foreground">{(error as any).message}</span>
            </div>
          ) : suspect ? (
            <div className="space-y-6">
              {/* Demographics & Risk Overview Card */}
              <div className="rounded-xl border border-border bg-muted/10 p-5 grid gap-4 grid-cols-2">
                <div>
                  <p className="text-[10px] text-muted-foreground uppercase font-bold">Age / Gender</p>
                  <p className="text-sm font-semibold text-foreground mt-0.5">
                    {suspect.age || "Unknown Age"} / {suspect.gender}
                  </p>
                </div>
                <div>
                  <p className="text-[10px] text-muted-foreground uppercase font-bold">Status</p>
                  <span className={`inline-block px-2 py-0.5 mt-1 rounded text-xs border font-semibold ${getStatusBadge(suspect.status)}`}>
                    {suspect.status}
                  </span>
                </div>

                {/* Score panel */}
                <div className="col-span-2 border-t border-border/50 pt-3 flex items-center justify-between">
                  <div className="space-y-1">
                    <p className="text-[10px] text-muted-foreground uppercase font-bold">Criminal Risk Index</p>
                    <div className="flex items-baseline space-x-2">
                      <span className={`text-3xl font-black ${getRiskLevelColor(suspect.risk_level)}`}>
                        {suspect.risk_score}
                      </span>
                      <span className="text-xs text-muted-foreground font-mono">/ 100</span>
                    </div>
                  </div>
                  <span className={`px-3 py-1 rounded-full text-xs font-black border tracking-wider ${getRiskLevelBadge(suspect.risk_level)}`}>
                    {suspect.risk_level} RISK
                  </span>
                </div>
              </div>

              {/* Crime category distribution */}
              <div className="space-y-3">
                <h4 className="text-xs font-bold tracking-widest text-muted-foreground uppercase flex items-center space-x-2">
                  <Shield size={12} className="text-primary" />
                  <span>CRIME PROFILE MIX</span>
                </h4>
                <div className="rounded-lg border border-border bg-card p-4 space-y-3">
                  {(suspect.crime_category_distribution || []).map((item: any, i: number) => {
                    const maxVal = Math.max(...(suspect.crime_category_distribution || []).map((d: any) => d.count)) || 1;
                    const widthPercent = (item.count / maxVal) * 100;
                    return (
                      <div key={i} className="space-y-1">
                        <div className="flex justify-between text-xs">
                          <span className="text-foreground font-medium">{item.category}</span>
                          <span className="text-muted-foreground font-semibold">{item.count} case(s)</span>
                        </div>
                        <div className="h-2 bg-muted/60 rounded-full overflow-hidden">
                          <div
                            className="h-full bg-primary rounded-full transition-all duration-500"
                            style={{ width: `${widthPercent}%` }}
                          ></div>
                        </div>
                      </div>
                    );
                  })}
                  {(suspect.crime_category_distribution || []).length === 0 && (
                    <p className="text-xs text-muted-foreground italic text-center py-2">No crime types classified.</p>
                  )}
                </div>
              </div>

              {/* District history list */}
              <div className="space-y-3">
                <h4 className="text-xs font-bold tracking-widest text-muted-foreground uppercase flex items-center space-x-2">
                  <Landmark size={12} className="text-primary" />
                  <span>OPERATIONAL DISTRICT ZONES ({(suspect.districts || []).length})</span>
                </h4>
                <div className="flex flex-wrap gap-2">
                  {(suspect.districts || []).map((d: string, i: number) => (
                    <span key={i} className="px-2.5 py-1 rounded-md text-xs font-medium border border-border bg-muted/30 text-foreground flex items-center space-x-1">
                      <MapPin size={10} className="text-primary" />
                      <span>{d}</span>
                    </span>
                  ))}
                  {(suspect.districts || []).length === 0 && (
                    <p className="text-xs text-muted-foreground italic">No district history logged.</p>
                  )}
                </div>
              </div>

              {/* Known associates clickable list */}
              <div className="space-y-3">
                <h4 className="text-xs font-bold tracking-widest text-muted-foreground uppercase flex items-center space-x-2">
                  <Users size={12} className="text-primary" />
                  <span>KNOWN ASSOCIATES ({(suspect.known_associates || []).length})</span>
                </h4>
                {(suspect.known_associates || []).length > 0 ? (
                  <div className="grid gap-2 grid-cols-2">
                    {(suspect.known_associates || []).map((cs: any) => (
                      <div
                        key={cs.id}
                        onClick={() => onSelectSuspect ? onSelectSuspect(cs.id) : null}
                        className={`rounded-lg border border-border bg-card p-3 text-xs flex flex-col justify-between hover:border-primary/50 transition-colors ${onSelectSuspect ? "cursor-pointer" : ""}`}
                      >
                        <span className="font-semibold text-foreground hover:text-primary">{cs.name}</span>
                        <span className="text-[10px] text-muted-foreground mt-1 font-mono">Status: {cs.status}</span>
                      </div>
                    ))}
                  </div>
                ) : (
                  <div className="rounded-lg border border-dashed border-border bg-card/10 p-3 text-center text-xs text-muted-foreground flex items-center justify-center space-x-1.5">
                    <UserMinus size={14} />
                    <span>No known active co-suspect associations.</span>
                  </div>
                )}
              </div>

              {/* Chronological timelines */}
              <div className="space-y-4">
                <h4 className="text-xs font-bold tracking-widest text-muted-foreground uppercase flex items-center space-x-2">
                  <Calendar size={12} className="text-primary" />
                  <span>OFFENSE TIMELINE ({suspect.total_firs})</span>
                </h4>

                <div className="relative border-l border-border pl-4 space-y-6 ml-2">
                  {(suspect.timeline || []).map((fir: any, idx: number) => (
                    <div key={idx} className="relative">
                      {/* Timeline dot */}
                      <div className="absolute -left-[21px] mt-1.5 w-2.5 h-2.5 rounded-full bg-primary ring-4 ring-card"></div>

                      <div className="space-y-1">
                        <div className="flex items-center justify-between text-xs">
                          <span className="font-mono font-bold text-primary">{fir.fir_number}</span>
                          <span className="text-[10px] text-muted-foreground font-mono">{fir.incident_date}</span>
                        </div>
                        <h5 className="text-xs font-bold text-foreground">{fir.title}</h5>
                        <p className="text-[10px] text-muted-foreground leading-relaxed">
                          Jurisdiction: {fir.station} ({fir.district}) <br />
                          Officer: {fir.officer_name} • Status: <span className="font-medium text-foreground">{fir.status}</span>
                        </p>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            </div>
          ) : (
            <div className="text-center py-6 text-xs text-muted-foreground">Select a suspect to view profiling.</div>
          )}
        </div>

        {/* Footer */}
        <div className="p-4 border-t border-border bg-muted/10 text-center text-[10px] text-muted-foreground font-mono">
          KSP DATA CONTEXT • RESTRICTED INFORMATION DIVISION
        </div>
      </div>
    </div>
  );
};

export default OffenderProfileDrawer;
