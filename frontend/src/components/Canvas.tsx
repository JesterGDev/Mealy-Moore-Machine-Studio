import { useEffect } from "react";
import {
  Background,
  BaseEdge,
  Controls,
  EdgeLabelRenderer,
  Handle,
  MarkerType,
  Position,
  ReactFlow,
  useNodesState,
  type Connection,
  type Edge,
  type EdgeProps,
  type Node,
  type NodeProps,
} from "@xyflow/react";
import type { Machine } from "../types/fsm";

type StateData = { name: string; output?: string; initial: boolean };

function StateNode({ data }: NodeProps<Node<StateData>>) {
  return (
    <div className={`state ${data.initial ? "initial" : ""}`}>
      <Handle type="target" position={Position.Left} />
      <strong>{data.name}</strong>
      {data.output !== undefined && <span>/ {data.output || "?"}</span>}
      {data.initial && <em>start</em>}
      <Handle type="source" position={Position.Right} />
    </div>
  );
}

// Curved edge, so A->B and B->A do not overlap, with a loop for A->A.
function TransitionEdge(p: EdgeProps) {
  let path: string;
  let x: number;
  let y: number;
  if (p.source === p.target) {
    const { sourceX: sx, sourceY: sy, targetX: tx } = p;
    path = `M ${sx} ${sy} C ${sx + 60} ${sy - 110}, ${tx - 60} ${sy - 110}, ${tx} ${sy}`;
    x = (sx + tx) / 2;
    y = sy - 85;
  } else {
    const dx = p.targetX - p.sourceX;
    const dy = p.targetY - p.sourceY;
    const len = Math.hypot(dx, dy) || 1;
    const cx = (p.sourceX + p.targetX) / 2 + (dy / len) * 70;
    const cy = (p.sourceY + p.targetY) / 2 - (dx / len) * 70;
    path = `M ${p.sourceX} ${p.sourceY} Q ${cx} ${cy} ${p.targetX} ${p.targetY}`;
    x = (p.sourceX + 2 * cx + p.targetX) / 4;
    y = (p.sourceY + 2 * cy + p.targetY) / 4;
  }
  return (
    <>
      <BaseEdge path={path} markerEnd={p.markerEnd} />
      <EdgeLabelRenderer>
        <div
          className="edge-label"
          style={{ transform: `translate(-50%, -50%) translate(${x}px, ${y}px)` }}
        >
          {String(p.label)}
        </div>
      </EdgeLabelRenderer>
    </>
  );
}

const nodeTypes = { state: StateNode };
const edgeTypes = { transition: TransitionEdge };

interface Props {
  machine: Machine;
  onConnect: (from: string, to: string) => void;
  onMove: (id: string, position: { x: number; y: number }) => void;
}

export default function Canvas({ machine, onConnect, onMove }: Props) {
  const [nodes, setNodes, onNodesChange] = useNodesState<Node<StateData>>([]);

  useEffect(() => {
    setNodes((old) =>
      machine.states.map((s) => ({
        ...old.find((n) => n.id === s.id),
        id: s.id,
        type: "state",
        position: s.position ?? { x: 0, y: 0 },
        data: {
          name: s.name,
          output: machine.type === "moore" ? (s.output ?? "") : undefined,
          initial: s.id === machine.initial_state,
        },
      })),
    );
  }, [machine, setNodes]);

  // One arrow per pair of states, listing all of its transitions.
  const labels = new Map<string, { from: string; to: string; text: string[] }>();
  for (const t of machine.transitions) {
    const key = JSON.stringify([t.from, t.to]);
    const entry = labels.get(key) ?? { from: t.from, to: t.to, text: [] };
    entry.text.push(
      machine.type === "mealy" ? `${t.input} / ${t.output || "?"}` : t.input,
    );
    labels.set(key, entry);
  }
  const edges: Edge[] = [...labels].map(([key, e]) => ({
    id: key,
    source: e.from,
    target: e.to,
    type: "transition",
    label: e.text.join(", "),
    markerEnd: { type: MarkerType.ArrowClosed },
  }));

  return (
    <ReactFlow
      nodes={nodes}
      edges={edges}
      nodeTypes={nodeTypes}
      edgeTypes={edgeTypes}
      onNodesChange={onNodesChange}
      onConnect={(c: Connection) => onConnect(c.source, c.target)}
      onNodeDragStop={(_, node) => onMove(node.id, node.position)}
      deleteKeyCode={null}
      fitView
      fitViewOptions={{ padding: 0.3, maxZoom: 1.2 }}
    >
      <Background />
      <Controls />
    </ReactFlow>
  );
}