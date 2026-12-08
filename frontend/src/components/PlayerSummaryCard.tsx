import { Activity, Shield } from "lucide-react";
import type { PlayerDetail } from "@/types/scouting";

export default function PlayerSummaryCard({ target }: { target: PlayerDetail }) {
  return (
    <div className="grid grid-cols-2 gap-4 rounded-xl border border-slate-800 bg-slate-900/70 p-5 sm:grid-cols-5">
      <div className="col-span-2">
        <span className="inline-flex items-center gap-1.5 rounded-full bg-emerald-500/15 px-2.5 py-0.5 text-xs font-semibold text-emerald-400">
          <Shield className="h-3.5 w-3.5" /> Jogador Alvo • Cluster{" "}
          {target.Cluster}
        </span>
        <h2 className="mt-2 text-2xl font-bold text-white">
          {target.Player}
        </h2>
        <p className="text-xs text-slate-400">
          {target.Squad} • {target.Comp} •{" "}
          {target.Nation}
        </p>
        <p className="mt-1 text-[11px] text-slate-500">
          Épocas: {target.Seasons_Included}
        </p>
      </div>

      <div className="rounded-lg bg-slate-950/60 p-3">
        <span className="text-xs text-slate-400">Idade / Posição</span>
        <p className="mt-1 font-mono text-lg font-bold text-white">
          {target.Age}a{" "}
          <span className="text-xs font-normal text-slate-400">
            ({target.Pos})
          </span>
        </p>
      </div>

      <div className="rounded-lg bg-slate-950/60 p-3">
        <span className="text-xs text-slate-400">Minutos Ponderados</span>
        <p className="mt-1 font-mono text-lg font-bold text-white">
          {target.Total_Min}
        </p>
        <span className="text-[11px] text-slate-500">
          {target.Total_MP} jogos ({target.Total_Starts} tit.)
        </span>
      </div>

      <div className="rounded-lg bg-slate-950/60 p-3">
        <span className="flex items-center gap-1 text-xs text-slate-400">
          <Activity className="h-3 w-3 text-sky-400" /> Contexto Equipa
        </span>
        <p className="mt-1 font-mono text-lg font-bold text-sky-400">
          {target.team_stats["PPM"] ?? "-"} PPM
        </p>
        <span className="text-[11px] text-slate-500">
          +/-90: {target.team_stats["+/-90"] ?? "-"} | Min%:{" "}
          {target.team_stats["Min%"] ?? "-"}%
        </span>
      </div>
    </div>
  );
}
