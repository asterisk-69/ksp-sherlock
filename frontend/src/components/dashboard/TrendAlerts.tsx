import React from "react";
import { useQuery } from "@tanstack/react-query";
import { getTrendAlerts } from "../../api";
import { useNavigate } from "react-router-dom";
import { AlertCircle, AlertTriangle, Activity, TrendingUp, CheckCircle } from "lucide-react";

export const TrendAlerts: React.FC = () => {
  const navigate = useNavigate();
  const { data: alerts = [], isLoading, error } = useQuery({
    queryKey: ["trendAlerts"],
    queryFn: getTrendAlerts,
    refetchInterval: 60000, // Refresh alerts every minute
  });

  const getSeverityStyle = (severity: string) => {
    switch (severity) {
      case "CRITICAL":
        return {
          bg: "bg-red-500/10 border-red-500/30",
          text: "text-red-400",
          icon: <AlertCircle className="text-red-500 animate-pulse" size={18} />,
        };
      case "HIGH":
        return {
          bg: "bg-orange-500/10 border-orange-500/30",
          text: "text-orange-400",
          icon: <AlertTriangle className="text-orange-500" size={18} />,
        };
      case "MEDIUM":
        return {
          bg: "bg-amber-500/10 border-amber-500/30",
          text: "text-amber-400",
          icon: <TrendingUp className="text-amber-500" size={18} />,
        };
      default:
        return {
          bg: "bg-green-500/10 border-green-500/30",
          text: "text-green-400",
          icon: <CheckCircle className="text-green-500" size={18} />,
        };
    }
  };

  const getConfidenceBadge = (confidence: string) => {
    switch (confidence) {
      case "HIGH":
        return "bg-green-500/20 text-green-300 border border-green-500/30";
      case "MEDIUM":
        return "bg-amber-500/20 text-amber-300 border border-amber-500/30";
      default:
        return "bg-slate-500/20 text-slate-300 border border-slate-500/30";
    }
  };

  const handleAlertClick = (alert: any) => {
    const params = new URLSearchParams();
    if (alert.district_id) params.set("district_id", String(alert.district_id));
    if (alert.crime_type_id) params.set("crime_type_id", String(alert.crime_type_id));
    if (alert.station_id) params.set("station_id", String(alert.station_id));
    navigate(`/firs?${params.toString()}`);
  };

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between border-b border-border/50 pb-2">
        <h3 className="text-sm font-bold tracking-widest text-muted-foreground uppercase flex items-center space-x-2">
          <Activity size={14} className="text-primary animate-pulse" />
          <span>REAL-TIME EMERGING TREND ALERTS</span>
        </h3>
        <span className="text-[10px] text-muted-foreground font-mono">Live Feed Active</span>
      </div>

      {isLoading ? (
        <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
          {[1, 2, 3].map((i) => (
            <div key={i} className="h-28 rounded-xl border border-border bg-muted/20 animate-pulse"></div>
          ))}
        </div>
      ) : error ? (
        <div className="rounded-lg border border-red-500/20 bg-red-500/5 p-4 text-center text-xs text-red-400">
          Failed to retrieve anomaly intelligence alerts. Please check API connection.
        </div>
      ) : alerts.length === 0 ? (
        <div className="rounded-lg border border-dashed border-border bg-card/20 p-6 text-center text-xs text-muted-foreground">
          No significant crime surges detected across jurisdictions. Crime rates remain stable.
        </div>
      ) : (
        <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
          {alerts.map((alert, idx) => {
            const style = getSeverityStyle(alert.severity);
            return (
              <div
                key={idx}
                onClick={() => handleAlertClick(alert)}
                className={`rounded-xl border p-4 flex flex-col justify-between transition-all duration-300 hover:scale-[1.01] hover:shadow-lg cursor-pointer bg-card ${style.bg}`}
              >
                <div className="space-y-2">
                  <div className="flex items-center justify-between">
                    <div className="flex items-center space-x-1.5">
                      {style.icon}
                      <span className="font-bold text-xs text-foreground tracking-tight line-clamp-1">
                        {alert.title}
                      </span>
                    </div>
                    <span className={`text-[9px] font-bold px-1.5 py-0.5 rounded tracking-wider ${getConfidenceBadge(alert.confidence)}`}>
                      {alert.confidence} CONF
                    </span>
                  </div>

                  <p className="text-[11px] text-muted-foreground leading-relaxed line-clamp-3">
                    {alert.explanation}
                  </p>
                </div>

                <div className="flex items-center justify-between border-t border-border/30 pt-2 mt-3 text-[10px] text-muted-foreground font-mono">
                  <span>Pre-Month: <strong className="text-foreground">{alert.previous_count}</strong></span>
                  <span>Curr-Month: <strong className="text-foreground">{alert.current_count}</strong></span>
                  <span className={`${style.text} font-bold`}>+{alert.percentage_change}%</span>
                </div>
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
};

export default TrendAlerts;
