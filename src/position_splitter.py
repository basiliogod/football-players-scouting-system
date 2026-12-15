import pandas as pd
from pathlib import Path


class PositionDatasetSplitter:
    """
    Segmenta o dataset geral ponderado em 7 subposições táticas exclusivas
    (GK, CB, FB, DM_CM, AM, W, ST) sem repetição de jogadores entre ficheiros.
    """

    META_COLS = [
        "player_id", "Player", "Nation", "Pos", "SubPos", "Squad", "Comp",
        "Age", "Born", "Total_Min", "Total_MP", "Total_Starts", "Seasons_Included"
    ]

    TEAM_CONTEXT_COLS = [
        "PPM", "W_p90", "D_p90", "L_p90",
        "onG_p90", "onGA_p90", "+/-", "+/-90", "On-Off",
        "Min%", "Mn/MP", "Mn/Start", "Mn/Sub"
    ]

    POSITION_INDIVIDUAL_COLS = {
        "GK": [
            "GA90", "SoTA_p90", "Saves_p90", "Save%", "CS_p90", "CS%",
            "PKatt_p90", "PKA_p90", "PKsv_p90", "PKm_p90",
            "CrdY_p90", "CrdR_p90", "OG_p90"
        ],
        "CB": [
            "TklW_p90", "Int_p90", "Fls_p90", "Fld_p90",
            "CrdY_p90", "CrdR_p90", "2CrdY_p90", "OG_p90",
            "Gls_p90", "Ast_p90", "Sh/90", "SoT/90", "Crs_p90"
        ],
        "FB": [
            "Crs_p90", "TklW_p90", "Int_p90", "Ast_p90", "Gls_p90", "G+A_p90",
            "Sh/90", "SoT/90", "Fld_p90", "Fls_p90",
            "CrdY_p90", "CrdR_p90", "2CrdY_p90"
        ],
        "DM_CM": [
            "TklW_p90", "Int_p90", "Fls_p90", "Fld_p90",
            "Gls_p90", "Ast_p90", "G+A_p90", "Sh/90", "SoT/90", "SoT%",
            "Crs_p90", "CrdY_p90", "CrdR_p90", "2CrdY_p90"
        ],
        "AM": [
            "Gls_p90", "G-PK_p90", "Ast_p90", "G+A_p90", "G+A-PK_p90",
            "Sh/90", "SoT/90", "SoT%", "G/Sh", "G/SoT",
            "Crs_p90", "Fld_p90", "TklW_p90", "Int_p90", "Fls_p90", "Off_p90"
        ],
        "W": [
            "Gls_p90", "G-PK_p90", "Ast_p90", "G+A_p90", "G+A-PK_p90",
            "Crs_p90", "Sh/90", "SoT/90", "SoT%", "G/Sh", "G/SoT",
            "Fld_p90", "Off_p90", "TklW_p90", "Int_p90", "Fls_p90"
        ],
        "ST": [
            "Gls_p90", "G-PK_p90", "PK_p90", "PKatt_p90",
            "Ast_p90", "G+A_p90", "G+A-PK_p90",
            "Sh/90", "SoT/90", "SoT%", "G/Sh", "G/SoT",
            "Off_p90", "Fld_p90", "Fls_p90", "Crs_p90", "TklW_p90", "Int_p90"
        ],
    }

    OUTPUT_FILES = {
        "GK": "players_gk.csv",
        "CB": "players_cb.csv",
        "FB": "players_fb.csv",
        "DM_CM": "players_dm_cm.csv",
        "AM": "players_am.csv",
        "W": "players_w.csv",
        "ST": "players_st.csv",
    }

    def __init__(self, processed_dir: str = "data/processed"):
        """
        Inicializa o segmentador de datasets por posição.
        Entradas:
            processed_dir: Diretório onde os datasets segmentados serão guardados.
        """
        self.processed_dir = Path(processed_dir)
        self.general_file = self.processed_dir / "players_weighted_profile.csv"

    @staticmethod
    def _assign_exclusive_subposition(row: pd.Series) -> str:
        """
        Atribui exatamente 1 subposição tática (GK, CB, FB, DM_CM, AM, W, ST) a cada jogador.
        
        Entradas:
            row: Linha do DataFrame com as métricas do jogador.
        Saídas:
            Código da subposição atribuída.
        """
        pos = str(row.get("Pos", "")).upper()
        crs = float(row.get("Crs_p90", 0.0))
        ga = float(row.get("G+A_p90", 0.0))
        sh = float(row.get("Sh/90", 0.0))
        off = float(row.get("Off_p90", 0.0))
        def_actions = float(row.get("TklW_p90", 0.0)) + float(row.get("Int_p90", 0.0))

        # 1. Guarda-Redes
        if pos.startswith("GK"):
            return "GK"

        # 2. Defesas e Alas/Laterais (inclui 'DF', 'DF,MF', 'MF,DF', e alas listados como 'MF' com alto cruzamento + defesa)
        if "DF" in pos:
            if ("MF" in pos or "FW" in pos) or crs >= 1.15:
                return "FB"
            return "CB"

        if pos == "MF" and crs >= 2.20 and def_actions >= 1.50 and ga < 0.35:
            return "FB"

        # 3. Médios Puros ('MF' sem 'FW' nem 'DF') -> DM_CM ou AM
        if pos == "MF":
            if def_actions >= 1.65:
                return "DM_CM"
            if ga >= 0.32 or sh >= 1.60:
                return "AM"
            return "DM_CM"

        # 4. Híbridos ('MF,FW' ou 'FW,MF')
        if ("MF" in pos) and ("FW" in pos):
            # 4a. Box-to-box com alta carga defensiva -> DM_CM (ex: Rabiot, Valverde)
            if def_actions >= 1.75:
                return "DM_CM"
            # 4b. Ponta-de-lança móvel listado como FW,MF -> ST (ex: Sørloth, Thuram, Havertz)
            if pos.startswith("FW") and sh >= 2.30 and crs < 1.85:
                return "ST"
            # 4c. Extremo de corredor -> W (ex: Saka, Rafael Leão, Lamine Yamal)
            if crs >= 1.65 or (off >= 0.30 and crs >= 1.25 and def_actions < 1.45):
                return "W"
            # 4d. Médio ofensivo interior -> AM (ex: Bruno Fernandes, Cole Palmer, Wirtz)
            return "AM"

        # 5. Avançados Puros ('FW' sem 'MF') -> Extremos de linha (W) vs Pontas-de-Lança (ST)
        if crs >= 1.85 and sh < 2.60:
            return "W"

        return "ST"

    def split_and_save(self, df_general: pd.DataFrame | None = None) -> dict[str, pd.DataFrame]:
        """
        Divide o dataset geral nas 7 subposições exclusivas e guarda os CSVs.
        
        Entradas:
            df_general: DataFrame do dataset geral ponderado. Se None, carrega do ficheiro 'players_weighted_profile.csv'.
        Saídas:
            Dicionário com DataFrames segmentados por subposição.
        """
        if df_general is None:
            if not self.general_file.exists():
                raise FileNotFoundError(
                    f"Dataset geral não encontrado em '{self.general_file}'. "
                    "Gera ou carrega primeiro o dataset das 3 épocas."
                )
            df_general = pd.read_csv(self.general_file)

        df_work = df_general.copy()
        df_work["SubPos"] = df_work.apply(self._assign_exclusive_subposition, axis=1)

        self.processed_dir.mkdir(parents=True, exist_ok=True)
        datasets_by_pos = {}

        print("\nA segmentar dataset geral por 7 subposições exclusivas...")
        for pos_code, filename in self.OUTPUT_FILES.items():
            df_pos = df_work[df_work["SubPos"] == pos_code].copy()

            ind_cols = [c for c in self.POSITION_INDIVIDUAL_COLS[pos_code] if c in df_pos.columns]
            team_cols = [c for c in self.TEAM_CONTEXT_COLS if c in df_pos.columns]
            selected_cols = self.META_COLS + ind_cols + team_cols

            df_pos = df_pos[selected_cols].reset_index(drop=True)

            output_path = self.processed_dir / filename
            df_pos.to_csv(output_path, index=False)
            datasets_by_pos[pos_code] = df_pos

            print(
                f"  -> [{pos_code:<5}] {len(df_pos):>4} jogadores | "
                f"{len(ind_cols):>2} métricas individuais -> '{output_path}'"
            )

        return datasets_by_pos

    def load_position_dataset(self, pos_code: str) -> pd.DataFrame:
        """
        Carrega o dataset já segmentado de uma subposição específica.
        
        Entradas:
            pos_code: Código da subposição a carregar.
        Saídas:
            DataFrame do dataset segmentado da subposição.
        """
        pos_code = pos_code.upper().strip()
        if pos_code not in self.OUTPUT_FILES:
            raise ValueError(f"Subposição inválida '{pos_code}'. Escolhe entre: {list(self.OUTPUT_FILES.keys())}")

        file_path = self.processed_dir / self.OUTPUT_FILES[pos_code]
        if not file_path.exists():
            raise FileNotFoundError(
                f"Ficheiro '{file_path}' ainda não existe. Executa primeiro a segmentação por subposição."
            )
        return pd.read_csv(file_path)