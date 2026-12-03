import pandas as pd
from pathlib import Path


class PositionDatasetSplitter:
    """
    Segmenta o dataset geral ponderado em 4 datasets específicos por posição
    (GK, DF, MF, FW), mantendo metadados, métricas individuais relevantes para a posição
    e métricas de rendimento/contexto de equipa (para visualização e filtros futuros).
    """

    # Colunas de metadados do jogador (mantidas nos CSVs, serão excluídas no clustering)
    META_COLS = [
        "player_id", "Player", "Nation", "Pos", "Squad", "Comp",
        "Age", "Born", "Total_Min", "Total_MP", "Total_Starts", "Seasons_Included"
    ]

    # Métricas de contexto/rendimento coletivo da equipa (mantidas nos CSVs, serão excluídas no clustering)
    TEAM_CONTEXT_COLS = [
        "PPM", "W_p90", "D_p90", "L_p90",
        "onG_p90", "onGA_p90", "+/-", "+/-90", "On-Off",
        "Min%", "Mn/MP", "Mn/Start", "Mn/Sub"
    ]

    # Métricas individuais relevantes por posição
    POSITION_INDIVIDUAL_COLS = {
        "GK": [
            "GA90", "SoTA_p90", "Saves_p90", "Save%", "CS_p90", "CS%",
            "PKatt_p90", "PKA_p90", "PKsv_p90", "PKm_p90",
            "CrdY_p90", "CrdR_p90", "OG_p90"
        ],
        "DF": [
            "TklW_p90", "Int_p90", "Crs_p90", "Fls_p90", "Fld_p90",
            "CrdY_p90", "CrdR_p90", "2CrdY_p90", "OG_p90",
            "Gls_p90", "Ast_p90", "G+A_p90", "Sh/90", "SoT/90"
        ],
        "MF": [
            "Gls_p90", "G-PK_p90", "Ast_p90", "G+A_p90", "G+A-PK_p90",
            "Sh/90", "SoT/90", "SoT%", "G/Sh", "G/SoT",
            "Crs_p90", "TklW_p90", "Int_p90", "Fld_p90", "Fls_p90",
            "CrdY_p90", "CrdR_p90", "2CrdY_p90", "Off_p90"
        ],
        "FW": [
            "Gls_p90", "G-PK_p90", "PK_p90", "PKatt_p90",
            "Ast_p90", "G+A_p90", "G+A-PK_p90",
            "Sh/90", "SoT/90", "SoT%", "G/Sh", "G/SoT",
            "Off_p90", "Fld_p90", "Fls_p90", "Crs_p90",
            "TklW_p90", "Int_p90", "CrdY_p90", "CrdR_p90"
        ],
    }

    # Dicionário de ficheiros de saída por posição
    OUTPUT_FILES = {
        "GK": "players_gk.csv",
        "DF": "players_df.csv",
        "MF": "players_mf.csv",
        "FW": "players_fw.csv",
    }

    def __init__(self, processed_dir: str = "data/processed"):
        """
        Inicializa o segmentador de datasets por posição.
        Entradas:
            processed_dir: Diretório onde os datasets segmentados serão guardados.
        """
        self.processed_dir = Path(processed_dir)
        self.general_file = self.processed_dir / "players_weighted_profile.csv"

    def split_and_save(self, df_general: pd.DataFrame | None = None) -> dict[str, pd.DataFrame]:
        """
        Divide o dataset geral por posição e guarda os 4 ficheiros CSV.
        Se df_general não for passado, lê diretamente de data/processed/players_weighted_profile.csv.
        Entradas:
            df_general: DataFrame do dataset geral ponderado (opcional).
        Retorna:
            Um dicionário com os DataFrames segmentados por posição.
        """
        if df_general is None:
            if not self.general_file.exists():
                raise FileNotFoundError(
                    f"Dataset geral não encontrado em '{self.general_file}'. "
                    "Gera ou carrega primeiro o dataset das 3 épocas."
                )
            df_general = pd.read_csv(self.general_file)

        self.processed_dir.mkdir(parents=True, exist_ok=True)
        datasets_by_pos = {}

        print("\nA segmentar dataset geral por macro-posição (incluindo posições híbridas)...")
        for pos_code, filename in self.OUTPUT_FILES.items():
            # Filtrar pela posição principal (ex: 'DF,MF' entra em 'DF')
            df_pos = df_general[df_general["Pos"].astype(str).str.contains(pos_code, case=False, na=False)].copy()

            # Selecionar colunas existentes na ordem: Metadados -> Individuais -> Equipa
            ind_cols = [c for c in self.POSITION_INDIVIDUAL_COLS[pos_code] if c in df_pos.columns]
            team_cols = [c for c in self.TEAM_CONTEXT_COLS if c in df_pos.columns]
            selected_cols = self.META_COLS + ind_cols + team_cols

            df_pos = df_pos[selected_cols].reset_index(drop=True)

            output_path = self.processed_dir / filename
            df_pos.to_csv(output_path, index=False)
            datasets_by_pos[pos_code] = df_pos

            print(
                f"  -> [{pos_code}] {len(df_pos):>4} jogadores | "
                f"{len(ind_cols):>2} métricas individuais + {len(team_cols):>2} métricas de equipa "
                f"-> '{output_path}'"
            )

        return datasets_by_pos

    def load_position_dataset(self, pos_code: str) -> pd.DataFrame:
        """
        Carrega o dataset já segmentado de uma posição específica ('GK', 'DF', 'MF', 'FW').
        Entradas:
            pos_code: Código da posição a carregar.
        Saidas:
            DataFrame do dataset segmentado da posição.
        """
        pos_code = pos_code.upper().strip()
        if pos_code not in self.OUTPUT_FILES:
            raise ValueError(f"Posição inválida '{pos_code}'. Escolhe entre: {list(self.OUTPUT_FILES.keys())}")

        file_path = self.processed_dir / self.OUTPUT_FILES[pos_code]
        if not file_path.exists():
            raise FileNotFoundError(
                f"Ficheiro '{file_path}' ainda não existe. Executa primeiro a segmentação por posição."
            )
        return pd.read_csv(file_path)