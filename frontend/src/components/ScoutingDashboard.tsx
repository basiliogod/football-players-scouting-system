"use client";

import { useEffect, useState } from "react";
import { Bookmark, Clock, Trophy, Users } from "lucide-react";
import { useScoutingDashboard } from "@/hooks/useScoutingDashboard";
import { useWatchlist } from "@/hooks/useWatchlist";
import type { PositionCode, ScoutingResponse, SimilarPlayerItem } from "@/types/scouting";
import ClusterScatterMap from "./ClusterScatterMap";
import PlayerSummaryCard from "./PlayerSummaryCard";
import RadarComparison from "./RadarComparison";
import RecommendationsTable from "./RecommendationsTable";
import ScoutingFilters from "./ScoutingFilters";
import WatchlistDrawer from "./WatchlistDrawer";

export default function ScoutingDashboard() {
  const {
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
  } = useScoutingDashboard();
  const watchlist = useWatchlist();
  const [watchlistOpen, setWatchlistOpen] = useState(false);
  const [candidateChoice, setCandidateChoice] = useState<{
    response: ScoutingResponse;
    candidate: SimilarPlayerItem;
  } | null>(null);
  const [showColdStartNotice, setShowColdStartNotice] = useState(false);

  const isAnyLoading = allPlayers.loading || clusters.loading || scouting.loading;

  useEffect(() => {
    if (!isAnyLoading) {
      setShowColdStartNotice(false);
      return;
    }

    const timer = setTimeout(() => {
      setShowColdStartNotice(true);
    }, 3000);

    return () => clearTimeout(timer);
  }, [isAnyLoading]);

  const scoutingData = scouting.data;
  const selectedCandidate =
    candidateChoice?.response === scoutingData
      ? candidateChoice.candidate
      : scoutingData?.recommendations[0] ?? null;

  const activeSubPos = (scoutingData?.target.SubPos ?? "ST") as PositionCode;

  return (
    <div className="min-h-screen bg-slate-950 text-slate-100">
      <header className="sticky top-0 z-20 border-b border-slate-800 bg-slate-900/90 backdrop-blur">
        <div className="mx-auto flex max-w-7xl items-center justify-between gap-4 px-6 py-4">
          <div className="flex items-center gap-3">
            <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-emerald-500/15 text-emerald-400">
              <Trophy className="h-6 w-6" />
            </div>
            <div>
              <h1 className="text-lg font-bold tracking-tight text-white">
                Football Scouting System
              </h1>
              <p className="text-xs text-slate-400">
                Top 5 Ligas Europeias (2024–2027)
              </p>
            </div>
          </div>

          <button
            type="button"
            onClick={() => setWatchlistOpen(true)}
            className="inline-flex items-center gap-2 rounded-lg border border-slate-700 bg-slate-950 px-3.5 py-2 text-xs font-semibold text-slate-200 transition hover:border-emerald-500 hover:text-emerald-400"
          >
            <Bookmark className="h-4 w-4 text-emerald-400" />
            <span>Watchlist</span>
            {watchlist.count > 0 && (
              <span className="rounded-full bg-emerald-500 px-1.5 py-0.5 text-[10px] font-bold text-slate-950">
                {watchlist.count}
              </span>
            )}
          </button>
        </div>
      </header>

      <main className="mx-auto grid max-w-7xl grid-cols-1 gap-6 px-6 py-6 lg:grid-cols-12">
        <ScoutingFilters
          values={filters}
          onChange={setFilters}
          searchQuery={searchQuery}
          onSearch={searchPlayers}
          matchingPlayers={matchingPlayers}
          selectedPlayerId={selectedPlayerId}
          onSelectPlayer={selectPlayer}
          playersLoading={allPlayers.loading}
          playersError={allPlayers.error}
        />

        <section className="min-w-0 space-y-6 lg:col-span-9" aria-label="Resultados de scouting">
          {showColdStartNotice && isAnyLoading && (
            <div
              role="status"
              className="flex items-start gap-3 rounded-xl border border-amber-700/60 bg-amber-950/40 p-4 text-sm text-amber-200"
            >
              <Clock className="mt-0.5 h-5 w-5 shrink-0 animate-pulse text-amber-400" />
              <div>
                <p className="font-semibold text-amber-100">
                  A acordar o servidor de scouting...
                </p>
                <p className="mt-0.5 text-xs text-amber-200/80">
                  Como a API está alojada no plano gratuito do Render, o primeiro pedido após inatividade pode demorar entre 30 a 45 segundos.
                </p>
              </div>
            </div>
          )}

          {scouting.loading && (
            <div role="status" className="flex items-center justify-center gap-2 py-8 text-sm text-slate-400">
              <Users className="h-5 w-5 animate-pulse text-emerald-400" />
              <span>A carregar dados de scouting...</span>
            </div>
          )}
          {scouting.error && (
            <p role="alert" className="rounded-xl border border-rose-800 bg-rose-950/50 p-4 text-sm text-rose-200">
              {scouting.error}
            </p>
          )}

          {scoutingData && (
            <PlayerSummaryCard
              target={scoutingData.target}
              isSaved={watchlist.isInWatchlist(scoutingData.target.player_id)}
              onToggleWatchlist={() =>
                watchlist.togglePlayer(scoutingData.target, activeSubPos)
              }
            />
          )}

          <div className={scoutingData ? "grid grid-cols-1 gap-6 xl:grid-cols-2" : undefined}>
            {scoutingData && (
              <RadarComparison
                target={scoutingData.target}
                candidate={selectedCandidate}
                features={scoutingData.feature_labels}
              />
            )}
            {clusters.loading && (
              <p role="status" className="rounded-xl border border-slate-800 p-5 text-sm text-slate-400">
                A carregar mapa PCA...
              </p>
            )}
            {clusters.error && (
              <p role="alert" className="rounded-xl border border-rose-800 bg-rose-950/50 p-4 text-sm text-rose-200">
                {clusters.error}
              </p>
            )}
            {clusters.data && (
              <ClusterScatterMap overview={clusters.data} target={scoutingData?.target ?? null} />
            )}
          </div>

          {scoutingData && (
            <RecommendationsTable
              recommendations={scoutingData.recommendations}
              features={scoutingData.feature_labels}
              selectedCandidateId={selectedCandidate?.player_id ?? null}
              onSelectCandidate={(candidate) =>
                setCandidateChoice({ response: scoutingData, candidate })
              }
              isInWatchlist={watchlist.isInWatchlist}
              onToggleWatchlist={(player) =>
                watchlist.togglePlayer(player, activeSubPos)
              }
            />
          )}
        </section>
      </main>

      <WatchlistDrawer
        open={watchlistOpen}
        onClose={() => setWatchlistOpen(false)}
        items={watchlist.items}
        onRemove={watchlist.removePlayer}
        onClear={watchlist.clearWatchlist}
        onExportCsv={watchlist.exportToCsv}
        onOpenPlayer={(playerId) => {
          selectPlayer(playerId);
        }}
      />
    </div>
  );
}