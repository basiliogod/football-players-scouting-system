import sys
from src.data_processor import ScoutingDataProcessor
from src.position_splitter import PositionDatasetSplitter

def main():
    processor = ScoutingDataProcessor(
        raw_dir="data/raw",
        processed_dir="data/processed",
        min_total_minutes=900  # Mínimo de 900 minutos acumulados nas épocas em que jogou
    )
    splitter = PositionDatasetSplitter(processed_dir="data/processed")

    print("=" * 55)
    print("   Sistema de Scouting de Jogadores de Futebol")
    print("=" * 55)
    print("Como pretendes carregar os dados?")
    print("  [1] Processar os 3 datasets brutos e gerar datasets por posição")
    print("  [2] Usar o dataset geral já processado e gerar datasets por posição")
    print("  [3] Carregar diretamente os datasets já segmentados por posição")
    print("  [0] Sair")

    escolha = input("\nEscolhe uma opção (1/2/3/0): ").strip()

    try:
        if escolha == "1":
            df_players = processor.build_dataset()
            datasets_pos = splitter.split_and_save(df_players)
        elif escolha == "2":
            df_players = processor.load_processed()
            datasets_pos = splitter.split_and_save(df_players)
        elif escolha == "3":
            datasets_pos = {
                pos: splitter.load_position_dataset(pos)
                for pos in ["GK", "DF", "MF", "FW"]
            }
            print("\nDatasets por posição carregados com sucesso:")
            for pos, df_p in datasets_pos.items():
                print(f"  -> [{pos}] {len(df_p)} jogadores | {df_p.shape[1]} colunas")
        elif escolha == "0":
            print("A sair...")
            sys.exit(0)
        else:
            print("Opção inválida. Por favor executa novamente e escolhe 1, 2, 3 ou 0.")
            sys.exit(1)

    except FileNotFoundError as e:
        print(f"\n[ERRO]: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()