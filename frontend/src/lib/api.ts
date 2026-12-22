import type {
  ClusterOverviewResponse,
  PlayerSummary,
  PositionCode,
  ScoutingResponse,
} from "@/types/scouting";

function apiUrl(path: string): URL {
  const baseUrl = process.env.NEXT_PUBLIC_API_URL?.trim().replace(/\/+$/, "");
  if (!baseUrl) throw new Error("Configura NEXT_PUBLIC_API_URL com o endereço da API.");
  return new URL(`${baseUrl}${path}`);
}

export async function fetchAllPlayers(
  signal?: AbortSignal
): Promise<PlayerSummary[]> {
  const res = await fetch(apiUrl("/players/all"), {
    cache: "no-store",
    signal,
  });
  if (!res.ok) throw new Error("Erro ao carregar lista global de jogadores");
  return res.json();
}

export async function fetchPlayersByPosition(
  position: PositionCode,
  signal?: AbortSignal
): Promise<PlayerSummary[]> {
  const res = await fetch(apiUrl(`/players/${position}`), {
    cache: "no-store",
    signal,
  });
  if (!res.ok) throw new Error(`Erro ao carregar jogadores (${position})`);
  return res.json();
}

export async function fetchScoutingRecommendations(
  params: {
    position: PositionCode;
    playerId: string;
    topN?: number;
    maxAge?: number | null;
    minMinutes?: number | null;
    league?: string;
    sameClusterOnly?: boolean;
  },
  signal?: AbortSignal
): Promise<ScoutingResponse> {
  const url = apiUrl(
    `/scouting/${params.position}/${encodeURIComponent(params.playerId)}`
  );

  if (params.topN != null) url.searchParams.set("top_n", String(params.topN));
  if (params.maxAge != null) url.searchParams.set("max_age", String(params.maxAge));
  if (params.minMinutes != null)
    url.searchParams.set("min_minutes", String(params.minMinutes));
  if (params.league && params.league !== "Todas")
    url.searchParams.set("league", params.league);
  if (params.sameClusterOnly)
    url.searchParams.set("same_cluster_only", "true");

  const res = await fetch(url, { cache: "no-store", signal });
  if (!res.ok) throw new Error("Erro ao calcular similaridade do jogador");
  return res.json();
}

export async function fetchClustersOverview(
  position: PositionCode,
  signal?: AbortSignal
): Promise<ClusterOverviewResponse> {
  const res = await fetch(apiUrl(`/clusters/${position}`), {
    cache: "no-store",
    signal,
  });
  if (!res.ok) throw new Error(`Erro ao carregar clusters (${position})`);
  return res.json();
}
