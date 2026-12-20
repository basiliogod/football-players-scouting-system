from fastapi import APIRouter, Depends
from api.dependencies import get_model
from api.schemas import ClusterOverviewResponse, ClusterPoint
from src.scouting_model import PositionScoutingModel

router = APIRouter(prefix="/clusters", tags=["Clusters"])


@router.get("/{position}", response_model=ClusterOverviewResponse)
def get_clusters_overview(position: str,model: PositionScoutingModel = Depends(get_model),):
    """
    Devolve as coordenadas PCA 2D de todos os jogadores e as médias de cada cluster.
    Entrada:
        position: str - Posição do jogador (GK, CB, FB, DM_CM, AM, W, ST)
        model: PositionScoutingModel - Modelo carregado na memória para a posição especificada (injetado pelo Depends)
    Saída:
        ClusterOverviewResponse - Estrutura de dados contendo a visão geral dos clusters para a posição especificada, incluindo pontos individuais e perfis de cluster.
    """
    df = model.df_clustered
    profiles_df = model.get_cluster_profiles().reset_index()
    cluster_labels = model.get_cluster_labels()

    points = [
        ClusterPoint(
            player_id=r["player_id"],
            Player=r["Player"],
            Squad=str(r["Squad"]),
            Comp=str(r["Comp"]),
            Age=float(r["Age"]),
            Cluster=int(r["Cluster"]),
            PC1=float(r["PC1"]),
            PC2=float(r["PC2"]),
        )
        for _, r in df.iterrows()
    ]

    return ClusterOverviewResponse(
        position=model.position_code,
        n_clusters=model.n_clusters,
        explained_variance_pct=round(float(model.pca.explained_variance_ratio_.sum() * 100), 1),
        cluster_labels=cluster_labels,
        points=points,
        cluster_profiles=profiles_df.to_dict(orient="records"),
    )