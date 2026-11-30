from pathlib import Path

PASTA_FASES = Path(__file__).resolve().parent

# Mapeamento do nome da dificuldade (sem extensão/cor) -> novo nome com cor
MAPA_CORES = {
    "easy": "facil_90EE90.ini",
    "facil": "facil_90EE90.ini",
    "fácil": "facil_90EE90.ini",
    "normal": "medio_FFFF00.ini",
    "medium": "medio_FFFF00.ini",
    "medio": "medio_FFFF00.ini",
    "médio": "medio_FFFF00.ini",
    "hard": "dificil_FF0000.ini",
    "dificil": "dificil_FF0000.ini",
    "difícil": "dificil_FF0000.ini",
    "expert": "expert_8A7999.ini",
    "insane": "insano_2563EB.ini",
    "insano": "insano_2563EB.ini",
    "desafiante": "desafiante_FFD700.ini",
    "challenge": "desafiante_FFD700.ini",
}

renomeados = 0

for pasta_musica in sorted(PASTA_FASES.iterdir()):
    if not pasta_musica.is_dir() or pasta_musica.name.startswith((".", "_")):
        continue

    for arquivo_ini in pasta_musica.glob("*.ini"):
        # Extrai apenas o nome antes do '_' ou '|' (ex: 'facil_FFFFFF' -> 'facil')
        nome_base = arquivo_ini.stem.lower().split("_")[0].split("|")[0].strip()

        if nome_base in MAPA_CORES:
            novo_nome = MAPA_CORES[nome_base]
            destino = arquivo_ini.with_name(novo_nome)

            if arquivo_ini.name != novo_nome and not destino.exists():
                arquivo_ini.rename(destino)
                print(f"[OK] {pasta_musica.name}: {arquivo_ini.name} -> {novo_nome}")
                renomeados += 1

print(f"\nConcluído! {renomeados} arquivo(s) atualizado(s).")
