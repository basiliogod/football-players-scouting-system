import sys
from pathlib import Path
from fastapi import HTTPException

# Garantir que o pacote 'src' é encontrado ao desserializar os ficheiros .joblib
ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from src.scouting_model import PositionScoutingModel

# Lista de posições válidas e dicionário para armazenar os modelos carregados na memória
VALID_POSITIONS = ["GK", "CB", "FB", "DM_CM", "AM", "W", "ST"]
_LOADED_MODELS: dict[str, PositionScoutingModel] = {}


def load_models_into_memory():
    """
    Carrega os 4 modelos serializados na memória durante o arranque da API.
    """
    models_dir = ROOT_DIR / "models"
    for pos in VALID_POSITIONS:
        _LOADED_MODELS[pos] = PositionScoutingModel.load(pos, models_dir=str(models_dir))


def get_model(position: str) -> PositionScoutingModel:
    """
    Dependência FastAPI que valida a posição e devolve o respetivo modelo carregado.
    Entradas:
        position: str - Posição do jogador (GK, CB, FB, DM_CM, AM, W, ST)
    Saídas:
        PositionScoutingModel - Modelo carregado na memória para a posição especificada
    """
    pos = position.upper().strip()
    if pos not in _LOADED_MODELS:
        raise HTTPException(
            status_code=400,
            detail=f"Posição '{position}' inválida. Valores aceites: {VALID_POSITIONS}"
        )
    return _LOADED_MODELS[pos]