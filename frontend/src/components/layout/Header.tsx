import React from "react";
import { Link, useLocation } from "react-router-dom";
import { Shield, LayoutDashboard, FileText, Map, Users, Sparkles, Share2, Terminal } from "lucide-react";

export const Header: React.FC = () => {
  const location = useLocation();

  const navItems = [
    { label: "Dashboard", path: "/", icon: <LayoutDashboard size={16} /> },
    { label: "Intelligence Center", path: "/intelligence", icon: <Terminal size={16} className="text-primary animate-pulse" /> },
    { label: "FIR Explorer", path: "/firs", icon: <FileText size={16} /> },
    { label: "Link Network", path: "/network", icon: <Share2 size={16} /> },
    { label: "District Analytics", path: "/districts", icon: <Map size={16} /> },
    { label: "Officer Directory", path: "/officers", icon: <Users size={16} /> },
    { label: "Crime Categories", path: "/crime-types", icon: <Shield size={16} /> },
    { label: "AI Copilot", path: "/ai", icon: <Sparkles size={16} /> },
  ];



  return (
    <header className="border-b border-border bg-card/60 backdrop-blur sticky top-0 z-50 shadow-sm">
      <div className="container max-w-7xl mx-auto px-4 h-16 flex items-center justify-between">
        <div className="flex items-center space-x-2">
          <div className="w-8 h-8 rounded bg-primary flex items-center justify-center text-primary-foreground font-bold shadow-lg shadow-primary/20">
            K
          </div>
          <span className="font-bold text-lg tracking-wider bg-gradient-to-r from-primary to-blue-400 bg-clip-text text-transparent">
            KSP INSIGHT COPILOT
          </span>
        </div>

        <nav className="hidden lg:flex space-x-6 h-full items-center">
          {navItems.map((item) => {
            const isActive = location.pathname === item.path || 
              (item.path !== "/" && location.pathname.startsWith(item.path));
            return (
              <Link
                key={item.path}
                to={item.path}
                className={`flex items-center space-x-2 text-sm font-medium transition-colors hover:text-primary ${
                  isActive ? "text-primary border-b-2 border-primary h-full px-1 flex items-center" : "text-muted-foreground"
                }`}
              >
                {item.icon}
                <span>{item.label}</span>
              </Link>
            );
          })}
        </nav>

        <div className="flex items-center space-x-3">
          <span className="text-[10px] font-bold tracking-widest px-2.5 py-1 rounded bg-red-500/10 border border-red-500/20 text-red-400 uppercase">
            Live Feed
          </span>
        </div>
      </div>
      {/* Mobile navigation bar */}
      <div className="lg:hidden border-t border-border bg-card/85 flex justify-around py-2">
        {navItems.map((item) => {
          const isActive = location.pathname === item.path || 
            (item.path !== "/" && location.pathname.startsWith(item.path));
          return (
            <Link
              key={item.path}
              to={item.path}
              className={`flex flex-col items-center space-y-0.5 text-[10px] font-medium transition-colors ${
                isActive ? "text-primary" : "text-muted-foreground"
              }`}
            >
              {item.icon}
              <span>{item.label.split(" ")[0]}</span>
            </Link>
          );
        })}
      </div>
    </header>
  );
};

export default Header;
