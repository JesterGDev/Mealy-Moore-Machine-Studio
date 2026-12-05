import { Background, Controls, MiniMap, ReactFlow, type Edge, type Node } from "@xyflow/react";
import "@xyflow/react/dist/style.css";

const previewNodes: Node[] = [
  {
    id: "S0",
    position: { x: 80, y: 110 },
    data: { label: "S0: Empty (initial)" },
  },
  {
    id: "S1",
    position: { x: 360, y: 110 },
    data: { label: "S1: Has Credit" },
  },
];

const previewEdges: Edge[] = [
  {
    id: "e-s0-s1",
    source: "S0",
    target: "S1",
    label: "coin / ready",
  },
  {
    id: "e-s1-s0",
    source: "S1",
    target: "S0",
    label: "select / dispense",
  },
];

/**
 * Starter React Flow canvas preview for the Graphical Editor module (owned by Rubab Naz).
 * Demonstrates @xyflow/react integration using the Simple Vending Machine sample.
 */
export function FsmCanvasPreview() {
  return (
    <div className="canvas-preview">
      <ReactFlow nodes={previewNodes} edges={previewEdges} fitView>
        <MiniMap />
        <Controls />
        <Background />
      </ReactFlow>
    </div>
  );
}
