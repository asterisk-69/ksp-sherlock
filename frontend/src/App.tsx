import React from "react";
import { createBrowserRouter, RouterProvider } from "react-router-dom";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import MainLayout from "./layouts/MainLayout";
import Dashboard from "./pages/Dashboard";
import FIRExplorer from "./pages/FIRExplorer";
import DistrictAnalytics from "./pages/DistrictAnalytics";
import OfficerAnalytics from "./pages/OfficerAnalytics";
import CrimeTypeAnalytics from "./pages/CrimeTypeAnalytics";
import AICopilot from "./pages/AICopilot";
import NetworkAnalysis from "./pages/NetworkAnalysis";
import IntelligenceCenter from "./pages/IntelligenceCenter";

// Initialize TanStack Query Client
const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      refetchOnWindowFocus: false,
      retry: 1,
      staleTime: 5 * 60 * 1000, // 5 minutes
    },
  },
});

// Configure React Router Paths connecting to core analytics views
const router = createBrowserRouter([
  {
    path: "/",
    element: <MainLayout />,
    children: [
      {
        index: true,
        element: <Dashboard />,
      },
      {
        path: "firs",
        element: <FIRExplorer />,
      },
      {
        path: "districts",
        element: <DistrictAnalytics />,
      },
      {
        path: "officers",
        element: <OfficerAnalytics />,
      },
      {
        path: "crime-types",
        element: <CrimeTypeAnalytics />,
      },
      {
        path: "ai",
        element: <AICopilot />,
      },
      {
        path: "network",
        element: <NetworkAnalysis />,
      },
      {
        path: "intelligence",
        element: <IntelligenceCenter />,
      },
    ],
  },
]);



export const App: React.FC = () => {
  return (
    <QueryClientProvider client={queryClient}>
      <RouterProvider router={router} />
    </QueryClientProvider>
  );
};

export default App;
