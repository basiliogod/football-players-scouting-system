from pydantic import BaseModel

# Schema for player summary information
class PlayerSummary(BaseModel):
    player_id: str
    Player: str
    Nation: str
    Pos: str
    SubPos: str
    Squad: str
    Comp: str
    Age: float
    Total_Min: int
    Cluster: int
    Cluster_Label: str

# Schema for detailed player information
class PlayerDetail(PlayerSummary):
    Total_MP: int
    Total_Starts: int
    Seasons_Included: str
    PC1: float
    PC2: float
    raw_stats: dict[str, float]         # Métricas individuais reais (ex: Gls_p90)
    percentile_stats: dict[str, float]  # Percentis 0-100 para o Gráfico de Radar
    team_stats: dict[str, float]        # Métricas de contexto de equipa (PPM, +/-90, etc.)

# Schema for similar player recommendations
class SimilarPlayerItem(PlayerSummary):
    Similarity_pct: float
    raw_stats: dict[str, float]
    percentile_stats: dict[str, float]

# Schema for scouting response
class ScoutingResponse(BaseModel):
    target: PlayerDetail
    feature_labels: list[str]
    recommendations: list[SimilarPlayerItem]

# Schema for cluster point information
class ClusterPoint(BaseModel):
    player_id: str
    Player: str
    Squad: str
    Comp: str
    Age: float
    Cluster: int
    PC1: float
    PC2: float

# Schema for cluster overview response
class ClusterOverviewResponse(BaseModel):
    position: str
    n_clusters: int
    explained_variance_pct: float
    points: list[ClusterPoint]
    cluster_profiles: list[dict]
    cluster_labels: dict[int, str]