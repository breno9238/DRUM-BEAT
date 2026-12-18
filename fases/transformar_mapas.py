import zipfile
import shutil
import re
import arcade
from pathlib import Path

PASTA_ATUAL = Path(__file__).resolve().parent

NIVEIS_CLONEBEAT = (
    "facil_90EE90.ini",       # Verde claro
    "medio_FFFF00.ini",       # Amarelo
    "dificil_FF0000.ini",     # Vermelho
    "expert_8A7999.ini",      # Roxo acinzentado
    "insano_2563EB.ini",      # Azul escuro
    "desafiante_FFD700.ini",  # Dourado
)

# Localiza a pasta do Dune (independente do número atual dela) para pegar a skin modelo
PASTA_SKIN_MODELO = None
for p in PASTA_ATUAL.iterdir():
    if p.is_dir() and "dune" in p.name.lower() and (p / "skin").is_dir():
        PASTA_SKIN_MODELO = p / "skin"
        break

# ==========================================
# 1. ATUALIZA CORES DOS .INI BRANCOS ANTIGOS
# ==========================================
TROCAS_BRANCO = {
    "facil_FFFFFF.ini": "facil_90EE90.ini",
    "medio_FFFFFF.ini": "medio_FFFF00.ini",
    "dificil_FFFFFF.ini": "dificil_FF0000.ini",
    "expert_FFFFFF.ini": "expert_8A7999.ini",
    "insano_FFFFFF.ini": "insano_2563EB.ini",
    "desafiante_FFFFFF.ini": "desafiante_FFD700.ini",
}

for pasta_musica in sorted(PASTA_ATUAL.iterdir()):
    if not pasta_musica.is_dir() or pasta_musica.name.startswith((".", "_")):
        continue
    for nome_antigo, nome_novo in TROCAS_BRANCO.items():
        arq_antigo = pasta_musica / nome_antigo
        arq_novo = pasta_musica / nome_novo
        if arq_antigo.is_file() and not arq_novo.exists():
            arq_antigo.rename(arq_novo)
            print(f"[COR] {pasta_musica.name}: {nome_antigo} -> {nome_novo}")

# ==========================================
# 2. CONVERTE NOVOS .OSZ SOLTOS NA PASTA
# ==========================================
arquivos_osz = sorted(PASTA_ATUAL.glob("*.osz"))
print(f"Arquivos .osz encontrados: {len(arquivos_osz)}\n")

