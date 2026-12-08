"use client";

import {
  Legend,
  PolarAngleAxis,
  PolarGrid,
  PolarRadiusAxis,
  Radar,
  RadarChart,
  ResponsiveContainer,
  Tooltip,
} from "recharts";
import { PlayerDetail, SimilarPlayerItem } from "@/types/scouting";

interface RadarComparisonProps {
  target: PlayerDetail;
  candidate: SimilarPlayerItem | null;
  features: string[];
}

// Formata nomes técnicos das colunas para leitura clara no gráfico
const formatMetricLabel = (key: string) =>
  key.replace("_p90", "/90").replace("_", " ");

export default function RadarComparison({
  target,
  candidate,
  features,
}: RadarComparisonProps) {
  // Seleciona até 8 métricas principais para manter o radar limpo e legível
  const selectedFeatures = features.slice(0, 8);

  const chartData = selectedFeatures.map((feat) => ({
    metric: formatMetricLabel(feat),
    rawKey: feat,
    targetPct: target.percentile_stats[feat] ?? 0,
    candidatePct: candidate ? candidate.percentile_stats[feat] ?? 0 : 0,
    targetRaw: target.raw_stats[feat] ?? 0,
    candidateRaw: candidate ? candidate.raw_stats[feat] ?? 0 : 0,
  }));

  return (
    <div className="rounded-xl border border-slate-800 bg-slate-900/70 p-5 shadow-lg">
      <div className="mb-3 flex items-center justify-between">
        <div>
          <h3 className="text-base font-semibold text-white">
            Perfil Comparativo (Percentis 0–100)
          </h3>
          <p className="text-xs text-slate-400">
            Comparação relativa dentro da mesma macro-posição
          </p>
        </div>
      </div>

      <div className="h-[340px] w-full">
        <ResponsiveContainer width="100%" height="100%">
          <RadarChart cx="50%" cy="50%" outerRadius="74%" data={chartData}>
            <PolarGrid stroke="#334155" />
            <PolarAngleAxis
              dataKey="metric"
              tick={{ fill: "#cbd5e1", fontSize: 11, fontWeight: 500 }}
            />
            <PolarRadiusAxis
              angle={30}
              domain={[0, 100]}
              tick={{ fill: "#64748b", fontSize: 10 }}
            />
            <Radar
              name={`${target.Player} (Alvo)`}
              dataKey="targetPct"
              stroke="#10b981"
              strokeWidth={2.5}
              fill="#10b981"
              fillOpacity={0.28}
            />
            {candidate && (
              <Radar
                name={`${candidate.Player} (${candidate.Similarity_pct}%)`}
                dataKey="candidatePct"
                stroke="#38bdf8"
                strokeWidth={2.5}
                fill="#38bdf8"
                fillOpacity={0.22}
              />
            )}
            <Tooltip
              contentStyle={{
                backgroundColor: "#0f172a",
                borderColor: "#334155",
                borderRadius: "8px",
                fontSize: "12px",
                color: "#f8fafc",
              }}
              formatter={(value, name) => [`Percentil ${value}`, name ?? ""]}
            />
            <Legend wrapperStyle={{ fontSize: "12px", paddingTop: "8px" }} />
          </RadarChart>
        </ResponsiveContainer>
      </div>

      {/* Tabela rápida de valores reais lado a lado */}
      {candidate && (
        <div className="mt-3 grid grid-cols-2 gap-2 border-t border-slate-800 pt-3 text-xs sm:grid-cols-4">
          {chartData.slice(0, 4).map((item) => (
            <div
              key={item.rawKey}
              className="rounded-lg bg-slate-950/60 p-2 text-center"
            >
              <span className="block text-[11px] text-slate-400">
                {item.metric}
              </span>
              <div className="mt-1 flex items-center justify-center gap-2 font-mono font-semibold">
                <span className="text-emerald-400">{item.targetRaw}</span>
                <span className="text-slate-600">vs</span>
                <span className="text-sky-400">{item.candidateRaw}</span>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
