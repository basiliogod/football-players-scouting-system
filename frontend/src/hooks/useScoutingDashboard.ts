import { useCallback, useEffect, useMemo, useState } from "react";
import {
  fetchAllPlayers,
  fetchClustersOverview,
  fetchScoutingRecommendations,
} from "@/lib/api";
import type { PlayerSummary, PositionCode } from "@/types/scouting";

export interface ScoutingFilterValues {
  league: string;
  maxAge: number;
  minMinutes: number;
  topN: number;
  sameClusterOnly: boolean;
}

const initialFilters: ScoutingFilterValues = {
  league: "Todas",
  maxAge: 35,
  minMinutes: 900,
  topN: 10,
  sameClusterOnly: false,
};

function normalizeSearch(value: string) {
  return value.normalize("NFD").replace(/\p{Diacritic}/gu, "").toLowerCase();
}

function filterPlayers(players: PlayerSummary[], query: string) {
  const search = normalizeSearch(query.trim());
  if (!search) return players;
  return players.filter(
    (player) =>
      normalizeSearch(player.Player).includes(search) ||
      normalizeSearch(player.Squad).includes(search)
  );
}

type Loader<T> = (signal: AbortSignal) => Promise<T>;

function useRequest<T>(load: Loader<T> | null) {
  const [result, setResult] = useState<{
    load: Loader<T>;
    data: T | null;
    error: string | null;
  } | null>(null);

  useEffect(() => {
    if (!load) return;
    const controller = new AbortController();
    const { signal } = controller;

    load(signal).then(
      (data) => {
        if (!signal.aborted) setResult({ load, data, error: null });
      },
      (error: unknown) => {
        if (!signal.aborted) {
          setResult({
            load,
            data: null,
            error: error instanceof Error ? error.message : "Falha ao carregar dados.",
          });
        }
      }
    );

    return () => controller.abort();
  }, [load]);

  const current = result?.load === load ? result : null;
  return {
    data: current?.data ?? null,
    error: current?.error ?? null,
    loading: load !== null && current === null,
  };
}

export function useScoutingDashboard() {
  const [position, setPosition] = useState<PositionCode>("GK");
  const [searchQuery, setSearchQuery] = useState("");
  const [preferredPlayerId, setPreferredPlayerId] = useState("");
  const [filters, setFilters] = useState(initialFilters);

  // Lista global (carregada 1 única vez no arranque)
  const loadAllPlayers = useCallback(
    (signal: AbortSignal) => fetchAllPlayers(signal),
    []
  );
  const allPlayers = useRequest(loadAllPlayers);

  const matchingPlayers = useMemo(
    () => filterPlayers(allPlayers.data ?? [], searchQuery),
    [allPlayers.data, searchQuery]
  );

  // Se o jogador preferido existir na lista filtrada usa-o; caso contrário usa o primeiro disponível
  const selectedPlayer = useMemo(() => {
    const pool = allPlayers.data ?? [];
    return (
      pool.find((p) => p.player_id === preferredPlayerId) ??
      matchingPlayers[0] ??
      pool[0] ??
      null
    );
  }, [allPlayers.data, matchingPlayers, preferredPlayerId]);

  const selectedPlayerId = selectedPlayer?.player_id ?? "";
  const activePosition = (selectedPlayer?.SubPos as PositionCode) ?? position;

  const loadClusters = useCallback(
    (signal: AbortSignal) => fetchClustersOverview(activePosition, signal),
    [activePosition]
  );
  const clusters = useRequest(selectedPlayerId ? loadClusters : null);

  const loadScouting = useCallback(
    (signal: AbortSignal) =>
      fetchScoutingRecommendations(
        {
          ...filters,
          position: activePosition,
          playerId: selectedPlayerId,
          maxAge: filters.maxAge < 35 ? filters.maxAge : null,
        },
        signal
      ),
    [activePosition, selectedPlayerId, filters]
  );
  const scouting = useRequest(selectedPlayerId ? loadScouting : null);

  function selectPlayer(playerId: string) {
    const found = allPlayers.data?.find((p) => p.player_id === playerId);
    if (found && found.SubPos !== position) {
      setPosition(found.SubPos as PositionCode);
    }
    setPreferredPlayerId(playerId);
  }

  function searchPlayers(query: string) {
    setSearchQuery(query);
    const trimmed = query.trim();
    if (!trimmed) return;

    const matches = filterPlayers(allPlayers.data ?? [], trimmed);
    if (matches.length > 0) {
      const keepCurrent = matches.find((p) => p.player_id === selectedPlayerId);
      const nextPlayer = keepCurrent ?? matches[0];
      setPreferredPlayerId(nextPlayer.player_id);
      if (nextPlayer.SubPos && nextPlayer.SubPos !== position) {
        setPosition(nextPlayer.SubPos as PositionCode);
      }
    }
  }

  return {
    filters,
    setFilters,
    searchQuery,
    searchPlayers,
    matchingPlayers,
    selectedPlayerId,
    selectPlayer,
    allPlayers,
    clusters,
    scouting,
  };
}