import React from "react";
import { AlertOctagon, RotateCw } from "lucide-react";

interface ErrorStateProps {
  title?: string;
  message?: string;
  onRetry?: () => void;
}

export const ErrorState: React.FC<ErrorStateProps> = ({
  title = "Connection Error",
  message = "Failed to retrieve telemetry logs. Please verify the API endpoint server is active.",
  onRetry
}) => {
  return (
    <div className="flex flex-col items-center justify-center p-8 border border-destructive/20 rounded-lg bg-destructive/5 max-w-md mx-auto text-center my-6 space-y-4 shadow-lg backdrop-blur-sm">
      <div className="w-12 h-12 rounded-full bg-destructive/10 flex items-center justify-center text-destructive">
        <AlertOctagon size={24} />
      </div>
      <div className="space-y-1">
        <h3 className="font-semibold text-lg text-foreground">{title}</h3>
        <p className="text-sm text-muted-foreground">{message}</p>
      </div>
      {onRetry && (
        <button
          onClick={onRetry}
          className="flex items-center space-x-2 text-xs font-semibold px-4 py-2 rounded bg-destructive text-destructive-foreground hover:bg-destructive/90 transition-colors"
        >
          <RotateCw size={14} className="animate-spin-hover" />
          <span>Retry Request</span>
        </button>
      )}
    </div>
  );
};

export default ErrorState;
