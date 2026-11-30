import re
import arcade
import configuracoes

from pathlib import Path
from entidades.fase import Fase
from telas.tela_de_carregamento import TelaCarregamento
from sistemas.gerenciador_resultados import carregar_melhor_score, apagar_ranking_fase


# ==========================================
# MENU FASES (ESTRUTURA: fases/musica/*.ini)
# ==========================================
# Classe que gerencia a tela de seleção de músicas e níveis de dificuldade com suporte a scroll.
class MenuFases(arcade.View):

    # Método construtor que inicializa o menu de fases recebendo a referência da tela anterior.
    def __init__(self, view_anterior):
        # Inicializa a classe base arcade.View.
        super().__init__()
        
        # Armazena a referência da tela anterior para permitir o retorno pelo botão ESC.
        self.view_anterior = view_anterior

        # Lista que armazenará todos os objetos Fase carregados (1 objeto por pasta de música).
        self.fases = []
        
        # Controla o índice numérico da música selecionada atualmente.
        self.indice = 0
        
        # Controla o índice numérico da dificuldade selecionada dentro da música atual.
        self.indice_dificuldade = 0

        # Controla qual linha da grade está no topo da área visível (scroll vertical).
        self.linha_scroll = 0
        
        # Define quantas colunas e quantas linhas cabem simultaneamente na área inferior da tela.
        self.colunas_por_linha = 5
        self.linhas_visiveis = 2

        # Dicionário de cache para armazenar texturas de fundo já carregadas na memória.
        self.backgrounds = {}
        
        # Armazena a textura da imagem de fundo da música atualmente em foco.
        self.background_selecionado = None

        # Define as dimensões padrão (largura e altura) da moldura de pré-visualização do fundo.
        self.fundo_largura = 700
        self.fundo_altura = 315

        # ------------------------------------------
        # CONFIGURAÇÃO DOS ELEMENTOS VISUAIS
        # ------------------------------------------
        # Cria o objeto de texto do título superior da tela de seleção.
        self.titulo = arcade.Text(
            'SELECIONE UMA FASE',
            0, 0,
            arcade.color.WHITE, 42,
            anchor_x='center', bold=True
        )
        
        # Cria o objeto de texto dinâmico que exibirá o nome da música selecionada.
        self.nome_fase = arcade.Text(
            '',
            0, 0,
            (220, 220, 220), 36,
            anchor_x='center', bold=True
        )
        
        # Cria o objeto de texto dinâmico que exibirá a dificuldade ativa e sua cor personalizada.
        self.texto_dificuldade = arcade.Text(
            '',
            0, 0,
            arcade.color.YELLOW, 32,
            anchor_x='center', bold=True
        )
        
        # Cria o objeto de texto dinâmico que exibirá o recorde salvo da música e dificuldade atuais.
        self.texto_highscore = arcade.Text(
            '',
            0, 0,
            arcade.color.GOLD, 24,
            anchor_x='center', bold=True
        )

        # Cria o indicador visual da barra de rolagem (ex: PÁGINA / LINHA e contagem de músicas).
        self.texto_scroll = arcade.Text(
            '',
            0, 0,
            (170, 170, 190), 18,
            anchor_x='center', bold=True
        )

        # Varre as pastas de músicas e instancia cada Fase ao abrir o menu.
        self.carregar_fases()

    # Método automático do Arcade executado sempre que esta tela passa a ser exibida.
    def on_show_view(self):
        # Define a cor de fundo roxa escura padrão da interface.
        arcade.set_background_color((20, 10, 40))

    # Função auxiliar para ordenar numericamente pastas como '1-...', '2-...', '10-...'
    @staticmethod
    def _chave_ordenacao_natural(caminho):
        partes = re.split(r'(\d+)', caminho.name.lower())
        return [int(p) if p.isdigit() else p for p in partes]

    # ==========================================
    # LEITURA DAS PASTAS DE MÚSICAS
    # ==========================================
    # Método que percorre o diretório de fases, valida os arquivos e monta a lista de músicas.
    def carregar_fases(self):
        # Limpa a lista de fases antes de realizar uma nova varredura.
        self.fases = []

        # Encerra a operação caso o diretório principal de fases não exista.
        if not configuracoes.CAMINHO_PASTA_FASES.is_dir():
            return

        # Percorre cada subpasta em ordem numérica natural dentro de 'fases/'.
        for pasta_musica in sorted(configuracoes.CAMINHO_PASTA_FASES.iterdir(), key=self._chave_ordenacao_natural):
            # Ignora arquivos soltos e pastas ocultas ou auxiliares iniciadas com '_' ou '.'.
            if not pasta_musica.is_dir() or pasta_musica.name.startswith(('_', '.')):
                continue

            # Monta o caminho esperado do arquivo de áudio principal da música.
            musica_audio = pasta_musica / 'audio.mp3'
            
            # Pula a pasta caso ela não possua o arquivo 'audio.mp3'.
            if not musica_audio.is_file():
                continue

            # Inicializa a variável da imagem de fundo como nula.
            fundo = None
            
            # Procura a imagem de fundo aceitando os nomes 'fundo' ou 'background' nas extensões comuns.
            for nome_img in ('fundo', 'background'):
                for extensao in ('.jpg', '.jpeg', '.png'):
                    caminho = pasta_musica / f'{nome_img}{extensao}'
                    if caminho.is_file():
                        fundo = caminho
                        break
                if fundo is not None:
                    break

            # Monta o caminho da skin global atualmente selecionada nas configurações.
            pasta_skin_global = Path('skins') / configuracoes.skin_atual

            # Instancia a Fase passando a pasta da música (a própria classe Fase mapeia os .ini internos).
            fase = Fase(
                len(self.fases) + 1,
                pasta_musica.name,
                pasta_musica,
                pasta_skin_global,
                musica_audio,
                fundo
            )
            
            # Adiciona a fase configurada à lista geral do menu.
            self.fases.append(fase)

        # Inicializa a lista de textos numerados dos botões inferiores.
        self.textos_fases = []
        
        # Cria um objeto arcade.Text numerado (1, 2, 3...) para cada música carregada.
        for i in range(len(self.fases)):
            self.textos_fases.append(
                arcade.Text(
                    str(i + 1),
                    0, 0,
                    arcade.color.WHITE, 28,
                    anchor_x='center', anchor_y='center', bold=True
                )
            )

        # Atualiza a interface visual com os dados da primeira música da lista.
        self.atualizar_fase_selecionada()
    # ==========================================
    # ATUALIZAÇÃO DA MÚSICA, DIFICULDADE E SCROLL
    # ==========================================
    # Método que sincroniza os textos, recordes, fundo e ajusta o scroll para manter a seleção visível.
    def atualizar_fase_selecionada(self):
        # Exibe mensagem de aviso caso nenhuma pasta de música válida tenha sido carregada.
        if not self.fases:
            self.nome_fase.text = "NENHUMA MÚSICA ENCONTRADA"
            self.texto_dificuldade.text = ""
            self.texto_highscore.text = ""
            self.texto_scroll.text = ""
            self.background_selecionado = None
            return

        # Ajusta automaticamente a linha de scroll caso o item selecionado saia da área visível.
        linha_atual = self.indice // self.colunas_por_linha
        if linha_atual < self.linha_scroll:
            self.linha_scroll = linha_atual
        elif linha_atual >= self.linha_scroll + self.linhas_visiveis:
            self.linha_scroll = linha_atual - self.linhas_visiveis + 1

        # Calcula o total de linhas e atualiza o texto indicador de rolagem.
        total_linhas = (len(self.fases) + self.colunas_por_linha - 1) // self.colunas_por_linha
        seta_cima = "▲ " if self.linha_scroll > 0 else ""
        seta_baixo = " ▼" if (self.linha_scroll + self.linhas_visiveis) < total_linhas else ""
        self.texto_scroll.text = f"{seta_cima}MÚSICA {self.indice + 1} DE {len(self.fases)}  (SCROLL: MOUSE / PGUP / PGDN){seta_baixo}"

        # Obtém o objeto Fase correspondente ao índice selecionado.
        fase = self.fases[self.indice]

        # Ajusta o índice de dificuldade caso a música atual tenha menos níveis que a anterior.
        total_difs = len(fase.lista_dificuldades)
        if self.indice_dificuldade >= total_difs:
            self.indice_dificuldade = max(0, total_difs - 1)

        # Sincroniza o índice de dificuldade escolhido com o objeto Fase ativo.
        fase.indice_dificuldade = self.indice_dificuldade

        # Atualiza o nome da música e o rótulo/cor da dificuldade selecionada.
        self.nome_fase.text = fase.nome
        self.texto_dificuldade.text = f"< DIFICULDADE: {fase.dificuldade_atual} >"
        self.texto_dificuldade.color = fase.cor_dificuldade_atual

        # Consulta o gerenciador de resultados para buscar o melhor recorde desta Música + Dificuldade.
        dados_recorde = carregar_melhor_score(fase.nome, fase.dificuldade_atual)
        
        # Formata e exibe os dados do recorde caso exista pontuação registrada.
        if dados_recorde.get("pontuacao", 0) > 0:
            nome = dados_recorde.get("nome", "ANÔNIMO")
            pts = dados_recorde.get("pontuacao", 0)
            prec = dados_recorde.get("precisao", 0.0)
            self.texto_highscore.text = f"RECORDE: {pts} pts ({prec:.2f}%) por {nome}"
        # Caso ainda não haja nenhuma partida registrada para esta dificuldade.
        else:
            self.texto_highscore.text = "RECORDE: NENHUM REGISTRO"

        # Carrega ou reaproveita do cache a imagem de fundo da música selecionada.
        if fase.fundo is not None:
            caminho = Path(fase.fundo)
            if caminho in self.backgrounds:
                self.background_selecionado = self.backgrounds[caminho]
            else:
                self.background_selecionado = arcade.load_texture(caminho)
                self.backgrounds[caminho] = self.background_selecionado
        else:
            self.background_selecionado = None

        # Recalcula o redimensionamento proporcional da imagem de fundo.
        self.atualizar_tamanho_background()

    # ==========================================
    # REDIMENSIONAMENTO PROPORCIONAL DO FUNDO
    # ==========================================
    # Método que ajusta a largura e altura da imagem de fundo sem distorcer sua proporção original.
    def atualizar_tamanho_background(self):
        # Mantém as dimensões padrão da moldura caso a fase não possua imagem de fundo.
        if self.background_selecionado is None:
            self.fundo_largura = 700
            self.fundo_altura = 315
            return

        # Obtém as dimensões originais em pixels da textura carregada.
        largura_original = self.background_selecionado.width
        altura_original = self.background_selecionado.height
        
        # Define os limites máximos permitidos na tela e calcula a razão de aspecto.
        largura_maxima, altura_maxima = 700, 315
        proporcao = largura_original / altura_original

        # Calcula a largura e altura proporcionais iniciais.
        largura = largura_maxima
        altura = largura / proporcao

        # Reajusta pela altura caso o cálculo inicial ultrapasse o limite vertical.
        if altura > altura_maxima:
            altura = altura_maxima
            largura = altura * proporcao

        # Armazena as dimensões finais calculadas para o desenho na tela.
        self.fundo_largura = largura
        self.fundo_altura = altura
    # ==========================================
    # RENDERIZAÇÃO GRÁFICA
    # ==========================================
    # Método automático do Arcade executado a cada quadro para desenhar os elementos visuais.
    def on_draw(self):
        # Limpa o quadro anterior antes de renderizar os novos elementos.
        self.clear()
        
        # Obtém as dimensões atuais da janela e calcula o eixo horizontal central.
        largura_real = self.window.width
        altura_real = self.window.height
        centro_x = largura_real / 2

        # Posiciona e desenha o título principal da tela.
        self.titulo.x = centro_x
        self.titulo.y = altura_real * 0.92
        self.titulo.draw()

        # Posiciona e desenha o nome da música selecionada.
        self.nome_fase.x = centro_x
        self.nome_fase.y = altura_real * 0.85
        self.nome_fase.draw()

        # Posiciona e desenha o seletor visual de dificuldade.
        self.texto_dificuldade.x = centro_x
        self.texto_dificuldade.y = altura_real * 0.79
        self.texto_dificuldade.draw()

        # Posiciona e desenha o texto de recorde da fase.
        self.texto_highscore.x = centro_x
        self.texto_highscore.y = altura_real * 0.73
        self.texto_highscore.draw()

        # Calcula as coordenadas das quatro bordas da moldura da imagem de fundo.
        fundo_x = centro_x
        fundo_y = altura_real * 0.52
        esquerda = fundo_x - self.fundo_largura / 2
        direita = fundo_x + self.fundo_largura / 2
        baixo = fundo_y - self.fundo_altura / 2
        cima = fundo_y + self.fundo_altura / 2

        # Desenha a textura da imagem de fundo ou um retângulo cinza escuro caso não exista.
        if self.background_selecionado is not None:
            arcade.draw_texture_rect(
                self.background_selecionado,
                arcade.LBWH(esquerda, baixo, self.fundo_largura, self.fundo_altura)
            )
        else:
            arcade.draw_lrbt_rectangle_filled(esquerda, direita, baixo, cima, (50, 50, 50))

        # Desenha a borda cinza ao redor da moldura de pré-visualização.
        arcade.draw_lrbt_rectangle_outline(esquerda, direita, baixo, cima, (130, 130, 130), 4)

        # Posiciona e desenha o indicador de scroll logo abaixo da imagem de fundo.
        self.texto_scroll.x = centro_x
        self.texto_scroll.y = baixo - 26
        self.texto_scroll.draw()

        # ==========================================
        # MATRIZ DE BOTÕES COM SCROLL VERTICAL
        # ==========================================
        # Calcula o intervalo de índices correspondente apenas às linhas visíveis na janela de scroll.
        inicio_visivel = self.linha_scroll * self.colunas_por_linha
        fim_visivel = min(len(self.fases), inicio_visivel + (self.linhas_visiveis * self.colunas_por_linha))

        # Percorre apenas as músicas que estão dentro da janela de scroll atual.
        for i in range(inicio_visivel, fim_visivel):
            # Calcula a coluna (0 a 4) e a linha relativa dentro da área visível (0 ou 1).
            coluna = i % self.colunas_por_linha
            linha_relativa = (i // self.colunas_por_linha) - self.linha_scroll

            # Define as coordenadas horizontais (X) e verticais (Y) do centro de cada botão numerado.
            x = centro_x - 320 + (coluna * 160)
            y = (altura_real * 0.22) - (linha_relativa * 110)

            # Verifica se o botão atual corresponde à música selecionada pelo jogador.
            selecionado = (i == self.indice)
            
            # Define cinza claro caso o botão esteja selecionado, ou cinza escuro caso contrário.
            cor = (180, 180, 180) if selecionado else (60, 60, 60)

            # Desenha o retângulo preenchido de fundo do botão da fase.
            arcade.draw_lrbt_rectangle_filled(x - 65, x + 65, y - 45, y + 45, cor)

            # Desenha uma borda branca destacada ao redor do botão caso ele esteja em foco.
            if selecionado:
                arcade.draw_lrbt_rectangle_outline(x - 67, x + 67, y - 47, y + 47, (220, 220, 220), 4)

            # Posiciona e desenha o número identificador centralizado dentro do botão.
            self.textos_fases[i].x = x
            self.textos_fases[i].y = y
            self.textos_fases[i].draw()

    # ==========================================
    # CONTROLE DE ENTRADAS (MOUSE E TECLADO)
    # ==========================================
    # Método automático do Arcade executado ao girar a rodinha do mouse para rolar a lista de músicas.
    def on_mouse_scroll(self, x, y, scroll_x, scroll_y):
        if not self.fases:
            return

        # Rolar para baixo (scroll_y < 0) avança 1 linha (5 músicas); rolar para cima retrocede 1 linha.
        if scroll_y < 0:
            self.indice = min(len(self.fases) - 1, self.indice + self.colunas_por_linha)
            self.atualizar_fase_selecionada()
        elif scroll_y > 0:
            self.indice = max(0, self.indice - self.colunas_por_linha)
            self.atualizar_fase_selecionada()

    # Método automático do Arcade executado sempre que o jogador pressiona uma tecla neste menu.
    def on_key_press(self, key, modifiers):
        # Retorna para a tela anterior (Menu Principal) caso o jogador pressione a tecla ESC.
        if key == arcade.key.ESCAPE:
            self.window.show_view(self.view_anterior)
            return

        # Ignora os comandos de navegação caso nenhuma música tenha sido carregada.
        if not self.fases:
            return

        # Seta para a esquerda: retrocede para a música anterior e rola a lista automaticamente.
        if key == arcade.key.LEFT:
            self.indice = (self.indice - 1) % len(self.fases)
            self.atualizar_fase_selecionada()

        # Seta para a direita: avança para a próxima música e rola a lista automaticamente.
        elif key == arcade.key.RIGHT:
            self.indice = (self.indice + 1) % len(self.fases)
            self.atualizar_fase_selecionada()

        # Page Down: desce rapidamente uma linha inteira (5 músicas).
        elif key == arcade.key.PAGEDOWN:
            self.indice = min(len(self.fases) - 1, self.indice + self.colunas_por_linha)
            self.atualizar_fase_selecionada()

        # Page Up: sobe rapidamente uma linha inteira (5 músicas).
        elif key == arcade.key.PAGEUP:
            self.indice = max(0, self.indice - self.colunas_por_linha)
            self.atualizar_fase_selecionada()

        # Seta para cima: alterna para o nível de dificuldade anterior dentro da música selecionada.
        elif key == arcade.key.UP:
            total_difs = len(self.fases[self.indice].lista_dificuldades)
            self.indice_dificuldade = (self.indice_dificuldade - 1) % total_difs
            self.atualizar_fase_selecionada()

        # Seta para baixo: alterna para o próximo nível de dificuldade dentro da música selecionada.
        elif key == arcade.key.DOWN:
            total_difs = len(self.fases[self.indice].lista_dificuldades)
            self.indice_dificuldade = (self.indice_dificuldade + 1) % total_difs
            self.atualizar_fase_selecionada()

        # Tecla DELETE: apaga o registro de recorde da Música + Dificuldade selecionadas atualmente.
        elif key == arcade.key.DELETE:
            fase_atual = self.fases[self.indice]
            apagar_ranking_fase(fase_atual.nome, fase_atual.dificuldade_atual)
            self.atualizar_fase_selecionada()
        
        # Tecla ENTER: envia a fase e a dificuldade escolhidas para a tela de carregamento iniciar a partida.
        elif key == arcade.key.ENTER:
            fase_atual = self.fases[self.indice]
            self.window.show_view(TelaCarregamento(self, fase_atual))
            return
