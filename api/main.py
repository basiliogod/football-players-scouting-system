from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from api.dependencies import load_models_into_memory
from api.routes import players, scouting, clusters


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Executado uma única vez no arranque do servidor
    load_models_into_memory()
    yield

# Configuração da aplicação FastAPI
app = FastAPI(
    title="Football Players Scouting API",
    description="API de prospeção de jogadores das Top 5 ligas europeias baseada em PCA, K-Means e Similaridade de Cosseno.",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(players.router, prefix="/api/v1")
app.include_router(scouting.router, prefix="/api/v1")
app.include_router(clusters.router, prefix="/api/v1")

# Endpoint de verificação de saúde da API
@app.get("/health", tags=["Health"])
def health_check():
    return {"status": "ok", "message": "Scouting API operacional"}