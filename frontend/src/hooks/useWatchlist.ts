"use client";

import { useEffect, useState } from "react";
import type { PlayerSummary, PositionCode } from "@/types/scouting";

export interface WatchlistItem {
  player_id: string;
  Player: string;
  Squad: string;
  Comp: string;
  Nation: string;
  Pos: string;
  SubPos: PositionCode;
  Age: number;
  Total_Min: number;
  Cluster_Label: string;
  Similarity_pct?: number;
  addedAt: string;
}

const STORAGE_KEY = "scouting_watchlist_v1";

export function useWatchlist() {
  const [items, setItems] = useState<WatchlistItem[]>([]);
  const [hydrated, setHydrated] = useState(false);

  // Carregar do localStorage apenas no cliente (evita erros de SSR no Next.js)
  useEffect(() => {
    try {
      const saved = localStorage.getItem(STORAGE_KEY);
      if (saved) setItems(JSON.parse(saved));
    } catch {
      // Ignora erros de leitura do localStorage
    } finally {
      setHydrated(true);
    }
  }, []);

  // Guardar automaticamente sempre que a lista muda
  useEffect(() => {
    if (!hydrated) return;
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(items));
    } catch {
      // Ignora erros de quota do localStorage
    }
  }, [items, hydrated]);

  function isInWatchlist(playerId: string): boolean {
    return items.some((item) => item.player_id === playerId);
  }

  function togglePlayer(
    player: PlayerSummary & { SubPos?: string; Similarity_pct?: number },
    fallbackPos: PositionCode
  ) {
    setItems((prev) => {
      const exists = prev.some((item) => item.player_id === player.player_id);
      if (exists) {
        return prev.filter((item) => item.player_id !== player.player_id);
      }

      const newItem: WatchlistItem = {
        player_id: player.player_id,
        Player: player.Player,
        Squad: player.Squad,
        Comp: player.Comp,
        Nation: player.Nation,
        Pos: player.Pos,
        SubPos: (player.SubPos as PositionCode) || fallbackPos,
        Age: player.Age,
        Total_Min: player.Total_Min,
        Cluster_Label: player.Cluster_Label,
        Similarity_pct: player.Similarity_pct,
        addedAt: new Date().toISOString(),
      };
      return [newItem, ...prev];
    });
  }

  function removePlayer(playerId: string) {
    setItems((prev) => prev.filter((item) => item.player_id !== playerId));
  }

  function clearWatchlist() {
    setItems([]);
  }

  function exportToCsv() {
    if (items.length === 0) return;

    const headers = [
      "Nome",
      "SubPosicao",
      "Posicao_FBref",
      "Clube",
      "Liga",
      "Nacionalidade",
      "Idade",
      "Minutos",
      "Perfil_Tatico",
      "Similaridade_%",
    ];

    const rows = items.map((p) => [
      `"${p.Player.replace(/"/g, '""')}"`,
      p.SubPos,
      `"${p.Pos}"`,
      `"${p.Squad.replace(/"/g, '""')}"`,
      `"${p.Comp.replace(/"/g, '""')}"`,
      `"${p.Nation}"`,
      p.Age.toFixed(1),
      p.Total_Min,
      `"${p.Cluster_Label.replace(/"/g, '""')}"`,
      p.Similarity_pct != null ? p.Similarity_pct.toFixed(1) : "",
    ]);

    const csvContent = [headers.join(","), ...rows.map((r) => r.join(","))].join("\n");
    const blob = new Blob(["\uFEFF" + csvContent], { type: "text/csv;charset=utf-8;" });
    const url = URL.createObjectURL(blob);

    const link = document.createElement("a");
    link.href = url;
    link.download = `scouting_watchlist_${new Date().toISOString().slice(0, 10)}.csv`;
    link.click();
    URL.revokeObjectURL(url);
  }

  return {
    items,
    count: items.length,
    isInWatchlist,
    togglePlayer,
    removePlayer,
    clearWatchlist,
    exportToCsv,
  };
}