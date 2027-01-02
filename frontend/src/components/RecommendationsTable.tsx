"use client";

import { Bookmark } from "lucide-react";
import { SimilarPlayerItem } from "@/types/scouting";

interface RecommendationsTableProps {
  recommendations: SimilarPlayerItem[];
  features: string[];
  selectedCandidateId: string | null;
  onSelectCandidate: (player: SimilarPlayerItem) => void;
  isInWatchlist: (playerId: string) => boolean;
  onToggleWatchlist: (player: SimilarPlayerItem) => void;
}

export default function RecommendationsTable({
  recommendations,
  features,
  selectedCandidateId,
  onSelectCandidate,
  isInWatchlist,
  onToggleWatchlist,
}: RecommendationsTableProps) {
  const displayMetrics = features.slice(0, 5);

  if (recommendations.length === 0) {
    return (
      <div className="rounded-xl border border-slate-800 bg-slate-900/70 p-8 text-center text-sm text-slate-400">
        Nenhum jogador encontrado com os filtros atuais. Tenta aumentar a idade máxima ou reduzir os minutos mínimos.
      </div>
    );
  }

  return (
    <div className="overflow-hidden rounded-xl border border-slate-800 bg-slate-900/70 shadow-lg">
      <div className="border-b border-slate-800 px-5 py-4">
        <h3 className="text-base font-semibold text-white">
          Top Jogadores Semelhantes (Ranking por Similaridade Híbrida)
        </h3>
        <p className="text-xs text-slate-400">
          Clica numa linha para sobrepor o jogador no Gráfico de Radar
        </p>
      </div>

      <div className="overflow-x-auto">
        <table className="w-full text-left text-sm">
          <thead className="border-b border-slate-800 bg-slate-950/60 text-xs uppercase text-slate-400">
            <tr>
              <th className="px-4 py-3">#</th>
              <th className="px-4 py-3">Jogador</th>
              <th className="px-4 py-3">Clube / Liga</th>
              <th className="px-4 py-3 text-center">Idade</th>
              <th className="px-4 py-3 text-center">Min</th>
              <th className="px-4 py-3 text-center">Perfil</th>
              <th className="px-4 py-3">Compatibilidade</th>
              {displayMetrics.map((m) => (
                <th key={m} className="px-3 py-3 text-right font-mono text-[11px]">
                  {m.replace("_p90", "/90")}
                </th>
              ))}
              <th className="px-3 py-3 text-center">Guardar</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-800/70">
            {recommendations.map((player, idx) => {
              const isSelected = player.player_id === selectedCandidateId;
              const isSaved = isInWatchlist(player.player_id);
              return (
                <tr
                  key={player.player_id}
                  onClick={() => onSelectCandidate(player)}
                  className={`cursor-pointer transition-colors ${
                    isSelected
                      ? "bg-sky-950/40 hover:bg-sky-950/60"
                      : "hover:bg-slate-800/50"
                  }`}
                >
                  <td className="px-4 py-3 font-mono text-xs text-slate-400">
                    {idx + 1}
                  </td>
                  <td className="px-4 py-3">
                    <div className="font-semibold text-white">
                      {player.Player}
                    </div>
                    <div className="text-xs text-slate-400">
                      {player.Nation} • {player.Pos}
                    </div>
                  </td>
                  <td className="px-4 py-3">
                    <div className="text-slate-200">{player.Squad}</div>
                    <div className="text-xs text-slate-400">{player.Comp}</div>
                  </td>
                  <td className="px-4 py-3 text-center font-mono text-slate-300">
                    {player.Age}
                  </td>
                  <td className="px-4 py-3 text-center font-mono text-xs text-slate-400">
                    {player.Total_Min}
                  </td>
                  <td className="px-4 py-3 text-center">
                    <span
                      title={player.Cluster_Label}
                      className="inline-block max-w-[160px] truncate rounded-full bg-slate-800 px-2.5 py-0.5 text-[11px] font-medium text-indigo-300"
                    >
                      {player.Cluster_Label.split(" / ")[0]}
                    </span>
                  </td>
                  <td className="px-4 py-3">
                    <div className="flex items-center gap-2">
                      <div className="h-2 w-20 overflow-hidden rounded-full bg-slate-800">
                        <div
                          className="h-full rounded-full bg-emerald-500"
                          style={{ width: `${player.Similarity_pct}%` }}
                        />
                      </div>
                      <span className="font-mono text-xs font-bold text-emerald-400">
                        {player.Similarity_pct}%
                      </span>
                    </div>
                  </td>
                  {displayMetrics.map((m) => (
                    <td
                      key={m}
                      className="px-3 py-3 text-right font-mono text-xs text-slate-300"
                    >
                      {player.raw_stats[m] ?? "-"}
                    </td>
                  ))}
                  <td className="px-3 py-3 text-center">
                    <button
                      type="button"
                      onClick={(e) => {
                        e.stopPropagation();
                        onToggleWatchlist(player);
                      }}
                      aria-label={
                        isSaved
                          ? `Remover ${player.Player} da watchlist`
                          : `Guardar ${player.Player} na watchlist`
                      }
                      className={`rounded-lg p-1.5 transition ${
                        isSaved
                          ? "bg-emerald-500/15 text-emerald-400 hover:bg-emerald-500/25"
                          : "text-slate-500 hover:bg-slate-800 hover:text-emerald-400"
                      }`}
                    >
                      <Bookmark
                        className={`h-4 w-4 ${isSaved ? "fill-current" : ""}`}
                      />
                    </button>
                  </td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
    </div>
  );
}