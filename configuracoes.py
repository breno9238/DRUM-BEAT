import arcade
import json
from pathlib import Path


# ==========================================
# JANELA
# ==========================================

LARGURA_TELA = 1920
ALTURA_TELA = 1080

TITULO_JOGO = 'DRUM BEAT'


# ==========================================
# CONFIGURAÇÕES ALTERÁVEIS PELO JOGADOR
# ==========================================

# Volume geral do áudio.
# É alterado pela TelaConfiguracoes.
volume = 0.5


# Skin atualmente selecionada.
# É alterada pela TelaConfiguracoes.
skin_atual = 'padrao'


# Atraso/adiantamento do áudio em segundos (-10.0s a +10.0s).
# É alterado pela TelaConfiguracoes.
offset_audio = 0.0


# ==========================================
# CAMINHOS
# ==========================================

CAMINHO_PASTA_FASES = Path(r'fases')
ARQUIVO_CONFIG_USUARIO = Path("config_salva.json")


# ==========================================
# NOTAS
# ==========================================

# Velocidade de queda das notas.
# É alterada pela TelaConfiguracoes.
velocidade_queda = 1100


margem_de_acerto = 400

Y_RECEPTOR = 100

# ==========================================
# COLUNAS
# ==========================================

COLUNAS_X = [795, 905, 1015, 1125]


# ==========================================
# INPUTS
# ==========================================

MODO_INVISIVEL = False  # Controla se as notas ficarão invisíveis na gameplay.

USAR_TECLADO = False

TECLAS_COLUNAS = {
    arcade.key.D: 0,
    arcade.key.F: 1,
    arcade.key.J: 2,
    arcade.key.K: 3
}


# ==========================================
# PERSISTÊNCIA DAS CONFIGURAÇÕES (JSON)
# ==========================================

# Lê o arquivo config_salva.json ao iniciar o jogo e restaura todas as preferências salvas.
def carregar_config_usuario():
    global skin_atual, velocidade_queda, volume, offset_audio, USAR_TECLADO
    if ARQUIVO_CONFIG_USUARIO.is_file():
        try:
            dados = json.loads(ARQUIVO_CONFIG_USUARIO.read_text(encoding="utf-8"))
            if "skin_atual" in dados:
                skin_atual = dados["skin_atual"]
            if "velocidade_queda" in dados:
                velocidade_queda = int(dados["velocidade_queda"])
            if "volume" in dados:
                volume = float(dados["volume"])
            if "offset_audio" in dados:
                offset_audio = float(dados["offset_audio"])
            if "usar_teclado" in dados:
                USAR_TECLADO = bool(dados["usar_teclado"])
        except Exception as e:
            print(f"Aviso ao carregar config_salva.json: {e}")


# Grava todas as configurações atuais no arquivo config_salva.json.
def salvar_config_usuario():
    dados = {
        "skin_atual": skin_atual,
        "velocidade_queda": int(velocidade_queda),
        "volume": round(float(volume), 2),
        "offset_audio": round(float(offset_audio), 2),
        "usar_teclado": bool(USAR_TECLADO)
    }
    ARQUIVO_CONFIG_USUARIO.write_text(
        json.dumps(dados, indent=4, ensure_ascii=False),
        encoding="utf-8"
    )


# Carrega automaticamente as configurações salvas assim que o módulo é importado.
carregar_config_usuario()
