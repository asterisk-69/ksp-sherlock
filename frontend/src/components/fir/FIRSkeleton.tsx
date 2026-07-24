import React from "react";
import { TableSkeleton } from "../common/LoadingSkeleton";

export const FIRSkeleton: React.FC = () => {
  return (
    <div className="space-y-6">
      {/* Skeleton for the Filters panel */}
      <div className="h-32 bg-card border border-border rounded-xl animate-pulse"></div>
      {/* Skeleton for the table */}
      <TableSkeleton rows={8} />
    </div>
  );
};

export default FIRSkeleton;
