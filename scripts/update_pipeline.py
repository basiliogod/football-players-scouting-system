import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from src.data_processor import ScoutingDataProcessor
from src.position_splitter import PositionDatasetSplitter
from src.scouting_model import PositionScoutingModel


def run_automated_pipeline():
    print("=" * 60)
    print("  PIPELINE AUTOMÁTICO DE ATUALIZAÇÃO DE MODELOS (MLOps)")
    print("=" * 60)

    processor = ScoutingDataProcessor(
        raw_dir="data/raw",
        processed_dir="data/processed",
        min_total_minutes=900,
    )
    splitter = PositionDatasetSplitter(processed_dir="data/processed")

    # 1. Processar e ponderar as 3 épocas
    df_players = processor.build_dataset()

    # 2. Segmentar pelos 4 ficheiros posicionais
    datasets_pos = splitter.split_and_save(df_players)

    # 3. Treinar e serializar os 4 modelos (.joblib) e CSVs enriquecidos
    print("\nA treinar e serializar modelos atualizados...")
    for pos_code, df_pos in datasets_pos.items():
        model = PositionScoutingModel(position_code=pos_code)
        model.fit(df_pos)
        model_path = model.save(models_dir="models", processed_dir="data/clustered")
        print(f"  -> [{pos_code}] Atualizado com {len(df_pos)} jogadores -> '{model_path}'")

    print("\nPipeline concluído com sucesso!")


if __name__ == "__main__":
    run_automated_pipeline()