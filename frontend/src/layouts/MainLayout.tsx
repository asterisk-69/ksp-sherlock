import React from "react";
import { Outlet } from "react-router-dom";
import Header from "../components/layout/Header";

export const MainLayout: React.FC = () => {
  return (
    <div className="min-h-screen flex flex-col bg-background text-foreground">
      {/* Top Header Navigation */}
      <Header />

      {/* Main Content Workspace */}
      <main className="flex-1 container max-w-7xl mx-auto px-4 py-8">
        <Outlet />
      </main>

      {/* Footer */}
      <footer className="border-t border-border bg-card/20 py-6 mt-auto">
        <div className="container max-w-7xl mx-auto px-4 flex flex-col md:flex-row items-center justify-between text-xs text-muted-foreground">
          <p>© {new Date().getFullYear()} KSP Insight Copilot. Designed for command center operations.</p>
          <div className="flex space-x-4 mt-2 md:mt-0">
            <a href="#" className="hover:underline">Documentation</a>
            <a href="#" className="hover:underline">API Reference</a>
            <a href="#" className="hover:underline">Support</a>
          </div>
        </div>
      </footer>
    </div>
  );
};

export default MainLayout;

