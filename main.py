import sys
from src.data_processor import ScoutingDataProcessor


def main():
    processor = ScoutingDataProcessor(
        raw_dir="data/raw",
        processed_dir="data/processed",
        min_total_minutes=900  # Mínimo de 900 minutos acumulados nas épocas em que jogou
    )

    print("=" * 55)
    print("   Sistema de Scouting de Jogadores de Futebol")
    print("=" * 55)
    print("Como pretendes carregar os dados?")
    print("  [1] Juntar e processar os 3 datasets brutos (24/25, 25/26, 26/27)")
    print("  [2] Usar o dataset já processado (data/processed/players_weighted_profile.csv)")
    print("  [0] Sair")

    escolha = input("\nEscolhe uma opção (1/2/0): ").strip()

    try:
        if escolha == "1":
            df_players = processor.build_dataset()
        elif escolha == "2":
            df_players = processor.load_processed()
        elif escolha == "0":
            print("A sair...")
            sys.exit(0)
        else:
            print("Opção inválida. Por favor executa novamente e escolhe 1, 2 ou 0.")
            sys.exit(1)

    except FileNotFoundError as e:
        print(f"\n[ERRO]: {e}")
        sys.exit(1)

    print("\n--- Resumo do Dataset Carregado ---")
    print(f"Total de jogadores prontos para o modelo: {len(df_players)}")
    print(f"Total de features: {df_players.shape[1]}")
    print("\nExemplo das primeiras 5 linhas:")
    print(df_players[["Player", "Pos", "Squad", "Comp", "Age", "Total_Min", "Seasons_Included"]].head())



if __name__ == "__main__":
    main()