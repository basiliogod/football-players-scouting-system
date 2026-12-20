from fastapi import APIRouter, Depends, HTTPException, Query
from api.dependencies import get_model
from api.routes.players import _build_player_detail
from api.schemas import ScoutingResponse, SimilarPlayerItem
from src.scouting_model import PositionScoutingModel

router = APIRouter(prefix="/scouting", tags=["Scouting"])


@router.get("/{position}/{player_id}", response_model=ScoutingResponse)
def get_similar_players(
    position: str,
    player_id: str,
    top_n: int = Query(10, ge=1, le=50),
    max_age: int | None = Query(None, ge=15, le=45),
    min_minutes: int | None = Query(None, ge=0),
    league: str | None = Query(None),
    same_cluster_only: bool = Query(False),
    model: PositionScoutingModel = Depends(get_model),
):
    """
    Calcula e devolve os jogadores mais semelhantes ao jogador alvo com filtros dinâmicos.
    
    Entradas:
        position: str - Macro-posição dos jogadores 
        player_id: str - ID do jogador alvo
        top_n: int - Número de jogadores semelhantes a retornar
        max_age: int | None - Idade máxima dos jogadores semelhantes
        min_minutes: int | None - Mínimo de minutos jogados pelos jogadores semelhantes
        league: str | None - Liga para filtrar os jogadores semelhantes
        same_cluster_only: bool - Se verdadeiro, apenas considera jogadores no mesmo cluster
        model: PositionScoutingModel - Modelo carregado na memória para a posição especificada (injetado pelo Depends)
    Saída:
        ScoutingResponse - Objeto contendo o perfil do jogador alvo e uma lista de recomendados.
    """
    df = model.df_clustered
    match = df[df["player_id"] == player_id]
    if match.empty:
        raise HTTPException(status_code=404, detail=f"Jogador '{player_id}' não encontrado em {position}.")

    cluster_labels = model.get_cluster_labels()
    target_idx = match.index[0]
    target_row = df.loc[target_idx]
    target_detail = _build_player_detail(target_row, model.feature_cols, cluster_labels)

    scores = model.similarity_matrix[target_idx]
    results = df.copy()
    results["Similarity_pct"] = (((scores + 1) / 2) * 100).round(1)
    results = results[results.index != target_idx]

    if same_cluster_only:
        results = results[results["Cluster"] == target_row["Cluster"]]
    if max_age is not None:
        results = results[results["Age"] <= max_age]
    if min_minutes is not None:
        results = results[results["Total_Min"] >= min_minutes]
    if league and league.lower() != "todas":
        results = results[results["Comp"].str.contains(league, case=False, na=False)]

    results = results.sort_values("Similarity_pct", ascending=False).head(top_n)

    recommendations = [
        SimilarPlayerItem(
            player_id=r["player_id"],
            Player=r["Player"],
            Nation=str(r["Nation"]),
            Pos=str(r["Pos"]),
            SubPos=str(r.get("SubPos", r["Pos"])),
            Squad=str(r["Squad"]),
            Comp=str(r["Comp"]),
            Age=float(r["Age"]),
            Total_Min=int(r["Total_Min"]),
            Cluster=int(r["Cluster"]),
            Cluster_Label=cluster_labels[int(r["Cluster"])],
            Similarity_pct=float(r["Similarity_pct"]),
            raw_stats={col: round(float(r[col]), 3) for col in model.feature_cols},
            percentile_stats={col: float(r[f"{col}_pct"]) for col in model.feature_cols if f"{col}_pct" in r},
        )
        for _, r in results.iterrows()
    ]

    return ScoutingResponse(
        target=target_detail,
        feature_labels=model.feature_cols,
        recommendations=recommendations,
    )