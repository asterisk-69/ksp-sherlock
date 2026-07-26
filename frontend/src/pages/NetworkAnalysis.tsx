import React, { useState, useEffect, useMemo } from "react";
import { useQuery } from "@tanstack/react-query";
import { getNetworkGraph } from "../api";
import ReactFlow, {
  MiniMap,
  Controls,
  Background,
  useNodesState,
  useEdgesState,
  Node,
  Edge,
  MarkerType
} from "reactflow";
import "reactflow/dist/style.css";
import { Search, Info, Share2, HelpCircle, UserCheck, RefreshCw } from "lucide-react";
import FIRDrawer from "../components/fir/FIRDrawer";
import OffenderProfileDrawer from "../components/suspect/OffenderProfileDrawer";

// Node colors mapping
const NODE_COLORS: Record<string, string> = {
  District: "#a855f7", // Purple
  "Police Station": "#3b82f6", // Blue
  Officer: "#06b6d4", // Cyan/Sky
  FIR: "#f97316", // Orange
  Suspect: "#ef4444", // Red
  Victim: "#22c55e", // Green
  Crime: "#eab308" // Amber/Yellow
};

export const NetworkAnalysis: React.FC = () => {
  const [searchTerm, setSearchTerm] = useState("");
  const [selectedNode, setSelectedNode] = useState<Node | null>(null);
  
  // Highlighting states
  const [activeNodeId, setActiveNodeId] = useState<string | null>(null);

  // Detailed drawers integration
  const [selectedFIRId, setSelectedFIRId] = useState<number | null>(null);
  const [selectedSuspectId, setSelectedSuspectId] = useState<number | null>(null);

  const { data: graphData, isLoading, error } = useQuery({
    queryKey: ["networkGraphData"],
    queryFn: () => getNetworkGraph(150), // Retrieve a rich representative set of 150 cases
  });

  const [nodes, setNodes] = useNodesState([]);
  const [edges, setEdges] = useEdgesState([]);


  // Calculate layout coordinates using a concentric radial clustering layout
  useEffect(() => {
    if (!graphData) return;

    const { nodes: rawNodes = [], edges: rawEdges = [] } = graphData;

    // Group nodes by type
    const nodesByType: Record<string, typeof rawNodes> = {};
    rawNodes.forEach((node: any) => {
      const type = node.type;
      if (!nodesByType[type]) nodesByType[type] = [];
      nodesByType[type].push(node);
    });

    // Radial ring radii settings
    const RING_RADII: Record<string, number> = {
      Crime: 60,
      District: 180,
      "Police Station": 340,
      Officer: 500,
      FIR: 700,
      Suspect: 880,
      Victim: 980
    };

    const calculatedNodes: Node[] = [];
    const centerX = 600;
    const centerY = 500;

    Object.entries(nodesByType).forEach(([type, nodeList]) => {
      const radius = RING_RADII[type] || 600;
      const count = nodeList.length;
      nodeList.forEach((node: any, idx: number) => {
        const angle = (idx * 2 * Math.PI) / count;
        const x = centerX + radius * Math.cos(angle);
        const y = centerY + radius * Math.sin(angle);

        calculatedNodes.push({
          id: node.id,
          type: "default",
          position: { x, y },
          data: {
            label: node.label,
            type: node.type,
            raw: node.data
          },
          style: {
            background: NODE_COLORS[node.type] || "#ffffff",
            color: "#ffffff",
            border: "1px solid rgba(255,255,255,0.25)",
            borderRadius: "8px",
            fontSize: "10px",
            fontWeight: "bold",
            padding: "5px 10px",
            width: 110,
            textAlign: "center",
            boxShadow: `0 4px 15px -3px ${NODE_COLORS[node.type]}40`,
            textShadow: "0 1px 2px rgba(0,0,0,0.8)"
          }
        });
      });
    });

    const calculatedEdges: Edge[] = rawEdges.map((edge: any, idx: number) => ({
      id: `edge_${idx}`,
      source: edge.source,
      target: edge.target,
      label: edge.relationship,
      type: "straight",
      markerEnd: {
        type: MarkerType.ArrowClosed,
        color: "#64748b",
        width: 10,
        height: 10
      },
      style: {
        stroke: "#64748b",
        strokeWidth: 1.2,
        opacity: 0.45
      },
      labelStyle: {
        fill: "#94a3b8",
        fontSize: 7,
        fontWeight: "bold",
        fontFamily: "monospace"
      }
    }));

    setNodes(calculatedNodes);
    setEdges(calculatedEdges);
  }, [graphData]);

  // Handle highlighted nodes/edges on selection
  const highlightedGraph = useMemo(() => {
    if (!activeNodeId) return { nodes, edges };

    // Find all directly connected nodes
    const connectedNodeIds = new Set<string>([activeNodeId]);
    const activeEdges = new Set<string>();

    edges.forEach((edge) => {
      if (edge.source === activeNodeId) {
        connectedNodeIds.add(edge.target);
        activeEdges.add(edge.id);
      } else if (edge.target === activeNodeId) {
        connectedNodeIds.add(edge.source);
        activeEdges.add(edge.id);
      }
    });

    // Style connected vs faded nodes
    const nextNodes = nodes.map((node) => {
      const isConnected = connectedNodeIds.has(node.id);
      return {
        ...node,
        style: {
          ...node.style,
          opacity: isConnected ? 1 : 0.15,
          border: node.id === activeNodeId ? "3px solid #ffffff" : node.style?.border,
          boxShadow: isConnected ? node.style?.boxShadow : "none"
        }
      };
    });

    // Style connected vs faded edges
    const nextEdges = edges.map((edge) => {
      const isConnected = activeEdges.has(edge.id);
      return {
        ...edge,
        style: {
          ...edge.style,
          stroke: isConnected ? "#38bdf8" : "#475569",
          strokeWidth: isConnected ? 2.5 : 1.0,
          opacity: isConnected ? 1.0 : 0.05
        },
        labelStyle: {
          ...edge.labelStyle,
          opacity: isConnected ? 1.0 : 0.05,
          fill: isConnected ? "#38bdf8" : "#475569"
        }
      };
    });

    return { nodes: nextNodes, edges: nextEdges };
  }, [nodes, edges, activeNodeId]);

  // Click handler for reactflow canvas node
  const onNodeClick = (_event: React.MouseEvent, node: Node) => {
    setSelectedNode(node);
    setActiveNodeId(node.id);
  };

  const onPaneClick = () => {
    setSelectedNode(null);
    setActiveNodeId(null);
  };

  // Perform search highlighting
  const handleSearchSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!searchTerm.trim()) {
      setActiveNodeId(null);
      setSelectedNode(null);
      return;
    }

    const matchedNode = nodes.find(
      (node) =>
        node.data.label.toLowerCase().includes(searchTerm.toLowerCase()) ||
        node.id.toLowerCase() === searchTerm.toLowerCase()
    );

    if (matchedNode) {
      setSelectedNode(matchedNode);
      setActiveNodeId(matchedNode.id);
    } else {
      setActiveNodeId(null);
      setSelectedNode(null);
    }
  };

  // Extract quick connection stats for side panel
  const currentConnectedDetails = useMemo(() => {
    if (!selectedNode || !graphData) return [];
    const connected: { id: string; label: string; type: string }[] = [];
    
    graphData.edges.forEach((edge: any) => {
      if (edge.source === selectedNode.id) {
        const found = graphData.nodes.find((n: any) => n.id === edge.target);
        if (found) connected.push(found);
      } else if (edge.target === selectedNode.id) {
        const found = graphData.nodes.find((n: any) => n.id === edge.source);
        if (found) connected.push(found);
      }
    });
    return connected;
  }, [selectedNode, graphData]);

  const handleOpenProfileDrawer = () => {
    if (!selectedNode) return;
    const rawId = selectedNode.data.raw.id;
    if (selectedNode.data.type === "FIR") {
      setSelectedFIRId(rawId);
    } else if (selectedNode.data.type === "Suspect") {
      setSelectedSuspectId(rawId);
    }
  };

  return (
    <div className="space-y-6 h-[calc(100vh-140px)] flex flex-col relative select-none animate-in fade-in duration-500">
      {/* Title Header Bar */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 border-b border-border/50 pb-4">
        <div>
          <h1 className="text-3xl font-extrabold tracking-tight bg-gradient-to-r from-foreground to-muted-foreground bg-clip-text text-transparent">
            CRIMINAL INTELLIGENCE LINK NETWORK
          </h1>
          <p className="text-sm text-muted-foreground">
            Map relationships across suspects, victims, investigating officers, local police jurisdictions, and incident reports.
          </p>
        </div>

        {/* Node search bar */}
        <form onSubmit={handleSearchSubmit} className="flex items-center space-x-2">
          <div className="relative">
            <Search className="absolute left-3 top-2.5 h-4 w-4 text-muted-foreground" />
            <input
              type="text"
              placeholder="Search Name or FIR #..."
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              className="w-56 pl-9 pr-4 py-2 text-xs bg-muted/40 border border-border rounded-lg focus:outline-none focus:ring-1 focus:ring-primary focus:border-primary text-foreground"
            />
          </div>
          <button
            type="submit"
            className="px-3 py-2 text-xs font-semibold rounded-lg bg-primary hover:bg-primary/90 text-primary-foreground transition-colors"
          >
            Highlight
          </button>
        </form>
      </div>

      {/* Main Graph Split Pane */}
      <div className="flex-1 flex flex-col lg:flex-row gap-6 overflow-hidden">
        {/* Node Legend Panel */}
        <div className="lg:w-48 bg-card border border-border rounded-xl p-4 flex flex-col justify-between space-y-4 shadow-md select-none">
          <div className="space-y-3">
            <h4 className="text-xs font-black tracking-widest text-muted-foreground uppercase flex items-center space-x-1.5">
              <Share2 size={12} className="text-primary" />
              <span>NODE ENTITIES</span>
            </h4>
            <div className="space-y-2.5 text-xs">
              {Object.entries(NODE_COLORS).map(([type, color]) => (
                <div key={type} className="flex items-center space-x-2">
                  <span
                    className="w-3.5 h-3.5 rounded-md border border-white/10"
                    style={{ backgroundColor: color }}
                  ></span>
                  <span className="text-muted-foreground font-semibold">{type}</span>
                </div>
              ))}
            </div>
          </div>

          <div className="rounded-lg bg-muted/20 p-3 text-[10px] text-muted-foreground leading-relaxed flex items-start space-x-1.5 border border-border/50">
            <Info size={14} className="text-primary shrink-0 mt-0.5" />
            <span>Click any node to visual highlight connection paths and view dossier details.</span>
          </div>
        </div>

        {/* Visualizer Canvas Canvas */}
        <div className="flex-1 border border-border bg-muted/5 rounded-xl overflow-hidden shadow-inner relative min-h-[400px]">
          {isLoading ? (
            <div className="absolute inset-0 flex flex-col items-center justify-center space-y-3 bg-card/50 z-20 animate-pulse">
              <RefreshCw className="animate-spin text-primary" size={24} />
              <span className="text-xs font-mono text-muted-foreground">Plotting Concentric Network Matrices...</span>
            </div>
          ) : error ? (
            <div className="absolute inset-0 flex items-center justify-center text-xs text-red-400 bg-card/85 z-20">
              Failed to load criminal link analysis network data.
            </div>
          ) : (
            <ReactFlow
              nodes={highlightedGraph.nodes}
              edges={highlightedGraph.edges}
              onNodeClick={onNodeClick}
              onPaneClick={onPaneClick}
              fitView
              attributionPosition="bottom-left"
            >
              <Background color="#334155" gap={24} size={1} />
              <Controls className="bg-card border-border text-foreground fill-foreground" />
              <MiniMap
                nodeColor={(node) => NODE_COLORS[node.data.type] || "#ffffff"}
                className="bg-card border border-border shadow-2xl rounded-xl overflow-hidden"
                maskColor="rgba(15, 23, 42, 0.6)"
              />
            </ReactFlow>
          )}
        </div>

        {/* Dynamic Detail Side Drawer */}
        {selectedNode && (
          <div className="w-full lg:w-72 bg-card border border-border rounded-xl p-5 flex flex-col justify-between shadow-md space-y-4 overflow-y-auto animate-in fade-in duration-200">
            <div className="space-y-4">
              <div className="flex justify-between items-start border-b border-border/50 pb-2">
                <div>
                  <span
                    className="text-[9px] font-bold px-1.5 py-0.5 rounded text-white"
                    style={{ backgroundColor: NODE_COLORS[selectedNode.data.type] }}
                  >
                    {selectedNode.data.type}
                  </span>
                  <h4 className="text-base font-black text-foreground mt-1 truncate max-w-[200px]">
                    {selectedNode.data.label}
                  </h4>
                </div>
                <button
                  onClick={onPaneClick}
                  className="text-xs text-muted-foreground hover:text-foreground hover:bg-muted p-1 rounded"
                >
                  Clear
                </button>
              </div>

              {/* Connected entities list */}
              <div className="space-y-1">
                <p className="text-[10px] text-muted-foreground uppercase font-bold">Total Relationships</p>
                <p className="text-sm font-semibold text-foreground">{currentConnectedDetails.length} links</p>
              </div>

              {/* Node statistics depending on entity type */}
              <div className="space-y-2">
                <p className="text-[10px] text-muted-foreground uppercase font-bold">Dossier Details</p>
                <div className="rounded-lg bg-muted/20 border border-border/50 p-3 text-xs leading-relaxed space-y-1 text-muted-foreground">
                  {selectedNode.data.type === "FIR" && (
                    <>
                      <p>Title: <strong className="text-foreground">{selectedNode.data.raw.title}</strong></p>
                      <p>Status: <strong className="text-foreground">{selectedNode.data.raw.status}</strong></p>
                      <p>Incident: <strong className="text-foreground">{selectedNode.data.raw.date}</strong></p>
                    </>
                  )}
                  {selectedNode.data.type === "Suspect" && (
                    <>
                      <p>Gender: <strong className="text-foreground">{selectedNode.data.raw.gender}</strong></p>
                      <p>Age: <strong className="text-foreground">{selectedNode.data.raw.age || "N/A"}</strong></p>
                      <p>Status: <strong className="text-foreground">{selectedNode.data.raw.status}</strong></p>
                    </>
                  )}
                  {selectedNode.data.type === "Officer" && (
                    <>
                      <p>Rank: <strong className="text-foreground">{selectedNode.data.raw.rank}</strong></p>
                      <p>Badge: <strong className="text-foreground font-mono">{selectedNode.data.raw.badge}</strong></p>
                    </>
                  )}
                  {selectedNode.data.type === "Police Station" && (
                    <>
                      <p>District: <strong className="text-foreground">{selectedNode.data.raw.district}</strong></p>
                    </>
                  )}
                  {selectedNode.data.type === "Crime" && (
                    <>
                      <p>Category: <strong className="text-foreground">{selectedNode.data.raw.category}</strong></p>
                    </>
                  )}
                  {selectedNode.data.type === "District" && (
                    <>
                      <p>ID Code: <strong className="text-foreground">DIS-{selectedNode.data.raw.id}</strong></p>
                    </>
                  )}
                  {selectedNode.data.type === "Victim" && (
                    <>
                      <p>Gender: <strong className="text-foreground">{selectedNode.data.raw.gender}</strong></p>
                      <p>Age: <strong className="text-foreground">{selectedNode.data.raw.age || "N/A"}</strong></p>
                    </>
                  )}
                </div>
              </div>

              {/* Connected paths listing */}
              <div className="space-y-2">
                <p className="text-[10px] text-muted-foreground uppercase font-bold">Linked Entities</p>
                <div className="max-h-40 overflow-y-auto space-y-1.5 pr-1">
                  {currentConnectedDetails.map((node) => (
                    <div
                      key={node.id}
                      onClick={() => {
                        const nextNode = nodes.find((n) => n.id === node.id);
                        if (nextNode) {
                          setSelectedNode(nextNode);
                          setActiveNodeId(nextNode.id);
                        }
                      }}
                      className="p-1.5 rounded border border-border/40 hover:border-primary/50 bg-card hover:bg-muted/10 text-[10px] flex items-center justify-between cursor-pointer transition-all duration-150"
                    >
                      <span className="text-foreground font-medium truncate max-w-[130px]">{node.label}</span>
                      <span
                        className="text-[8px] font-bold px-1 py-0.2 rounded text-white"
                        style={{ backgroundColor: NODE_COLORS[node.type] }}
                      >
                        {node.type.split(" ")[0]}
                      </span>
                    </div>
                  ))}
                </div>
              </div>
            </div>

            {/* Quick stats button for detailed profile */}
            {(selectedNode.data.type === "FIR" || selectedNode.data.type === "Suspect") && (
              <button
                onClick={handleOpenProfileDrawer}
                className="w-full py-2 text-xs font-bold rounded-lg border border-primary text-primary hover:bg-primary hover:text-primary-foreground flex items-center justify-center space-x-1.5 transition-all duration-200"
              >
                {selectedNode.data.type === "Suspect" ? (
                  <>
                    <UserCheck size={14} />
                    <span>Open Intel Profile</span>
                  </>
                ) : (
                  <>
                    <HelpCircle size={14} />
                    <span>Open Case File</span>
                  </>
                )}
              </button>
            )}
          </div>
        )}
      </div>

      {/* Slide-in details Drawer */}
      <FIRDrawer
        firId={selectedFIRId}
        onClose={() => setSelectedFIRId(null)}
      />

      <OffenderProfileDrawer
        suspectId={selectedSuspectId}
        onClose={() => setSelectedSuspectId(null)}
        onSelectSuspect={(id) => setSelectedSuspectId(id)}
      />
    </div>
  );
};

export default NetworkAnalysis;
