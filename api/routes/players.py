from fastapi import APIRouter, Depends, HTTPException, Query
from api.dependencies import VALID_POSITIONS, get_model
from api.schemas import PlayerSummary, PlayerDetail
from src.scouting_model import PositionScoutingModel
from src.position_splitter import PositionDatasetSplitter

router = APIRouter(prefix="/players", tags=["Players"])


def _build_player_detail(row, feature_cols: list[str], cluster_labels: dict[int, str]) -> PlayerDetail:
    """
    Constrói um objeto PlayerDetail a partir de uma linha do DataFrame e das colunas de características.
    Entradas:
        row: pd.Series - Linha do DataFrame contendo os dados do jogador
        feature_cols: list[str] - Lista de colunas de características a serem incluídas nos raw_stats e percentile_stats
    Saída:
        PlayerDetail - Objeto contendo informações detalhadas do jogador, incluindo métricas reais, percentis e contexto de equipa.
    """
    raw_stats = {col: round(float(row[col]), 3) for col in feature_cols}
    pct_stats = {col: float(row[f"{col}_pct"]) for col in feature_cols if f"{col}_pct" in row}
    team_stats = {
        col: round(float(row[col]), 3)
        for col in PositionDatasetSplitter.TEAM_CONTEXT_COLS
        if col in row
    }
    cluster_id = int(row["Cluster"])

    return PlayerDetail(
        player_id=row["player_id"],
        Player=row["Player"],
        Nation=str(row["Nation"]),
        Pos=str(row["Pos"]),
        SubPos=str(row.get("SubPos", row["Pos"])),
        Squad=str(row["Squad"]),
        Comp=str(row["Comp"]),
        Age=float(row["Age"]),
        Total_Min=int(row["Total_Min"]),
        Total_MP=int(row["Total_MP"]),
        Total_Starts=int(row["Total_Starts"]),
        Seasons_Included=str(row["Seasons_Included"]),
        Cluster=cluster_id,
        Cluster_Label=cluster_labels[cluster_id],
        PC1=float(row["PC1"]),
        PC2=float(row["PC2"]),
        raw_stats=raw_stats,
        percentile_stats=pct_stats,
        team_stats=team_stats,
    )


@router.get("/all", response_model=list[PlayerSummary])
def list_all_players(search: str | None = Query(None, description="Filtrar por nome ou clube"),):
    """
    Lista todos os jogadores únicos de todas as 7 subposições numa única pesquisa.
    
    Entradas:
        search: str | None - Texto para filtrar por nome ou clube
    Saída:
        list[PlayerSummary] - Lista de resumos de jogadores que atendem aos critérios de filtro, abrangendo todas as subposições.
    """
    results: list[PlayerSummary] = []

    for pos in VALID_POSITIONS:
        model = get_model(pos)
        df = model.df_clustered
        cluster_labels = model.get_cluster_labels()

        if search:
            mask = (
                df["Player"].str.contains(search, case=False, na=False)
                | df["Squad"].str.contains(search, case=False, na=False)
            )
            df = df[mask]

        for _, r in df.iterrows():
            results.append(
                PlayerSummary(
                    player_id=r["player_id"],
                    Player=r["Player"],
                    Nation=str(r["Nation"]),
                    Pos=str(r["Pos"]),
                    SubPos=pos,
                    Squad=str(r["Squad"]),
                    Comp=str(r["Comp"]),
                    Age=float(r["Age"]),
                    Total_Min=int(r["Total_Min"]),
                    Cluster=int(r["Cluster"]),
                    Cluster_Label=cluster_labels[int(r["Cluster"])],
                )
            )

    results.sort(key=lambda p: p.Player)
    return results

@router.get("/{position}", response_model=list[PlayerSummary])
def list_players_by_position(
    position: str,
    search: str | None = Query(None, description="Filtrar por nome ou clube"),
    league: str | None = Query(None, description="Filtrar por liga"),
    max_age: int | None = Query(None, description="Idade máxima"),
    model: PositionScoutingModel = Depends(get_model),
):
    """
    Lista todos os jogadores disponíveis numa macro-posição com filtros opcionais.
    
    Entradas:
        position: str - Macro-posição dos jogadores 
        search: str | None - Texto para filtrar por nome ou clube
        league: str | None - Liga para filtrar
        max_age: int | None - Idade máxima
        model: PositionScoutingModel - Modelo carregado na memória para a posição especificada (injetado pelo Depends)
    Saída:
        list[PlayerSummary] - Lista de resumos de jogadores que atendem aos critérios de filtro.
    """
    df = model.df_clustered.copy()
    cluster_labels = model.get_cluster_labels()

    if search:
        mask = (
            df["Player"].str.contains(search, case=False, na=False) |
            df["Squad"].str.contains(search, case=False, na=False)
        )
        df = df[mask]
    if league and league.lower() != "todas":
        df = df[df["Comp"].str.contains(league, case=False, na=False)]
    if max_age is not None:
        df = df[df["Age"] <= max_age]

    df = df.sort_values("Player")
    return [
        PlayerSummary(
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
        )
        for _, r in df.iterrows()
    ]


@router.get("/{position}/{player_id}", response_model=PlayerDetail)
def get_player_profile(
    position: str,
    player_id: str,
    model: PositionScoutingModel = Depends(get_model),
):
    """
    Devolve as métricas reais, percentis e contexto de equipa de um jogador específico.
    Entradas:
        position: str - Macro-posição dos jogadores
        player_id: str - ID do jogador
        model: PositionScoutingModel - Modelo carregado na memória para a posição especificada (injetado pelo Depends)
    Saída:
        PlayerDetail - Objeto contendo informações detalhadas do jogador, incluindo métricas reais, percentis e contexto de equipa.
    """
    df = model.df_clustered
    match = df[df["player_id"] == player_id]
    if match.empty:
        raise HTTPException(status_code=404, detail=f"Jogador '{player_id}' não encontrado em {position}.")

    cluster_labels = model.get_cluster_labels()
    return _build_player_detail(match.iloc[0], model.feature_cols, cluster_labels)
