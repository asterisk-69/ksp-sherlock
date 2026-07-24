import React from "react";
import { Shield, CheckCircle, Users, Landmark } from "lucide-react";
import { DashboardSummaryResponse } from "../../types/dashboard";

interface KPICardsProps {
  summary: DashboardSummaryResponse;
}

export const KPICards: React.FC<KPICardsProps> = ({ summary }) => {
  const solvedCount = (summary.status_counts["Chargesheeted"] || 0) + (summary.status_counts["Closed"] || 0);
  const solveRate = summary.total_firs > 0 ? ((solvedCount / summary.total_firs) * 100).toFixed(1) : "0.0";

  const cards = [
    {
      title: "Total Registered FIRs",
      value: summary.total_firs.toLocaleString(),
      icon: <Shield className="text-blue-400" size={22} />,
      gradient: "from-blue-500/10 to-indigo-500/5 border-blue-500/20 text-blue-100",
      description: "Cases registered across all stations",
    },
    {
      title: "Overall Solve Rate",
      value: `${solveRate}%`,
      icon: <CheckCircle className="text-green-400" size={22} />,
      gradient: "from-green-500/10 to-emerald-500/5 border-green-500/20 text-green-100",
      description: `${solvedCount.toLocaleString()} solved (Closed/Chargesheeted)`,
    },
    {
      title: "Active Stations",
      value: summary.total_police_stations.toLocaleString(),
      icon: <Landmark className="text-purple-400" size={22} />,
      gradient: "from-purple-500/10 to-pink-500/5 border-purple-500/20 text-purple-100",
      description: `Covering ${summary.total_districts} police districts`,
    },
    {
      title: "Deployable Force",
      value: summary.total_officers.toLocaleString(),
      icon: <Users className="text-teal-400" size={22} />,
      gradient: "from-teal-500/10 to-cyan-500/5 border-teal-500/20 text-teal-100",
      description: `${(summary.total_officers / summary.total_police_stations).toFixed(1)} avg officers per station`,
    },
  ];

  return (
    <div className="grid gap-6 sm:grid-cols-2 lg:grid-cols-4">
      {cards.map((card, idx) => (
        <div
          key={idx}
          className={`rounded-xl border bg-card p-6 shadow-md hover:-translate-y-1 hover:shadow-primary/10 hover:border-primary/30 transition-all duration-300 bg-gradient-to-br ${card.gradient}`}
        >
          <div className="flex items-center justify-between">
            <h3 className="text-xs font-bold tracking-widest text-muted-foreground uppercase">{card.title}</h3>
            {card.icon}
          </div>
          <div className="mt-4 space-y-1">
            <span className="text-3xl font-extrabold tracking-tight">{card.value}</span>
            <p className="text-[11px] text-muted-foreground">{card.description}</p>
          </div>
        </div>
      ))}
    </div>
  );
};
export default KPICards;
