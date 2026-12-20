export type PositionCode = "GK" | "CB" | "FB" | "DM_CM" | "AM" | "W" | "ST";

export interface PlayerSummary {
  player_id: string;
  Player: string;
  Nation: string;
  Pos: string;
  SubPos: string;
  Squad: string;
  Comp: string;
  Age: number;
  Total_Min: number;
  Cluster: number;
  Cluster_Label: string;
}

export interface PlayerDetail extends PlayerSummary {
  Total_MP: number;
  Total_Starts: number;
  Seasons_Included: string;
  PC1: number;
  PC2: number;
  raw_stats: Record<string, number>;
  percentile_stats: Record<string, number>;
  team_stats: Record<string, number>;
}

export interface SimilarPlayerItem extends PlayerSummary {
  Similarity_pct: number;
  raw_stats: Record<string, number>;
  percentile_stats: Record<string, number>;
}

export interface ScoutingResponse {
  target: PlayerDetail;
  feature_labels: string[];
  recommendations: SimilarPlayerItem[];
}

export interface ClusterPoint {
  player_id: string;
  Player: string;
  Squad: string;
  Comp: string;
  Age: number;
  Cluster: number;
  PC1: number;
  PC2: number;
}

export interface ClusterOverviewResponse {
  position: string;
  n_clusters: number;
  explained_variance_pct: number;
  cluster_labels: Record<number, string>;
  points: ClusterPoint[];
  cluster_profiles: Record<string, number>[];
}