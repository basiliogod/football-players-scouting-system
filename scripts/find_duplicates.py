# Procura por jogadores duplicados no dataset de perfis ponderados, baseado em nome, clube e nacionalidade.

import unicodedata
from difflib import SequenceMatcher
import pandas as pd

# Normaliza o nome para facilitar a comparação
def norm(text: str) -> str:
    text = unicodedata.normalize("NFKD", str(text))
    text = "".join(c for c in text if not unicodedata.combining(c))
    return text.lower().strip()


df = pd.read_csv("data/processed/players_weighted_profile.csv")
df["name_norm"] = df["Player"].apply(norm)
df["last_name"] = df["name_norm"].apply(lambda x: x.split()[-1] if x else "")

suspects = []
# Agrupar por ano de nascimento (mesma idade) e verificar semelhança de nome
for born, group in df.groupby("Born"):
    if len(group) < 2:
        continue
    rows = group.to_dict("records")
    for i in range(len(rows)):
        for j in range(i + 1, len(rows)):
            r1, r2 = rows[i], rows[j]
            # Mesmo clube OU mesma nacionalidade + última palavra do nome igual OU alta similaridade textual
            same_club = r1["Squad"] == r2["Squad"]
            same_nation = r1["Nation"] == r2["Nation"]
            same_last = r1["last_name"] == r2["last_name"] and len(r1["last_name"]) >= 3
            sim = SequenceMatcher(None, r1["name_norm"], r2["name_norm"]).ratio()

            if (same_club and (same_last or sim >= 0.72)) or (same_nation and same_last and sim >= 0.65):
                suspects.append({
                    "Born": int(born),
                    "Player_1": r1["Player"],
                    "Seasons_1": r1["Seasons_Included"],
                    "Squad_1": r1["Squad"],
                    "Player_2": r2["Player"],
                    "Seasons_2": r2["Seasons_Included"],
                    "Squad_2": r2["Squad"],
                    "Sim": round(sim, 2),
                })

res = pd.DataFrame(suspects).sort_values(["Sim", "Born"], ascending=[False, True])
print(f"Encontrados {len(res)} pares suspeitos:\n")
print(res.to_string(index=False))