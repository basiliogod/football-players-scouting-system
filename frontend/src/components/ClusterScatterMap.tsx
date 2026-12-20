"use client";

import {
  CartesianGrid,
  Legend,
  ResponsiveContainer,
  Scatter,
  ScatterChart,
  Tooltip,
  XAxis,
  YAxis,
  ZAxis,
} from "recharts";
import { ClusterOverviewResponse, PlayerDetail } from "@/types/scouting";

interface ClusterScatterMapProps {
  overview: ClusterOverviewResponse | null;
  target: PlayerDetail | null;
}

const CLUSTER_COLORS = ["#6366f1", "#f59e0b", "#ec4899", "#14b8a6", "#8b5cf6"];

export default function ClusterScatterMap({
  overview,
  target,
}: ClusterScatterMapProps) {
  if (!overview) return null;

  const clusters = Array.from({ length: overview.n_clusters }, (_, idx) => ({
    clusterId: idx,
    label: overview.cluster_labels?.[idx] ?? `Perfil ${idx}`,
    points: overview.points.filter((p) => p.Cluster === idx),
  }));

  const targetPoint = target
    ? [
        {
          Player: target.Player,
          Squad: target.Squad,
          PC1: target.PC1,
          PC2: target.PC2,
          Cluster: target.Cluster,
          Cluster_Label: target.Cluster_Label,
        },
      ]
    : [];

  return (
    <div className="rounded-xl border border-slate-800 bg-slate-900/70 p-5 shadow-lg">
      <div className="mb-3 flex flex-wrap items-center justify-between gap-2">
        <div>
          <h3 className="text-base font-semibold text-white">
            Mapa Tático PCA (Projeção 2D dos Clusters)
          </h3>
          <p className="text-xs text-slate-400">
            Variância explicada pelo modelo ({overview.position}):{" "}
            <span className="font-semibold text-emerald-400">
              {overview.explained_variance_pct}%
            </span>
          </p>
        </div>
      </div>

      <div className="h-[340px] w-full">
        <ResponsiveContainer width="100%" height="100%">
          <ScatterChart margin={{ top: 10, right: 16, bottom: 10, left: -12 }}>
            <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
            <XAxis
              type="number"
              dataKey="PC1"
              name="PC1"
              tick={{ fill: "#64748b", fontSize: 11 }}
              stroke="#334155"
            />
            <YAxis
              type="number"
              dataKey="PC2"
              name="PC2"
              tick={{ fill: "#64748b", fontSize: 11 }}
              stroke="#334155"
            />
            <ZAxis range={[32, 32]} />
            <Tooltip
              cursor={{ strokeDasharray: "3 3", stroke: "#475569" }}
              content={({ active, payload }) => {
                if (!active || !payload?.length) return null;
                const d = payload[0].payload;
                const label =
                  d.Cluster_Label ??
                  overview.cluster_labels?.[d.Cluster] ??
                  `Cluster ${d.Cluster}`;
                return (
                  <div className="rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-xs text-slate-100 shadow-xl">
                    <p className="font-bold text-white">{d.Player}</p>
                    <p className="text-slate-400">{d.Squad}</p>
                    <p className="mt-1 font-medium text-emerald-400">{label}</p>
                    <p className="text-[11px] text-slate-500">
                      PC1: {d.PC1} | PC2: {d.PC2}
                    </p>
                  </div>
                );
              }}
            />
            <Legend wrapperStyle={{ fontSize: "11px", paddingTop: "8px" }} />

            {clusters.map((c) => (
              <Scatter
                key={c.clusterId}
                name={c.label}
                data={c.points}
                fill={CLUSTER_COLORS[c.clusterId % CLUSTER_COLORS.length]}
                fillOpacity={0.65}
              />
            ))}

            {targetPoint.length > 0 && (
              <Scatter
                name={`★ ${target?.Player}`}
                data={targetPoint}
                fill="#10b981"
                shape="star"
              />
            )}
          </ScatterChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}