import sys
from src.data_processor import ScoutingDataProcessor
from src.position_splitter import PositionDatasetSplitter
from src.scouting_model import PositionScoutingModel


def train_and_serialize_all(datasets_pos: dict) -> dict[str, PositionScoutingModel]:
    """Treina e serializa os modelos de PCA + K-Means + Similaridade para as 4 posições."""
    trained_models = {}
    print("\n" + "=" * 55)
    print("   A TREINAR E SERIALIZAR MODELOS POR POSIÇÃO")
    print("=" * 55)

    for pos_code, df_pos in datasets_pos.items():
        model = PositionScoutingModel(position_code=pos_code)
        model.fit(df_pos)
        model_path = model.save(models_dir="models", processed_dir="data/clustered")
        trained_models[pos_code] = model

        var_exp = model.pca.explained_variance_ratio_.sum() * 100
        n_comp = model.pca.n_components_
        print(
            f"  -> [{pos_code}] {len(df_pos):>4} jogadores | "
            f"{len(model.feature_cols):>2} features individuais | "
            f"PCA: {n_comp} comp. ({var_exp:.1f}% var.) | "
            f"K={model.n_clusters} clusters -> '{model_path}'"
        )

    return trained_models


def load_all_models() -> dict[str, PositionScoutingModel]:
    """Carrega os 4 modelos serializados a partir da pasta models/."""
    models = {}
    print("\nA carregar modelos serializados de 'models/'...")
    for pos_code in ["GK", "CB", "FB", "DM_CM", "AM", "W", "ST"]:
        models[pos_code] = PositionScoutingModel.load(pos_code, models_dir="models")
        print(f"  -> [{pos_code}] Modelo carregado ({len(models[pos_code].df_clustered)} jogadores)")
    return models


def interactive_scouting_test(models: dict[str, PositionScoutingModel]):
    """Permite testar rapidamente uma pesquisa de scouting na consola."""
    while True:
        print("\n" + "-" * 55)
        pos = input("Escolhe a posição para testar scouting (GK / CB / FB / DM_CM / AM / W / ST) ou ENTER para sair: ").strip().upper()
        if not pos:
            break
        if pos not in models:
            print("Posição inválida. Escolhe GK, CB, FB, DM_CM, AM, W ou ST.")
            continue

        model = models[pos]
        alvo = input(f"Nome do jogador ({pos}) de referência (ex: Vitinha, Bukayo Saka, Rúben Dias): ").strip()
        if not alvo:
            continue

        idade_str = input("Idade máxima dos candidatos (ou ENTER para sem limite): ").strip()
        max_age = int(idade_str) if idade_str.isdigit() else None

        try:
            similares = model.find_similar_players(alvo, top_n=5, max_age=max_age)
            print(f"\nTop 5 jogadores mais parecidos com '{alvo}' ({pos}):")
            print(similares.to_string(index=False))
        except ValueError as e:
            print(f"[Aviso]: {e}")


def main():
    processor = ScoutingDataProcessor(raw_dir="data/raw", processed_dir="data/processed", min_total_minutes=900)
    splitter = PositionDatasetSplitter(processed_dir="data/processed")

    print("=" * 55)
    print("   Sistema de Scouting de Jogadores de Futebol")
    print("=" * 55)
    print("O que pretendes executar?")
    print("  [1] Pipeline completo: Processar CSVs brutos -> Dividir posições -> Treinar e guardar modelos")
    print("  [2] Carregar CSVs por posição -> Treinar e guardar modelos serializados")
    print("  [3] Carregar modelos já serializados (models/*.joblib) e testar pesquisa")
    print("  [0] Sair")

    escolha = input("\nEscolhe uma opção (1/2/3/0): ").strip()

    try:
        if escolha == "1":
            df_players = processor.build_dataset()
            datasets_pos = splitter.split_and_save(df_players)
            models = train_and_serialize_all(datasets_pos)
            interactive_scouting_test(models)

        elif escolha == "2":
            datasets_pos = {pos: splitter.load_position_dataset(pos) for pos in ["GK", "CB", "FB", "DM_CM", "AM", "W", "ST"]}
            models = train_and_serialize_all(datasets_pos)
            interactive_scouting_test(models)

        elif escolha == "3":
            models = load_all_models()
            interactive_scouting_test(models)

        elif escolha == "0":
            print("A sair...")
            sys.exit(0)

        else:
            print("Opção inválida.")
            sys.exit(1)

    except FileNotFoundError as e:
        print(f"\n[ERRO]: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()