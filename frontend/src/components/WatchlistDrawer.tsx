"use client";

import { useState } from "react";
import { Bookmark, Download, Trash2, X } from "lucide-react";
import type { WatchlistItem } from "@/hooks/useWatchlist";
import type { PositionCode } from "@/types/scouting";

interface WatchlistDrawerProps {
  open: boolean;
  onClose: () => void;
  items: WatchlistItem[];
  onRemove: (playerId: string) => void;
  onClear: () => void;
  onExportCsv: () => void;
  onOpenPlayer: (playerId: string, subPos: PositionCode) => void;
}

export default function WatchlistDrawer({
  open,
  onClose,
  items,
  onRemove,
  onClear,
  onExportCsv,
  onOpenPlayer,
}: WatchlistDrawerProps) {
  const [filterPos, setFilterPos] = useState<string>("ALL");

  if (!open) return null;

  const filteredItems =
    filterPos === "ALL" ? items : items.filter((i) => i.SubPos === filterPos);

  const availablePositions = Array.from(new Set(items.map((i) => i.SubPos)));

  return (
    <div className="fixed inset-0 z-50 flex justify-end bg-black/60 backdrop-blur-sm">
      <div className="flex h-full w-full max-w-md flex-col border-l border-slate-800 bg-slate-900 shadow-2xl">
        {/* Cabeçalho */}
        <div className="flex items-center justify-between border-b border-slate-800 px-5 py-4">
          <div className="flex items-center gap-2 text-white">
            <Bookmark className="h-5 w-5 text-emerald-400" />
            <h2 className="text-base font-bold">Lista de Observação ({items.length})</h2>
          </div>
          <button
            type="button"
            onClick={onClose}
            aria-label="Fechar watchlist"
            className="rounded-lg p-1.5 text-slate-400 hover:bg-slate-800 hover:text-white"
          >
            <X className="h-5 w-5" />
          </button>
        </div>

        {/* Filtro rápido por subposição */}
        {availablePositions.length > 1 && (
          <div className="flex flex-wrap gap-1.5 border-b border-slate-800 px-5 py-3">
            <button
              type="button"
              onClick={() => setFilterPos("ALL")}
              className={`rounded-md px-2.5 py-1 text-xs font-medium transition ${
                filterPos === "ALL"
                  ? "bg-emerald-500 text-slate-950"
                  : "bg-slate-800 text-slate-300 hover:bg-slate-700"
              }`}
            >
              Todas ({items.length})
            </button>
            {availablePositions.map((pos) => (
              <button
                key={pos}
                type="button"
                onClick={() => setFilterPos(pos)}
                className={`rounded-md px-2.5 py-1 text-xs font-medium transition ${
                  filterPos === pos
                    ? "bg-emerald-500 text-slate-950"
                    : "bg-slate-800 text-slate-300 hover:bg-slate-700"
                }`}
              >
                {pos}
              </button>
            ))}
          </div>
        )}

        {/* Lista de jogadores */}
        <div className="flex-1 space-y-2.5 overflow-y-auto p-5">
          {filteredItems.length === 0 ? (
            <div className="flex h-full flex-col items-center justify-center text-center text-slate-400">
              <Bookmark className="mb-2 h-8 w-8 text-slate-600" />
              <p className="text-sm font-medium">A tua watchlist está vazia.</p>
              <p className="mt-1 text-xs text-slate-500">
                Clica no ícone de marcador nos jogadores para os guardar aqui.
              </p>
            </div>
          ) : (
            filteredItems.map((p) => (
              <div
                key={p.player_id}
                className="flex items-start justify-between gap-3 rounded-xl border border-slate-800 bg-slate-950/70 p-3.5"
              >
                <div className="min-w-0">
                  <button
                    type="button"
                    onClick={() => {
                      onOpenPlayer(p.player_id, p.SubPos);
                      onClose();
                    }}
                    className="truncate text-left text-sm font-semibold text-white hover:text-emerald-400"
                  >
                    {p.Player}
                  </button>
                  <p className="text-xs text-slate-400">
                    {p.Squad} • {p.SubPos} • {Math.round(p.Age)} anos
                  </p>
                  <p className="mt-1 text-[11px] text-emerald-400/90">
                    {p.Cluster_Label}
                    {p.Similarity_pct != null ? ` • ${p.Similarity_pct.toFixed(1)}% sim.` : ""}
                  </p>
                </div>

                <button
                  type="button"
                  onClick={() => onRemove(p.player_id)}
                  aria-label={`Remover ${p.Player}`}
                  className="shrink-0 rounded-lg p-1.5 text-slate-500 hover:bg-rose-950/60 hover:text-rose-300"
                >
                  <Trash2 className="h-4 w-4" />
                </button>
              </div>
            ))
          )}
        </div>

        {/* Rodapé com ações */}
        {items.length > 0 && (
          <div className="flex items-center justify-between gap-3 border-t border-slate-800 px-5 py-4">
            <button
              type="button"
              onClick={onClear}
              className="text-xs font-medium text-rose-400 hover:text-rose-300"
            >
              Limpar lista
            </button>
            <button
              type="button"
              onClick={onExportCsv}
              className="inline-flex items-center gap-2 rounded-lg bg-emerald-500 px-4 py-2 text-xs font-semibold text-slate-950 transition hover:bg-emerald-400"
            >
              <Download className="h-4 w-4" />
              Exportar CSV
            </button>
          </div>
        )}
      </div>
    </div>
  );
}