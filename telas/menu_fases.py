import re
import arcade
import configuracoes

from pathlib import Path
from entidades.fase import Fase
from telas.tela_de_carregamento import TelaCarregamento
from sistemas.gerenciador_resultados import carregar_ranking, apagar_ranking_fase


# ==========================================
# MENU FASES (ESTRUTURA: fases/musica/*.ini)
# ==========================================
class MenuFases(arcade.View):

    def __init__(self, view_anterior):
        super().__init__()
        
        self.view_anterior = view_anterior
        self.fases = []
        self.indice = 0
        self.indice_dificuldade = 0

        # Controle de scroll da grade de músicas
        self.linha_scroll = 0
        self.colunas_por_linha = 5
        self.linhas_visiveis = 2

        # Cache e controle da imagem de fundo (proporção para 2/3 da tela)
        self.backgrounds = {}
        self.background_selecionado = None
        self.fundo_largura = 680
        self.fundo_altura = 300

        # ------------------------------------------
        # ESTRUTURA DO RANKING DINÂMICO (1/3 DIREITO)
        # ------------------------------------------
        self.ranking = []
        self.indice_rolagem = 0
        self.tempo_rolagem = 0.0
        self.direcao_rolagem = 1

        # ------------------------------------------
        # CONFIGURAÇÃO DOS ELEMENTOS VISUAIS (2/3 ESQUERDOS)
        # ------------------------------------------
        self.titulo = arcade.Text(
            'SELECIONE UMA FASE',
            0, 0,
            arcade.color.WHITE, 42,
            anchor_x='center', bold=True
        )
        
        self.nome_fase = arcade.Text(
            '',
            0, 0,
            (220, 220, 220), 34,
            anchor_x='center', bold=True
        )
        
        self.texto_dificuldade = arcade.Text(
            '',
            0, 0,
            arcade.color.YELLOW, 30,
            anchor_x='center', bold=True
        )

        self.texto_scroll = arcade.Text(
            '',
            0, 0,
            (170, 170, 190), 18,
            anchor_x='center', bold=True
        )

        self.carregar_fases()

    def on_show_view(self):
        arcade.set_background_color((20, 10, 40))

    @staticmethod
    def _chave_ordenacao_natural(caminho):
        partes = re.split(r'(\d+)', caminho.name.lower())
        return [int(p) if p.isdigit() else p for p in partes]

    # ==========================================
    # LEITURA DAS PASTAS DE MÚSICAS
    # ==========================================
    def carregar_fases(self):
        self.fases = []

        if not configuracoes.CAMINHO_PASTA_FASES.is_dir():
            return

        for pasta_musica in sorted(configuracoes.CAMINHO_PASTA_FASES.iterdir(), key=self._chave_ordenacao_natural):
            if not pasta_musica.is_dir() or pasta_musica.name.startswith(('_', '.')):
                continue

            musica_audio = pasta_musica / 'audio.mp3'
            if not musica_audio.is_file():
                continue

            fundo = None
            for nome_img in ('fundo', 'background'):
                for extensao in ('.jpg', '.jpeg', '.png'):
                    caminho = pasta_musica / f'{nome_img}{extensao}'
                    if caminho.is_file():
                        fundo = caminho
                        break
                if fundo is not None:
                    break

            pasta_skin_global = Path('skins') / configuracoes.skin_atual

            fase = Fase(
                len(self.fases) + 1,
                pasta_musica.name,
                pasta_musica,
                pasta_skin_global,
                musica_audio,
                fundo
            )
            self.fases.append(fase)

        self.textos_fases = []
        for i in range(len(self.fases)):
            self.textos_fases.append(
                arcade.Text(
                    str(i + 1),
                    0, 0,
                    arcade.color.WHITE, 28,
                    anchor_x='center', anchor_y='center', bold=True
                )
            )

        self.atualizar_fase_selecionada()

    # ==========================================
    # ATUALIZAÇÃO DA MÚSICA, DIFICULDADE E RANKING
    # ==========================================
    def atualizar_fase_selecionada(self):
        if not self.fases:
            self.nome_fase.text = "NENHUMA MÚSICA ENCONTRADA"
            self.texto_dificuldade.text = ""
            self.texto_scroll.text = ""
            self.background_selecionado = None
            self.ranking = []
            return

        linha_atual = self.indice // self.colunas_por_linha
        if linha_atual < self.linha_scroll:
            self.linha_scroll = linha_atual
        elif linha_atual >= self.linha_scroll + self.linhas_visiveis:
            self.linha_scroll = linha_atual - self.linhas_visiveis + 1

        total_linhas = (len(self.fases) + self.colunas_por_linha - 1) // self.colunas_por_linha
        seta_cima = "▲ " if self.linha_scroll > 0 else ""
        seta_baixo = " ▼" if (self.linha_scroll + self.linhas_visiveis) < total_linhas else ""
        self.texto_scroll.text = f"{seta_cima}MÚSICA {self.indice + 1} DE {len(self.fases)}  (SCROLL: MOUSE / PGUP / PGDN){seta_baixo}"

        fase = self.fases[self.indice]

        total_difs = len(fase.lista_dificuldades)
        if self.indice_dificuldade >= total_difs:
            self.indice_dificuldade = max(0, total_difs - 1)

        fase.indice_dificuldade = self.indice_dificuldade

        self.nome_fase.text = fase.nome
        self.texto_dificuldade.text = f"< DIFICULDADE: {fase.dificuldade_atual} >"
        self.texto_dificuldade.color = fase.cor_dificuldade_atual

        # Carrega a lista completa do ranking para a música + dificuldade atuais
        self.ranking = carregar_ranking(fase.nome, fase.dificuldade_atual)
        self.indice_rolagem = 0
        self.tempo_rolagem = 0.0
        self.direcao_rolagem = 1

        if fase.fundo is not None:
            caminho = Path(fase.fundo)
            if caminho in self.backgrounds:
                self.background_selecionado = self.backgrounds[caminho]
            else:
                self.background_selecionado = arcade.load_texture(caminho)
                self.backgrounds[caminho] = self.background_selecionado
        else:
            self.background_selecionado = None

        self.atualizar_tamanho_background()

    # ==========================================
    # REDIMENSIONAMENTO PROPORCIONAL DO FUNDO
    # ==========================================
    def atualizar_tamanho_background(self):
        if self.background_selecionado is None:
            self.fundo_largura = 680
            self.fundo_altura = 300
            return

        largura_original = self.background_selecionado.width
        altura_original = self.background_selecionado.height
        
        largura_maxima, altura_maxima = 680, 300
        proporcao = largura_original / altura_original

        largura = largura_maxima
        altura = largura / proporcao

        if altura > altura_maxima:
            altura = altura_maxima
            largura = altura * proporcao

        self.fundo_largura = largura
        self.fundo_altura = altura
    # ==========================================
    # RENDERIZAÇÃO GRÁFICA (2/3 ESQUERDA | 1/3 DIREITA)
    # ==========================================
    def on_draw(self):
        self.clear()
        
        largura_real = self.window.width
        altura_real = self.window.height
        centro_x = largura_real / 2

        # Divisão proporcional da tela: 2/3 para seleção e 1/3 para ranking
        largura_painel_esquerdo = largura_real * (2 / 3)
        centro_esquerdo = largura_painel_esquerdo / 2

        # Título principal centralizado no topo
        self.titulo.x = centro_x
        self.titulo.y = altura_real * 0.92
        self.titulo.draw()

        # ==========================================
        # PAINEL ESQUERDO (2/3): SELEÇÃO DE MÚSICA E FASES
        # ==========================================
        self.nome_fase.x = centro_esquerdo
        self.nome_fase.y = altura_real * 0.84
        self.nome_fase.draw()

        self.texto_dificuldade.x = centro_esquerdo
        self.texto_dificuldade.y = altura_real * 0.78
        self.texto_dificuldade.draw()

        fundo_x = centro_esquerdo
        fundo_y = altura_real * 0.56
        esquerda = fundo_x - self.fundo_largura / 2
        direita = fundo_x + self.fundo_largura / 2
        baixo = fundo_y - self.fundo_altura / 2
        cima = fundo_y + self.fundo_altura / 2

        if self.background_selecionado is not None:
            arcade.draw_texture_rect(
                self.background_selecionado,
                arcade.LBWH(esquerda, baixo, self.fundo_largura, self.fundo_altura)
            )
        else:
            arcade.draw_lrbt_rectangle_filled(esquerda, direita, baixo, cima, (50, 50, 50))

        arcade.draw_lrbt_rectangle_outline(esquerda, direita, baixo, cima, (130, 130, 130), 4)

        self.texto_scroll.x = centro_esquerdo
        self.texto_scroll.y = baixo - 26
        self.texto_scroll.draw()

        # Matriz de botões numerados com scroll vertical
        inicio_visivel = self.linha_scroll * self.colunas_por_linha
        fim_visivel = min(len(self.fases), inicio_visivel + (self.linhas_visiveis * self.colunas_por_linha))

        for i in range(inicio_visivel, fim_visivel):
            coluna = i % self.colunas_por_linha
            linha_relativa = (i // self.colunas_por_linha) - self.linha_scroll

            x = centro_esquerdo - 320 + (coluna * 160)
            y = (altura_real * 0.24) - (linha_relativa * 105)

            selecionado = (i == self.indice)
            cor = (180, 180, 180) if selecionado else (60, 60, 60)

            arcade.draw_lrbt_rectangle_filled(x - 62, x + 62, y - 42, y + 42, cor)

            if selecionado:
                arcade.draw_lrbt_rectangle_outline(x - 64, x + 64, y - 44, y + 44, (220, 220, 220), 4)

            self.textos_fases[i].x = x
            self.textos_fases[i].y = y
            self.textos_fases[i].draw()

        # ==========================================
        # PAINEL DIREITO (1/3): TABELA DO RANKING DINÂMICO
        # ==========================================
        if len(self.ranking) > 10:
            self.tempo_rolagem += 1 / 60
            if self.tempo_rolagem >= 2.5:
                self.tempo_rolagem = 0.0
                self.indice_rolagem += self.direcao_rolagem
                if self.indice_rolagem >= len(self.ranking) - 10:
                    self.indice_rolagem = len(self.ranking) - 10
                    self.direcao_rolagem = -1
                elif self.indice_rolagem <= 0:
                    self.indice_rolagem = 0
                    self.direcao_rolagem = 1

        x_painel_direito = largura_painel_esquerdo + 20
        largura_painel_direito = (largura_real * (1 / 3)) - 50
        y_ranking_inicial = altura_real * 0.82

        arcade.draw_text('RANKING DE JOGADORES', x_painel_direito, y_ranking_inicial, arcade.color.CYAN, 28, bold=True)
        arcade.draw_line(
            x_painel_direito, y_ranking_inicial - 15,
            x_painel_direito + largura_painel_direito, y_ranking_inicial - 15,
            arcade.color.GRAY, 3
        )

        # Colunas proporcionais dentro do 1/3 direito da tela
        col_score = x_painel_direito + (largura_painel_direito * 0.50)
        col_prec = x_painel_direito + (largura_painel_direito * 0.66)
        col_erros = x_painel_direito + (largura_painel_direito * 0.89)

        y_cabecalho = y_ranking_inicial - 50
        arcade.draw_text('POS  NOME', x_painel_direito, y_cabecalho, arcade.color.GRAY, 17, bold=True)
        arcade.draw_text('SCORE', col_score, y_cabecalho, arcade.color.GRAY, 17, bold=True)
        arcade.draw_text('PRECISÃO', col_prec, y_cabecalho, arcade.color.GRAY, 17, bold=True)
        arcade.draw_text('ERROS', col_erros, y_cabecalho, arcade.color.GRAY, 17, bold=True)

        fatia_visivel = self.ranking[self.indice_rolagem : self.indice_rolagem + 10]

        for idx, entrada in enumerate(fatia_visivel):
            pos_real = self.indice_rolagem + idx
            y_linha = y_cabecalho - 42 - (idx * 46)
            
            cor_linha = arcade.color.GOLD if pos_real == 0 else arcade.color.WHITE
            
            texto_pos_nome = f"#{pos_real + 1:02d}  {entrada.get('nome', 'ANÔNIMO')[:16]}"
            texto_score = f"{entrada.get('pontuacao', 0)}"
            texto_prec = f"{entrada.get('precisao', 0.0):.2f}%"
            texto_erros = f"{entrada.get('falha', 0)}"

            arcade.draw_text(texto_pos_nome, x_painel_direito, y_linha, cor_linha, 17, bold=True)
            arcade.draw_text(texto_score, col_score, y_linha, cor_linha, 17, bold=True)
            arcade.draw_text(texto_prec, col_prec, y_linha, cor_linha, 17, bold=True)
            arcade.draw_text(texto_erros, col_erros, y_linha, cor_linha, 17, bold=True)

        # Instruções inferiores
        arcade.draw_text(
            'SETAS: MÚSICA E DIFICULDADE  |  ENTER: JOGAR  |  DEL: LIMPAR RANKING  |  ESC: VOLTAR',
            centro_x, altura_real * 0.03,
            arcade.color.GRAY, 18, anchor_x='center', bold=True
        )

    # ==========================================
    # CONTROLE DE ENTRADAS (MOUSE E TECLADO)
    # ==========================================
    def on_mouse_scroll(self, x, y, scroll_x, scroll_y):
        if not self.fases:
            return

        if scroll_y < 0:
            self.indice = min(len(self.fases) - 1, self.indice + self.colunas_por_linha)
            self.atualizar_fase_selecionada()
        elif scroll_y > 0:
            self.indice = max(0, self.indice - self.colunas_por_linha)
            self.atualizar_fase_selecionada()

    def on_key_press(self, key, modifiers):
        if key == arcade.key.ESCAPE:
            self.window.show_view(self.view_anterior)
            return

        if not self.fases:
            return

        if key == arcade.key.LEFT:
            self.indice = (self.indice - 1) % len(self.fases)
            self.atualizar_fase_selecionada()

        elif key == arcade.key.RIGHT:
            self.indice = (self.indice + 1) % len(self.fases)
            self.atualizar_fase_selecionada()

        elif key == arcade.key.PAGEDOWN:
            self.indice = min(len(self.fases) - 1, self.indice + self.colunas_por_linha)
            self.atualizar_fase_selecionada()

        elif key == arcade.key.PAGEUP:
            self.indice = max(0, self.indice - self.colunas_por_linha)
            self.atualizar_fase_selecionada()

        elif key == arcade.key.UP:
            total_difs = len(self.fases[self.indice].lista_dificuldades)
            self.indice_dificuldade = (self.indice_dificuldade - 1) % total_difs
            self.atualizar_fase_selecionada()

        elif key == arcade.key.DOWN:
            total_difs = len(self.fases[self.indice].lista_dificuldades)
            self.indice_dificuldade = (self.indice_dificuldade + 1) % total_difs
            self.atualizar_fase_selecionada()

        elif key == arcade.key.DELETE:
            fase_atual = self.fases[self.indice]
            apagar_ranking_fase(fase_atual.nome, fase_atual.dificuldade_atual)
            self.atualizar_fase_selecionada()
        
        elif key == arcade.key.ENTER:
            fase_atual = self.fases[self.indice]
            self.window.show_view(TelaCarregamento(self, fase_atual))
            return