for caminho_osz in arquivos_osz:
    print(f"Lendo: {caminho_osz.name}...")
    with zipfile.ZipFile(caminho_osz, "r") as zf:
        arquivos_internos = zf.namelist()
        mapas_4k = []

        for nome_arq in arquivos_internos:
            if not nome_arq.lower().endswith(".osu"):
                continue

            bytes_osu = zf.read(nome_arq)
            linhas = bytes_osu.decode("utf-8", errors="ignore").splitlines()

            secao = ""
            modo = 0
            cs = 0
            titulo = ""
            audio = ""
            bg = ""
            notas = 0

            for linha in linhas:
                l = linha.strip()
                if not l or l.startswith("//"):
                    continue
                if l.startswith("[") and l.endswith("]"):
                    secao = l
                    continue

                if secao == "[General]":
                    if l.startswith("AudioFilename:"):
                        _, val = l.split(":", 1)
                        audio = val.strip()
                    elif l.startswith("Mode:"):
                        _, val = l.split(":", 1)
                        modo = int(val.strip())
                elif secao == "[Metadata]" and l.startswith("Title:"):
                    _, val = l.split(":", 1)
                    titulo = val.strip()
                elif secao == "[Difficulty]" and l.startswith("CircleSize:"):
                    _, val = l.split(":", 1)
                    cs = float(val.strip())
                elif secao == "[Events]" and l.startswith("0,0,") and '"' in l:
                    partes = l.split('"')
                    if len(partes) >= 2:
                        _, nome_bg, *_ = partes
                        bg = nome_bg.strip()
                elif secao == "[HitObjects]" and "," in l:
                    notas += 1

            if modo in (0, 3) and cs == 4 and notas > 0:
                mapas_4k.append({
                    "titulo": titulo,
                    "audio": audio,
                    "bg": bg,
                    "bytes": bytes_osu,
                    "notas": notas,
                })

        if not mapas_4k:
            print("  [PULADO] Nenhum mapa 4K encontrado.")
            continue

        mapas_4k.sort(key=lambda m: m["notas"])
        escolhidos = mapas_4k[:6]
        primeiro_mapa, *_ = escolhidos

        titulo_limpo = re.sub(r'[\\/*?:"<>|]', "", primeiro_mapa["titulo"] or caminho_osz.stem).strip()
        pasta_destino = PASTA_ATUAL / f"0-{titulo_limpo}"
        pasta_destino.mkdir(parents=True, exist_ok=True)

        if PASTA_SKIN_MODELO and PASTA_SKIN_MODELO.is_dir():
            shutil.copytree(PASTA_SKIN_MODELO, pasta_destino / "skin", dirs_exist_ok=True)

        for arq_zip in arquivos_internos:
            nome_base = Path(arq_zip).name.lower()
            if nome_base == primeiro_mapa["audio"].lower():
                with zf.open(arq_zip) as src, open(pasta_destino / "audio.mp3", "wb") as dst:
                    shutil.copyfileobj(src, dst)
            elif primeiro_mapa["bg"] and nome_base == primeiro_mapa["bg"].lower():
                ext = Path(arq_zip).suffix.lower() or ".png"
                with zf.open(arq_zip) as src, open(pasta_destino / f"fundo{ext}", "wb") as dst:
                    shutil.copyfileobj(src, dst)

        for nome_ini, mapa in zip(NIVEIS_CLONEBEAT, escolhidos):
            (pasta_destino / nome_ini).write_bytes(mapa["bytes"])

        print(f"  [EXTRAÍDO] {titulo_limpo} ({len(escolhidos)} dificuldade(s))")

    caminho_osz.unlink()
# ==========================================
# 3. ANALISA TODAS AS MÚSICAS E ORDENA POR DURAÇÃO
# ==========================================
def formatar_tempo(segundos):
    minutos = int(segundos // 60)
    segs = int(segundos % 60)
    return f"{minutos:02d}:{segs:02d}"


print("\nAnalisando duração de todas as músicas para ordenar...\n")
todas_musicas = []

for pasta in PASTA_ATUAL.iterdir():
    if not pasta.is_dir() or pasta.name.startswith((".", "_")):
        continue

    caminho_audio = pasta / "audio.mp3"
    if not caminho_audio.is_file():
        continue

    try:
        som = arcade.load_sound(caminho_audio)
        duracao = som.source.duration
    except Exception:
        duracao = 0.0

    # Remove o prefixo numérico antigo (ex: "12-Dune" -> "Dune")
    nome_sem_numero = re.sub(r"^\d+\s*-\s*", "", pasta.name).strip()

    todas_musicas.append({
        "pasta_atual": pasta,
        "nome_limpo": nome_sem_numero,
        "duracao": duracao,
    })

# Ordena da mais curta para a mais longa
todas_musicas.sort(key=lambda m: m["duracao"])

# Renomeia em 2 etapas para não dar conflito de nomes
temporarios = []
for idx, item in enumerate(todas_musicas, start=1):
    pasta_temp = PASTA_ATUAL / f"__temp_{idx}_{item['nome_limpo']}"
    item["pasta_atual"].rename(pasta_temp)
    temporarios.append((idx, pasta_temp, item["nome_limpo"], item["duracao"]))

for idx, pasta_temp, nome_limpo, duracao in temporarios:
    pasta_final = PASTA_ATUAL / f"{idx}-{nome_limpo}"
    pasta_temp.rename(pasta_final)
    print(f"[{formatar_tempo(duracao)}]  {pasta_final.name}")

print(f"\nConcluído! {len(temporarios)} música(s) organizadas da mais curta para a mais longa.")
