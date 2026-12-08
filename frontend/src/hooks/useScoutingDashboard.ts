import { useCallback, useEffect, useMemo, useState } from "react";
import {
  fetchClustersOverview,
  fetchPlayersByPosition,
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
  const [position, setPosition] = useState<PositionCode>("FW");
  const [searchQuery, setSearchQuery] = useState("");
  const [preferredPlayerId, setPreferredPlayerId] = useState("");
  const [filters, setFilters] = useState(initialFilters);

  const loadPlayers = useCallback(
    (signal: AbortSignal) => fetchPlayersByPosition(position, signal),
    [position]
  );
  const loadClusters = useCallback(
    (signal: AbortSignal) => fetchClustersOverview(position, signal),
    [position]
  );
  const players = useRequest(loadPlayers);
  const clusters = useRequest(loadClusters);

  const matchingPlayers = useMemo(
    () => filterPlayers(players.data ?? [], searchQuery),
    [players.data, searchQuery]
  );
  const selectedPlayerId =
    matchingPlayers.find((player) => player.player_id === preferredPlayerId)?.player_id ??
    matchingPlayers[0]?.player_id ??
    "";

  const loadScouting = useCallback(
    (signal: AbortSignal) =>
      fetchScoutingRecommendations(
        {
          ...filters,
          position,
          playerId: selectedPlayerId,
          maxAge: filters.maxAge < 35 ? filters.maxAge : null,
        },
        signal
      ),
    [position, selectedPlayerId, filters]
  );
  const scouting = useRequest(selectedPlayerId ? loadScouting : null);

  function changePosition(nextPosition: PositionCode) {
    if (nextPosition === position) return;
    setPosition(nextPosition);
    setSearchQuery("");
    setPreferredPlayerId("");
  }

  function searchPlayers(query: string) {
    const matches = filterPlayers(players.data ?? [], query);
    const currentId = selectedPlayerId || preferredPlayerId;
    const nextPlayer = matches.find((player) => player.player_id === currentId) ?? matches[0];
    setSearchQuery(query);
    if (nextPlayer) setPreferredPlayerId(nextPlayer.player_id);
  }

  return {
    position,
    changePosition,
    filters,
    setFilters,
    searchQuery,
    searchPlayers,
    matchingPlayers,
    selectedPlayerId,
    selectPlayer: setPreferredPlayerId,
    players,
    clusters,
    scouting,
  };
}
