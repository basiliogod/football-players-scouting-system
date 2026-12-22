import { Search, SlidersHorizontal } from "lucide-react";
import type { ScoutingFilterValues } from "@/hooks/useScoutingDashboard";
import type { PlayerSummary } from "@/types/scouting";

const LEAGUES = [
  "Todas",
  "Premier League",
  "La Liga",
  "Bundesliga",
  "Serie A",
  "Ligue 1",
];

interface ScoutingFiltersProps {
  values: ScoutingFilterValues;
  onChange: (values: ScoutingFilterValues) => void;
  searchQuery: string;
  onSearch: (query: string) => void;
  matchingPlayers: PlayerSummary[];
  selectedPlayerId: string;
  onSelectPlayer: (playerId: string) => void;
  playerCount: number;
  playersLoading: boolean;
  playersError: string | null;
}

export default function ScoutingFilters({
  values,
  onChange,
  searchQuery,
  onSearch,
  matchingPlayers,
  selectedPlayerId,
  onSelectPlayer,
  playerCount,
  playersLoading,
  playersError,
}: ScoutingFiltersProps) {
  const { league, maxAge, minMinutes, topN, sameClusterOnly } = values;

  return (
    <aside className="space-y-5 rounded-xl border border-slate-800 bg-slate-900/70 p-5 lg:col-span-3 lg:self-start">
      <div className="flex items-center gap-2 border-b border-slate-800 pb-3 text-sm font-semibold text-white">
        <SlidersHorizontal className="h-4 w-4 text-emerald-400" />
        <span>Parâmetros de Prospeção</span>
      </div>

      <div className="space-y-2">
        <label htmlFor="scouting-player" className="block text-xs font-medium text-slate-300">
          Jogador de Referência ({playerCount})
        </label>
        <div className="relative">
          <Search className="pointer-events-none absolute left-2.5 top-2.5 h-4 w-4 text-slate-500" />
          <input
            type="text"
            aria-label="Pesquisar por nome ou clube"
            placeholder="Filtrar nome ou clube..."
            value={searchQuery}
            onChange={(e) => onSearch(e.target.value)}
            className="w-full rounded-lg border border-slate-700 bg-slate-950 py-1.5 pl-8 pr-3 text-xs text-white placeholder-slate-500 focus:border-emerald-500 focus:outline-none"
          />
        </div>

        <select
          id="scouting-player"
          value={selectedPlayerId}
          onChange={(e) => onSelectPlayer(e.target.value)}
          disabled={matchingPlayers.length === 0}
          className="w-full rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-xs text-white focus:border-emerald-500 focus:outline-none"
        >
          {matchingPlayers.length === 0 && <option value="">Sem jogadores para selecionar</option>}
          {matchingPlayers.map((p) => (
            <option key={p.player_id} value={p.player_id}>
              {p.Player} ({p.Squad}) • {p.SubPos}
            </option>
          ))}
        </select>
        {playersLoading && <p role="status" className="text-xs text-slate-400">A carregar jogadores...</p>}
        {playersError && <p role="alert" className="text-xs text-rose-300">{playersError}</p>}
        {!playersLoading && !playersError && matchingPlayers.length === 0 && (
          <p role="status" className="text-xs text-slate-400">
            {playerCount === 0
              ? "Não há jogadores nesta posição."
              : "Nenhum jogador corresponde à pesquisa."}
          </p>
        )}
      </div>

      <div className="space-y-1.5">
        <label htmlFor="scouting-league" className="block text-xs font-medium text-slate-300">
          Liga dos Candidatos
        </label>
        <select
          id="scouting-league"
          value={league}
          onChange={(e) => onChange({ ...values, league: e.target.value })}
          className="w-full rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-xs text-white focus:border-emerald-500 focus:outline-none"
        >
          {LEAGUES.map((l) => (
            <option key={l} value={l}>
              {l}
            </option>
          ))}
        </select>
      </div>

      <div className="space-y-1.5">
        <div className="flex justify-between text-xs">
          <label htmlFor="scouting-max-age" className="text-slate-300">Idade Máxima</label>
          <span className="font-mono font-semibold text-emerald-400">
            {maxAge === 35 ? "Sem limite" : `≤ ${maxAge} anos`}
          </span>
        </div>
        <input
          id="scouting-max-age"
          type="range"
          min={18}
          max={35}
          value={maxAge}
          aria-valuetext={maxAge === 35 ? "Sem limite" : `${maxAge} anos`}
          onChange={(e) => onChange({ ...values, maxAge: Number(e.target.value) })}
          className="w-full accent-emerald-500"
        />
      </div>

      <div className="space-y-1.5">
        <div className="flex justify-between text-xs">
          <label htmlFor="scouting-min-minutes" className="text-slate-300">Minutos Acumulados</label>
          <span className="font-mono font-semibold text-emerald-400">
            ≥ {minMinutes} min
          </span>
        </div>
        <input
          id="scouting-min-minutes"
          type="range"
          min={900}
          max={6000}
          step={300}
          value={minMinutes}
          onChange={(e) => onChange({ ...values, minMinutes: Number(e.target.value) })}
          className="w-full accent-emerald-500"
        />
      </div>

      <div className="space-y-1.5">
        <div className="flex justify-between text-xs">
          <label htmlFor="scouting-top-n" className="text-slate-300">Número de Resultados</label>
          <span className="font-mono font-semibold text-emerald-400">
            Top {topN}
          </span>
        </div>
        <input
          id="scouting-top-n"
          type="range"
          min={5}
          max={25}
          step={5}
          value={topN}
          onChange={(e) => onChange({ ...values, topN: Number(e.target.value) })}
          className="w-full accent-emerald-500"
        />
      </div>

      <label className="flex cursor-pointer items-center gap-2.5 pt-1 text-xs text-slate-300">
        <input
          type="checkbox"
          checked={sameClusterOnly}
          onChange={(e) => onChange({ ...values, sameClusterOnly: e.target.checked })}
          className="h-4 w-4 rounded border-slate-700 bg-slate-950 accent-emerald-500"
        />
        <span>Apenas do mesmo Cluster Tático</span>
      </label>
    </aside>
  );
}
