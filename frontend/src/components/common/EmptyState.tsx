import React from "react";
import { Search } from "lucide-react";

interface EmptyStateProps {
  title?: string;
  message?: string;
}

export const EmptyState: React.FC<EmptyStateProps> = ({
  title = "No Records Found",
  message = "No items match your active filters or search terms. Try clearing parameters and searching again."
}) => {
  return (
    <div className="flex flex-col items-center justify-center p-12 border border-dashed border-border rounded-lg bg-card/20 text-center my-6 space-y-4 shadow-inner">
      <div className="w-12 h-12 rounded-full bg-muted flex items-center justify-center text-muted-foreground">
        <Search size={20} />
      </div>
      <div className="space-y-1">
        <h3 className="font-semibold text-base text-foreground">{title}</h3>
        <p className="text-sm text-muted-foreground max-w-sm mx-auto">{message}</p>
      </div>
    </div>
  );
};

export default EmptyState;
