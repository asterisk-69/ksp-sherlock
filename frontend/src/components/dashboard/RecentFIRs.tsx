import React from "react";
import { DashboardRecentFIR } from "../../types/dashboard";
import { Eye, Calendar, MapPin } from "lucide-react";

interface RecentFIRsProps {
  firs: DashboardRecentFIR[];
  onSelectFIR: (id: number) => void;
}

export const RecentFIRs: React.FC<RecentFIRsProps> = ({ firs, onSelectFIR }) => {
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
    <div className="rounded-xl border border-border bg-card overflow-hidden shadow-md">
      <div className="p-5 border-b border-border flex items-center justify-between">
        <h3 className="font-bold text-sm tracking-wider text-foreground">RECENT CASES FEED</h3>
        <span className="text-[10px] text-muted-foreground font-mono">UPDATED REAL-TIME</span>
      </div>
      <div className="overflow-x-auto">
        <table className="w-full text-left border-collapse">
          <thead>
            <tr className="border-b border-border bg-muted/20 text-xs text-muted-foreground uppercase font-bold">
              <th className="p-4">FIR Number</th>
              <th className="p-4">Incident Details</th>
              <th className="p-4">Location</th>
              <th className="p-4">Status</th>
              <th className="p-4 text-right">Actions</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-border text-sm">
            {firs.map((fir) => (
              <tr 
                key={fir.id} 
                className="hover:bg-muted/10 transition-colors group cursor-pointer"
                onClick={() => onSelectFIR(fir.id)}
              >
                <td className="p-4 font-mono font-bold text-xs text-primary">{fir.fir_number}</td>
                <td className="p-4">
                  <div className="space-y-0.5">
                    <p className="font-medium text-foreground max-w-xs truncate">{fir.title}</p>
                    <span className="text-[10px] text-muted-foreground flex items-center space-x-1">
                      <Calendar size={10} className="mr-1" />
                      {fir.incident_date}
                    </span>
                  </div>
                </td>
                <td className="p-4">
                  <div className="space-y-0.5 text-xs">
                    <p className="text-foreground">{fir.station}</p>
                    <span className="text-muted-foreground flex items-center text-[10px]">
                      <MapPin size={10} className="mr-0.5 text-muted-foreground/75" />
                      {fir.district}
                    </span>
                  </div>
                </td>
                <td className="p-4">
                  <span className={`inline-flex items-center px-2 py-0.5 rounded text-xs font-semibold border ${getStatusBadge(fir.status)}`}>
                    {fir.status}
                  </span>
                </td>
                <td className="p-4 text-right">
                  <button
                    onClick={(e) => {
                      e.stopPropagation();
                      onSelectFIR(fir.id);
                    }}
                    className="p-1.5 rounded border border-border bg-muted/40 hover:bg-primary hover:text-primary-foreground text-muted-foreground hover:border-primary transition-all duration-200"
                    title="View case details"
                  >
                    <Eye size={14} />
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
};

export default RecentFIRs;
