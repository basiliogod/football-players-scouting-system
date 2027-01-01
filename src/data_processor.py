import os
import pandas as pd
import numpy as np
from pathlib import Path


class ScoutingDataProcessor:
    """
    Classe para processar dados de scouting de jogadores de futebol.
    Esta classe é responsável por:
    1. Carregar datasets brutos de diferentes épocas.
    2. Limpar metadados redundantes e filtrar jogadores com minutos suficientes.
    3. Consolidar métricas de jogadores que mudaram de clube a meio da época.
    4. Calcular métricas Per 90 e ponderar por recência (50/30/20, 60/40, 100).
    5. Exportar o dataset geral processado para um CSV.
    """

    PLAYER_NAME_ALIASES = {
        # Acentos e grafias alternativas
        "che adams": "Ché Adams",
        "moussa niakhate": "Moussa Niakhaté",
        "kaishu sano": "Kaishū Sano",
        "alex baena": "Álex Baena",
        "igor matanovic": "Igor Matanović",
        "matvei safonov": "Matvey Safonov",
        "yeremi pino": "Yéremy Pino",
        "enrico del prato": "Enrico Delprato",

        # Diminutivos, nomes compostos e nomes curtos
        "javier guerra": "Javi Guerra",
        "andrew robertson": "Andy Robertson",
        "hákon arnar haraldsson": "Hákon Haraldsson",
        "nicolás paz": "Nico Paz",
        "nicolas paz": "Nico Paz",
        "leo skiri østigård": "Leo Østigård",
        "abdoulaye niakhate ndiaye": "Abdoulaye Ndiaye",
        "alejandro jiménez": "Álex Jiménez",
        "mohamed amine sbai": "Amine Sbai",
        "abdulai juma bah": "Juma Bah",
    }

    def __init__(self, raw_dir: str = "data/raw", processed_dir: str = "data/processed", min_total_minutes: int = 900):
        """
        Inicializa o processador de dados de scouting.

        Entradas:
            raw_dir (str): Diretório onde os dados brutos estão armazenados.
            processed_dir (str): Diretório onde os dados processados serão salvos.
            min_total_minutes (int): Mínimo de minutos totais necessários para incluir um jogador.
        """
        self.raw_dir = Path(raw_dir)
        self.processed_dir = Path(processed_dir)
        self.processed_file = self.processed_dir / "players_weighted_profile.csv"
        self.min_total_minutes = min_total_minutes

        # Mapeamento dos ficheiros e ordem cronológica (1 = mais antiga, 3 = mais recente)
        self.seasons_config = [
            {"season": "2024_2025", "file": "players_data-2024_2025.csv", "order": 1},
            {"season": "2025_2026", "file": "players_data-2025_2026.csv", "order": 2},
            {"season": "2026_2027", "file": "players_data-2026_2027.csv", "order": 3},
        ]

    def _is_redundant_or_duplicate_col(self, col_name: str) -> bool:
        """
        Identifica colunas repetidas de identificação/tempo das sub-tabelas do FBref
        e estatísticas duplicadas entre tabelas (ex: Gls vs Gls_stats_shooting).

        Entradas:
            col_name (str): Nome da coluna a verificar.
        Saídas:
            bool: True se a coluna for redundante ou duplicada, False caso contrário.
        """
        base_meta = {"Rk", "Player", "Nation", "Pos", "Squad", "Comp", "Age", "Born", "player_id"}
        if col_name in base_meta:
            return True

        redundant_prefixes = (
            "Rk_", "Nation_", "Pos_", "Comp_", "Age_", "Born_",
            "MP_stats_", "Starts_stats_", "Min_stats_", "90s_stats_"
        )
        if col_name.startswith(redundant_prefixes):
            return True

        # Métricas duplicadas entre a tabela principal e as sub-tabelas
        duplicate_stats = {
            "CrdR_stats_misc", "CrdY_stats_misc",
            "Gls_stats_shooting", "PK_stats_shooting",
            "PKatt_stats_shooting", "PKatt_stats_keeper"
        }
        return col_name in duplicate_stats
    
    def _is_rate_or_average_col(self, col_name: str) -> bool:
        """
        Identifica colunas que já são percentagens, médias por jogo/90m ou diferenciais.
        
        Entradas:
            col_name (str): Nome da coluna a verificar.
        Saidas:
            bool: True se a coluna for uma taxa ou média, False caso contrário.
        """
        exact_rates = {"Mn/MP", "Mn/Start", "Mn/Sub", "PPM", "+/-", "+/-90", "On-Off", "GA90"}
        if col_name in exact_rates:
            return True
        if "%" in col_name or "/90" in col_name or col_name.startswith("G/"):
            return True
        return False

    def _canonicalize_player_names(self, df: pd.DataFrame) -> pd.DataFrame:
        df = df.copy()
        df["Player"] = df["Player"].apply(
            lambda name: self.PLAYER_NAME_ALIASES.get(str(name).strip().lower(), str(name).strip())
        )
        return df

    def _clean_and_aggregate_season(self, df: pd.DataFrame, season_name: str, order: int) -> pd.DataFrame:
        """
        Limpa uma época e consolida jogadores que mudaram de clube a meio da época.

        Entradas:
            df (pd.DataFrame): DataFrame bruto da época.
            season_name (str): Nome da época (ex: "2024_2025").
            order (int): Ordem cronológica da época (1 = mais antiga, 3 = mais recente).
        Saídas:
            pd.DataFrame: DataFrame limpo e agregado da época.
        """
        df = df.copy()
        df = self._canonicalize_player_names(df)
        df["Born"] = pd.to_numeric(df["Born"], errors="coerce").fillna(0).astype(int)
        df["Min"] = pd.to_numeric(df["Min"], errors="coerce").fillna(0)
        df = df[df["Min"] > 0].copy()

        # Filtrar colunas numéricas válidas e excluir totais que já existem em taxa (/90)
        already_have_rate = {"Sh", "SoT", "GA"}
        numeric_cols = [
            c for c in df.columns
            if not self._is_redundant_or_duplicate_col(c)
            and c not in already_have_rate
            and pd.api.types.is_numeric_dtype(df[c])
        ]

        # Separar colunas de taxa/média das colunas de soma
        rate_cols = [c for c in numeric_cols if self._is_rate_or_average_col(c)]
        sum_cols = [c for c in numeric_cols if c not in rate_cols]

        meta_keep = ["Player", "Nation", "Pos", "Squad", "Comp", "Age", "Born"]
        df_clean = df[meta_keep + sum_cols + rate_cols].sort_values("Min", ascending=False).copy()
        df_clean.insert(0, "player_id", df_clean["Player"].str.strip() + "_" + df_clean["Born"].astype(str))

        # Agregar metadados, somas e médias separadamente (evita o PerformanceWarning do pandas)
        grouped = df_clean.groupby("player_id", sort=False)

        df_meta = grouped.agg({
            "Player": "first",
            "Nation": "first",
            "Pos": "first",
            "Squad": "first",
            "Comp": "first",
            "Age": "max",
            "Born": "first",
        })
        df_sums = grouped[sum_cols].sum()
        df_rates = grouped[rate_cols].mean()

        df_season = pd.concat([df_meta, df_sums, df_rates], axis=1).reset_index()

        # Calcular métricas Per 90 em bloco
        ignore_per90 = {"MP", "Starts", "Min", "90s", "Compl", "Subs", "unSub"}
        per90_dict = {
            f"{col}_p90": (df_season[col] / df_season["Min"]) * 90.0
            for col in sum_cols
            if col not in ignore_per90
        }

        # Remover colunas de soma que não são relevantes para o dataset final (ex: contagem de suplentes/jogos completos)
        cols_to_drop = [c for c in sum_cols if c not in ignore_per90]
        df_base = df_season.drop(columns=cols_to_drop)
        df_extra = pd.DataFrame({
            **per90_dict,
            "season": season_name,
            "season_order": order
        }, index=df_base.index)

        return pd.concat([df_base, df_extra], axis=1)

    def _assign_dynamic_weights(self, df_all: pd.DataFrame) -> pd.DataFrame:
        """
        Atribui pesos: 50/30/20 (3 épocas), 60/40 (2 épocas), 100 (1 época).
        
        Entradas:
            df_all (pd.DataFrame): DataFrame com todos os dados de todas as épocas.
        Saídas:
            pd.DataFrame: DataFrame com os pesos atribuídos.
        """

        # Ordenar por jogador e ordem da época para calcular o número de épocas jogadas e a classificação da época
        df_all = df_all.sort_values(["player_id", "season_order"]).copy()
        df_all["seasons_played"] = df_all.groupby("player_id")["season_order"].transform("count")
        df_all["season_rank"] = df_all.groupby("player_id")["season_order"].rank(method="first")

        # Atribuir pesos com base no número de épocas jogadas e na classificação da época
        conditions = [
            (df_all["seasons_played"] == 1),
            (df_all["seasons_played"] == 2) & (df_all["season_rank"] == 1),
            (df_all["seasons_played"] == 2) & (df_all["season_rank"] == 2),
            (df_all["seasons_played"] == 3) & (df_all["season_rank"] == 1),
            (df_all["seasons_played"] == 3) & (df_all["season_rank"] == 2),
            (df_all["seasons_played"] == 3) & (df_all["season_rank"] == 3),
        ]

        # Pesos correspondentes: 100% (1 época), 60%/40% (2 épocas), 50%/30%/20% (3 épocas)
        weights = [1.00, 0.40, 0.60, 0.20, 0.30, 0.50]
        df_all["weight"] = np.select(conditions, weights, default=0.0)

        return df_all

    def build_dataset(self) -> pd.DataFrame:
        """
        Executa todo o pipeline de junção, ponderação e exportação.
            1. Carrega e limpa os datasets das 3 épocas.
            2. Consolida jogadores que mudaram de clube a meio da época.
            3. Filtra jogadores com menos de min_total_minutes acumulados.
            4. Calcula métricas Per 90 e pondera por recência.
            5. Exporta o dataset final.
        Saídas:
            pd.DataFrame: DataFrame final processado com todos os jogadores e métricas.
        """
        season_dfs = []
        common_cols = None

        print("A carregar e limpar os datasets das 3 temporadas...")
        for cfg in self.seasons_config:
            file_path = self.raw_dir / cfg["file"]
            if not file_path.exists():
                raise FileNotFoundError(f"Ficheiro não encontrado: {file_path}")

            raw_df = pd.read_csv(file_path)
            cleaned_df = self._clean_and_aggregate_season(raw_df, cfg["season"], cfg["order"])
            season_dfs.append(cleaned_df)

            cols_set = set(cleaned_df.columns)
            common_cols = cols_set if common_cols is None else common_cols.intersection(cols_set)

        # Garantir que todas as épocas têm pelo menos as mesmas colunas para alinhamento
        meta_cols = [
            "player_id", "Player", "Nation", "Pos", "Squad", "Comp",
            "Age", "Born", "Min", "MP", "Starts", "season", "season_order"
        ]
        # Excluir também colunas de contagem de suplentes/jogos completos das features de rendimento
        non_performance_cols = {"90s", "Compl", "Subs", "unSub"}
        feature_cols = sorted([
            c for c in common_cols
            if c not in meta_cols and c not in non_performance_cols
        ])

        aligned_dfs = [df[meta_cols + feature_cols] for df in season_dfs]
        df_all = pd.concat(aligned_dfs, ignore_index=True)

        # Filtrar jogadores sem minutos mínimos acumulados nas épocas disponíveis
        total_mins = df_all.groupby("player_id")["Min"].transform("sum")
        df_all = df_all[total_mins >= self.min_total_minutes].copy()

        # Calcular métricas ponderadas por recência e exportar o dataset final
        print("A calcular pesos dinâmicos por recência (50/30/20 | 60/40 | 100)...")
        df_weighted = self._assign_dynamic_weights(df_all)

        for col in feature_cols:
            df_weighted[col] = df_weighted[col].fillna(0) * df_weighted["weight"]

        df_weighted = df_weighted.sort_values("season_order", ascending=False)

        final_agg = {
            "Player": "first",
            "Nation": "first",
            "Pos": "first",
            "Squad": "first",
            "Comp": "first",
            "Age": "first",
            "Born": "first",
            "Min": "sum",
            "MP": "sum",
            "Starts": "sum",
            "season": lambda x: ", ".join(sorted(x)),
        }
        for col in feature_cols:
            final_agg[col] = "sum"

        df_final = df_weighted.groupby("player_id", as_index=False).agg(final_agg)
        df_final.rename(
            columns={"season": "Seasons_Included", "Min": "Total_Min", "MP": "Total_MP", "Starts": "Total_Starts"},
            inplace=True
        )

        self.processed_dir.mkdir(parents=True, exist_ok=True)
        df_final.to_csv(self.processed_file, index=False)
        print(f"Dataset processado com sucesso: {len(df_final)} jogadores e {len(feature_cols)} métricas guardadas em '{self.processed_file}'.")

        return df_final

    def load_processed(self) -> pd.DataFrame:
        """
        Carrega o dataset já processado da pasta data/processed.

        Saídas:
            pd.DataFrame: DataFrame com os dados processados.
        """
        if not self.processed_file.exists():
            raise FileNotFoundError(
                f"Ainda não existe nenhum ficheiro processado em '{self.processed_file}'. "
                "Escolhe a opção de juntar os datasets primeiro."
            )
        print(f"A carregar dataset já processado de '{self.processed_file}'...")
        return pd.read_csv(self.processed_file)