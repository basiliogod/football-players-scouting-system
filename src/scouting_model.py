import joblib
import pandas as pd
import numpy as np
from pathlib import Path
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
from sklearn.metrics.pairwise import cosine_similarity

from src.position_splitter import PositionDatasetSplitter


class PositionScoutingModel:
    """
    Pipeline de Machine Learning para uma posição específica (GK, CB, FB, DM_CM, AM, W ou ST):
    - Remove metadados e métricas coletivas da equipa antes da modelação.
    - Aplica StandardScaler, PCA e K-Means.
    - Calcula a matriz de Similaridade de Cosseno e percentis por métrica.
    - Permite serializar e carregar o modelo treinado em disco (.joblib).
    """

    DEFAULT_CLUSTERS = {
    "GK": 3,
    "CB": 3,
    "FB": 3,
    "DM_CM": 3,
    "AM": 3,
    "W": 3,
    "ST": 3,
    }

    # Dicionário de mapeamento: (SubPosição, Métrica_Dominante) -> Rótulo Tático
    TACTICAL_ARCHETYPES = {
        "GK": {
            "SoTA_p90": "Guarda-Redes Reativo / Alto Volume de Defesas",
            "Saves_p90": "Guarda-Redes Reativo / Alto Volume de Defesas",
            "CS%": "Guarda-Redes de Equipa Dominante / Baliza Segura",
            "CS_p90": "Guarda-Redes de Equipa Dominante / Baliza Segura",
            "PKsv_p90": "Especialista em Penáltis e Saídas",
            "GA90": "Guarda-Redes Exposto / Defesa em Bloco Baixo",
        },
        "CB": {
            "TklW_p90": "Central Agressivo / Duelo e Desarme",
            "Int_p90": "Central Posicional / Antecipação e Corte",
            "Gls_p90": "Central Dominante no Jogo Aéreo / Bola Parada",
            "Ast_p90": "Central Construtor / Saída de Bola",
            "Sh/90": "Central Ofensivo / Ameaça Aérea",
        },
        "FB": {
            "Crs_p90": "Lateral Ofensivo / Ala Cruzador",
            "Ast_p90": "Lateral Criativo / Apoio ao Último Terço",
            "Gls_p90": "Ala de Profundidade / Chegada à Área",
            "TklW_p90": "Lateral Defensivo / Contenção e Desarme",
            "Int_p90": "Lateral Equilibrado / Cobertura Defensiva",
        },
        "DM_CM": {
            "TklW_p90": "Médio Recuperador / Pivô Defensivo",
            "Int_p90": "Médio Posicional / Equilíbrio e Interceção",
            "Ast_p90": "Médio Construtor / Organizador Recuado",
            "Gls_p90": "Médio Box-to-Box / Chegada à Área",
            "Sh/90": "Médio Box-to-Box / Remate Exterior",
        },
        "AM": {
            "Gls_p90": "Segundo Avançado / Médio Finalizador",
            "G-PK_p90": "Segundo Avançado / Médio Finalizador",
            "Ast_p90": "Criativo Clássico / Último Passe",
            "Crs_p90": "Médio Ofensivo Exterior / Cruzador",
            "TklW_p90": "Médio Ofensivo Pressionante / Intensidade",
        },
        "W": {
            "Gls_p90": "Extremo Invertido / Finalizador Interior",
            "Sh/90": "Extremo Vertical / Alta Cadência de Remate",
            "Crs_p90": "Extremo Puro / Largura e Cruzamento",
            "Ast_p90": "Extremo Criativo / Desequilíbrio e Assistência",
            "TklW_p90": "Ala de Trabalho / Compromisso Defensivo",
        },
        "ST": {
            "Gls_p90": "Ponta-de-Lança Matador / Referência de Área",
            "G-PK_p90": "Ponta-de-Lança Matador / Referência de Área",
            "Ast_p90": "Avançado Associativo / Falso 9",
            "Off_p90": "Avançado de Profundidade / Ataque às Costas",
            "TklW_p90": "Avançado Pressionante / Primeira Linha de Pressão",
        },
    }

    def __init__(self, position_code: str, n_clusters: int | None = None, variance_threshold: float = 0.85, random_state: int = 42):
        """
        Inicializa o modelo de scouting para uma posição específica, definindo o número de clusters e a variância explicada pelo PCA.
        Entradas:
        - position_code: Código da posição (GK, CB, FB, DM_CM, AM, W, ST).
        - n_clusters: Número de clusters para K-Means (opcional, padrão definido por posição).
        - variance_threshold: Percentagem de variância explicada pelo PCA (padrão 85%).
        - random_state: Semente para reprodutibilidade.
        """
        self.position_code = position_code.upper().strip()
        if self.position_code not in self.DEFAULT_CLUSTERS:
            raise ValueError(f"Posição inválida '{position_code}'. Escolhe entre: {list(self.DEFAULT_CLUSTERS.keys())}")

        self.n_clusters = n_clusters if n_clusters is not None else self.DEFAULT_CLUSTERS[self.position_code]
        self.variance_threshold = variance_threshold
        self.random_state = random_state

        self.scaler = StandardScaler()
        self.pca = PCA(n_components=self.variance_threshold, random_state=self.random_state)
        self.kmeans = KMeans(n_clusters=self.n_clusters, random_state=self.random_state, n_init=15)

        self.feature_cols: list[str] = []
        self.df_clustered: pd.DataFrame | None = None
        self.X_scaled: np.ndarray | None = None
        self.X_pca: np.ndarray | None = None
        self.similarity_matrix: np.ndarray | None = None

    def _extract_individual_features(self, df: pd.DataFrame) -> list[str]:
        """
        Isola exclusivamente as métricas individuais da posição, excluindo metadados
        e métricas de contexto coletivo da equipa (PPM, W_p90, +/-90, On-Off, etc.).
        Entradas:
        - df: DataFrame contendo os dados da posição.
        Saídas:
        - Lista de colunas de métricas individuais válidas para modelação.
        """
        excluded_cols = set(PositionDatasetSplitter.META_COLS) | set(PositionDatasetSplitter.TEAM_CONTEXT_COLS)
        # Excluir também colunas derivadas caso o DataFrame já tenha sido processado antes
        excluded_suffixes = ("_pct",)
        excluded_exact = {"Cluster", "PC1", "PC2"}

        features = [
            c for c in df.columns
            if c not in excluded_cols
            and c not in excluded_exact
            and not c.endswith(excluded_suffixes)
            and pd.api.types.is_numeric_dtype(df[c])
        ]
        # Garantir que não existem colunas com variância zero
        return [c for c in features if df[c].std() > 0]

    def evaluate_k_options(self, df_pos: pd.DataFrame, k_min: int = 2, k_max: int = 7) -> pd.DataFrame:
        """
        Calcula Inércia (Cotovelo) e Silhouette Score para apoiar a escolha de K.
        Entradas:
        - df_pos: DataFrame contendo os dados da posição.
        - k_min: Número mínimo de clusters a testar.
        - k_max: Número máximo de clusters a testar.
        Saídas:
        - DataFrame com métricas de avaliação para cada valor de K.
        """
        features = self._extract_individual_features(df_pos)
        X_scaled = self.scaler.fit_transform(df_pos[features].fillna(0))
        X_pca = self.pca.fit_transform(X_scaled)

        metrics = []
        for k in range(k_min, k_max + 1):
            km = KMeans(n_clusters=k, random_state=self.random_state, n_init=15)
            labels = km.fit_predict(X_pca)
            sil = silhouette_score(X_pca, labels)
            metrics.append({
                "Posição": self.position_code,
                "K": k,
                "Inércia": round(km.inertia_, 2),
                "Silhouette_Score": round(sil, 4)
            })
        return pd.DataFrame(metrics)

    def fit(self, df_pos: pd.DataFrame) -> pd.DataFrame:
        """
        Treina o pipeline completo (Scaler -> PCA -> K-Means -> Similaridade de Cosseno)
        usando apenas métricas individuais da posição.
        Entradas:
        - df_pos: DataFrame contendo os dados da posição.
        Saídas:
        - DataFrame enriquecido com clusters, percentis e coordenadas PCA.
        """
        df = df_pos.copy().reset_index(drop=True)
        self.feature_cols = self._extract_individual_features(df)

        # Padronizar as métricas individuais e aplicar PCA
        X_raw = df[self.feature_cols].fillna(0)
        self.X_scaled = self.scaler.fit_transform(X_raw)
        self.X_pca = self.pca.fit_transform(self.X_scaled)

        # Treinar K-Means no espaço reduzido pelo PCA
        clusters = self.kmeans.fit_predict(self.X_pca)

        # Calcular percentis (0-100) das métricas individuais para os Gráficos de Radar
        pct_dict = {
            f"{col}_pct": (df[col].rank(pct=True) * 100).round(1)
            for col in self.feature_cols
        }

        extra_df = pd.DataFrame({
            "Cluster": clusters,
            "PC1": np.round(self.X_pca[:, 0], 4),
            "PC2": np.round(self.X_pca[:, 1], 4) if self.X_pca.shape[1] > 1 else 0.0,
            **pct_dict
        }, index=df.index)

        self.df_clustered = pd.concat([df, extra_df], axis=1)

        # Calcular matriz de Similaridade de Cosseno sobre as métricas individuais padronizadas
        self.similarity_matrix = cosine_similarity(self.X_scaled)

        return self.df_clustered

    def get_cluster_profiles(self) -> pd.DataFrame:
        """
        Devolve a média das métricas individuais por cluster para interpretar cada perfil tático.
        Saidas:
        - DataFrame com a média das métricas individuais e o número de jogadores por cluster.
        """
        if self.df_clustered is None:
            raise RuntimeError("O modelo ainda não foi treinado.")
        summary = self.df_clustered.groupby("Cluster")[self.feature_cols].mean().round(2)
        summary.insert(0, "Num_Jogadores", self.df_clustered.groupby("Cluster").size())
        return summary

    def get_cluster_labels(self) -> dict[int, str]:
        """
        Atribui automaticamente um nome tático semântico a cada cluster com base
        na métrica individual mais acima da média da posição (maior Z-score do centroide).
        Garante rótulos únicos mesmo que dois clusters partilhem a mesma métrica de topo.

        Entradas:
        - Nenhuma.
        Saídas:
        - Dicionário com {cluster_id: rótulo_tático}.
        """
        if self.df_clustered is None or self.X_scaled is None:
            raise RuntimeError("O modelo ainda não foi treinado.")

        df_scaled = pd.DataFrame(self.X_scaled, columns=self.feature_cols)
        df_scaled["Cluster"] = self.df_clustered["Cluster"].values
        centroids = df_scaled.groupby("Cluster").mean()

        archetype_map = self.TACTICAL_ARCHETYPES.get(self.position_code, {})
        labels: dict[int, str] = {}
        used_names: set[str] = set()

        for cluster_id, row in centroids.iterrows():
            # Ordenar métricas da mais positiva para a menos positiva no centroide
            sorted_metrics = row.sort_values(ascending=False).index.tolist()
            assigned_name = None

            for metric in sorted_metrics:
                candidate = archetype_map.get(metric)
                if candidate and candidate not in used_names:
                    assigned_name = candidate
                    break

            # Fallback caso todas as métricas mapeadas já tenham sido atribuídas
            if not assigned_name:
                top_m = sorted_metrics[0].replace("_p90", "/90")
                assigned_name = f"Perfil {self.position_code} (Destaque: {top_m})"

            used_names.add(assigned_name)
            labels[int(cluster_id)] = assigned_name

        return labels

    def find_similar_players(self, player_name: str, top_n: int = 10,  max_age: int | None = None, league: str | None = None, same_cluster_only: bool = False) -> pd.DataFrame:
        """
        Devolve os Top N jogadores mais semelhantes ao jogador alvo.
        Entradas:
        - player_name: Nome do jogador alvo.
        - top_n: Número de jogadores mais semelhantes a serem devolvidos.
        - max_age: Idade máxima dos jogadores a serem considerados.
        - league: Liga da qual os jogadores devem pertencer.
        - same_cluster_only: Se True, considera apenas jogadores do mesmo cluster do jogador alvo.
        Saídas:
        - DataFrame com os jogadores mais semelhantes ao jogador alvo.
        """
        if self.df_clustered is None or self.similarity_matrix is None:
            raise RuntimeError("O modelo ainda não foi treinado ou carregado.")

        matches = self.df_clustered[self.df_clustered["Player"].str.lower() == player_name.strip().lower()]
        if matches.empty:
            matches = self.df_clustered[self.df_clustered["Player"].str.contains(player_name.strip(), case=False, na=False)]
            if matches.empty:
                raise ValueError(f"Jogador '{player_name}' não encontrado no grupo '{self.position_code}'.")

        target_idx = matches.index[0]
        target_cluster = self.df_clustered.loc[target_idx, "Cluster"]

        scores = self.similarity_matrix[target_idx]
        results = self.df_clustered.copy()
        results["Similarity_%"] = (((scores + 1) / 2) * 100).round(1)

        # Excluir o próprio jogador
        results = results[results.index != target_idx]

        if same_cluster_only:
            results = results[results["Cluster"] == target_cluster]
        if max_age is not None:
            results = results[results["Age"] <= max_age]
        if league is not None and league.lower() != "todas":
            results = results[results["Comp"].str.contains(league, case=False, na=False)]

        display_cols = ["Player", "Age", "Nation", "Squad", "Comp", "Pos", "Cluster", "Similarity_%"] + self.feature_cols[:6]
        return results.sort_values("Similarity_%", ascending=False)[display_cols].head(top_n)

    def save(self, models_dir: str = "models", processed_dir: str = "data/clustered") -> Path:
        """
        Serializa o modelo completo (.joblib) e guarda o CSV com clusters e percentis.
        Entradas:
        - models_dir: Diretório onde o modelo serializado será guardado.
        - processed_dir: Diretório onde o CSV enriquecido será guardado.
        Saídas:
        - Caminho do arquivo do modelo serializado.
        """
        if self.df_clustered is None:
            raise RuntimeError("Não é possível guardar um modelo que ainda não foi treinado.")

        models_path = Path(models_dir)
        models_path.mkdir(parents=True, exist_ok=True)
        model_file = models_path / f"scouting_model_{self.position_code.lower()}.joblib"

        # Guardar o objeto completo da classe (inclui scaler, pca, kmeans, similarity_matrix e df_clustered)
        joblib.dump(self, model_file, compress=3)

        # Exportar também o CSV enriquecido para consulta rápida ou análise nos notebooks
        proc_path = Path(processed_dir)
        proc_path.mkdir(parents=True, exist_ok=True)
        csv_file = proc_path / f"clustered_{self.position_code.lower()}.csv"
        self.df_clustered.to_csv(csv_file, index=False)

        return model_file

    @classmethod
    def load(cls, position_code: str, models_dir: str = "models") -> "PositionScoutingModel":
        """
        Carrega um modelo serializado previamente guardado em disco.
        
        Entradas:
        - position_code: Código da posição.
        - models_dir: Diretório onde o modelo serializado está guardado.
        Saídas:
        - Instância da classe PositionScoutingModel carregada.
        """
        pos = position_code.upper().strip()
        model_file = Path(models_dir) / f"scouting_model_{pos.lower()}.joblib"
        if not model_file.exists():
            raise FileNotFoundError(
                f"Modelo serializado não encontrado em '{model_file}'. "
                "Treina e guarda os modelos primeiro."
            )
        return joblib.load(model_file)