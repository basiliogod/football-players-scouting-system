import { useCallback, useEffect, useMemo, useState } from "react";
import {
  fetchAllPlayers,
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
  const [position, setPosition] = useState<PositionCode>("GK");
  const [searchQuery, setSearchQuery] = useState("");
  const [preferredPlayerId, setPreferredPlayerId] = useState("");
  const [filters, setFilters] = useState(initialFilters);

  // 1. Lista global (carregada 1 única vez no arranque)
  const loadAllPlayers = useCallback(
    (signal: AbortSignal) => fetchAllPlayers(signal),
    []
  );
  const allPlayers = useRequest(loadAllPlayers);

  // 2. Lista apenas da posição ativa (útil para manter a contagem/contexto da aba)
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

  // Se houver texto na pesquisa, filtra em TODAS as posições; se estiver vazio, mostra os da posição ativa
  // (ou se preferires que mostre sempre todos no dropdown, usa apenas `allPlayers.data ?? []`)
  const searchablePool = useMemo(
    () => (searchQuery.trim() ? allPlayers.data ?? [] : players.data ?? []),
    [searchQuery, allPlayers.data, players.data]
  );

  const matchingPlayers = useMemo(
    () => filterPlayers(searchablePool, searchQuery),
    [searchablePool, searchQuery]
  );

  const selectedPlayerId =
    players.data?.find((p) => p.player_id === preferredPlayerId)?.player_id ??
    players.data?.[0]?.player_id ??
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

    // Procura na lista global (ou na posição atual caso a global ainda não tenha carregado)
    const pool = allPlayers.data ?? players.data ?? [];
    const matches = filterPlayers(pool, trimmed);

    if (matches.length > 0) {
      const currentId = selectedPlayerId || preferredPlayerId;
      const keepCurrent = matches.find((p) => p.player_id === currentId);
      const nextPlayer = keepCurrent ?? matches[0];

      setPreferredPlayerId(nextPlayer.player_id);
      if (nextPlayer.SubPos && nextPlayer.SubPos !== position) {
        setPosition(nextPlayer.SubPos as PositionCode);
      }
    }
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
    selectPlayer,
    players,
    allPlayersCount: allPlayers.data?.length ?? 0,
    clusters,
    scouting,
  };
}