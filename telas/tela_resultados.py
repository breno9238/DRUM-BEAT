import arcade

from configuracoes import *

from sistemas.gerenciador_resultados import (
    carregar_ranking,
    salvar_no_ranking,
    apagar_ranking_fase,
)


# ==========================================
# RESULTADOS E RANKING DINÂMICO
# ==========================================
class TelaResultados(arcade.View):

    def __init__(
        self,
        nome_fase,
        dificuldade,
        pontuacao,
        combo,
        precisao=100.00,
        perfeito=0,
        bom=0,
        falha=0
    ):
        super().__init__()

        # ------------------------------------------
        # IDENTIFICADORES DA FASE
        # ------------------------------------------
        self.nome_fase = nome_fase
        self.dificuldade = dificuldade

        # ------------------------------------------
        # ESTATÍSTICAS DA PARTIDA
        # ------------------------------------------
        self.pontuacao = pontuacao
        self.combo = combo
        self.precisao = precisao
        self.perfeito = perfeito
        self.bom = bom
        self.falha = falha

        # ------------------------------------------
        # CONTROLE DA CAIXA DE TEXTO (INPUT DE NOME)
        # ------------------------------------------
        self.nome_jogador = ""
        self.score_salvo = False
        self.mensagem_status = "RECORDE REGISTRADO!"
        self.cor_status = arcade.color.GREEN
        self.piscar_cursor = 0

        # ------------------------------------------
        # ESTRUTURA DO RANKING DINÂMICO AUTOMÁTICO
        # ------------------------------------------
        self.ranking = carregar_ranking(self.nome_fase, self.dificuldade)
        
        self.indice_rolagem = 0
        self.tempo_rolagem = 0.0
        self.direcao_rolagem = 1

    # ==========================================
    # RENDERIZAÇÃO GRÁFICA
    # ==========================================
    def on_draw(self):
        self.clear()
        arcade.set_background_color((20, 10, 40))

        largura_real = self.window.width
        altura_real = self.window.height
        centro_x = largura_real / 2

        self.piscar_cursor += 1

        # ------------------------------------------
        # ATUALIZAÇÃO DA ROLAGEM DINÂMICA
        # ------------------------------------------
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

        # ------------------------------------------
        # TÍTULO PRINCIPAL
        # ------------------------------------------
        arcade.draw_text(
            f'RESULTADO - {self.nome_fase.upper()} ({self.dificuldade})',
            centro_x, altura_real * 0.90,
            arcade.color.CYAN, 48, anchor_x='center', bold=True
        )

        # ==========================================
        # PAINEL ESQUERDO: ESTATÍSTICAS DO JOGADOR
        # ==========================================
        x_painel_esquerdo = centro_x - 580

        arcade.draw_text(f'PONTUAÇÃO: {self.pontuacao}', x_painel_esquerdo, altura_real * 0.75, arcade.color.WHITE, 34, bold=True)
        arcade.draw_text(f'PRECISÃO: {self.precisao:.2f}%', x_painel_esquerdo, altura_real * 0.67, arcade.color.GOLD, 34, bold=True)
        arcade.draw_text(f'PERFEITO: {self.perfeito}', x_painel_esquerdo, altura_real * 0.59, arcade.color.LIGHT_GREEN, 28, bold=True)
        arcade.draw_text(f'BOM: {self.bom}', x_painel_esquerdo, altura_real * 0.52, arcade.color.LIGHT_BLUE, 28, bold=True)
        arcade.draw_text(f'FALHA: {self.falha}', x_painel_esquerdo, altura_real * 0.45, arcade.color.RED, 28, bold=True)
        arcade.draw_text(f'COMBO MAXIMO: {self.combo}', x_painel_esquerdo, altura_real * 0.38, arcade.color.WHITE, 28, bold=True)

        # ------------------------------------------
        # CAIXA DE TEXTO (DIGITAR NOME)
        # ------------------------------------------
        if not self.score_salvo:
            arcade.draw_text('REGISTRE SEU NOME:', x_painel_esquerdo, altura_real * 0.28, arcade.color.CYAN, 24, bold=True)
            
            arcade.draw_lrbt_rectangle_filled(x_painel_esquerdo, x_painel_esquerdo + 420, altura_real * 0.19, altura_real * 0.25, (50, 40, 80))
            arcade.draw_lrbt_rectangle_outline(x_painel_esquerdo, x_painel_esquerdo + 420, altura_real * 0.19, altura_real * 0.25, arcade.color.WHITE, 2)
            
            cursor = "_" if (self.piscar_cursor // 30) % 2 == 0 else ""
            arcade.draw_text(f"{self.nome_jogador}{cursor}", x_painel_esquerdo + 15, altura_real * 0.205, arcade.color.YELLOW, 24, bold=True)
            arcade.draw_text('Aperte ENTER para salvar no ranking', x_painel_esquerdo, altura_real * 0.15, arcade.color.GRAY, 16, bold=True)
        else:
            arcade.draw_text(self.mensagem_status, x_painel_esquerdo, altura_real * 0.23, self.cor_status, 24, bold=True)
        # ==========================================
        # PAINEL DIREITO: TABELA DO RANKING REDESENHADA
        # ==========================================
        x_painel_direito = centro_x - 90
        y_ranking_inicial = altura_real * 0.75

        arcade.draw_text('RANKING DE JOGADORES', x_painel_direito, y_ranking_inicial, arcade.color.CYAN, 34, bold=True)
        arcade.draw_line(x_painel_direito, y_ranking_inicial - 15, x_painel_direito + 680, y_ranking_inicial - 15, arcade.color.GRAY, 3)

        y_cabecalho = y_ranking_inicial - 50
        arcade.draw_text('POS  NOME', x_painel_direito, y_cabecalho, arcade.color.GRAY, 20, bold=True)
        arcade.draw_text('SCORE', x_painel_direito + 320, y_cabecalho, arcade.color.GRAY, 20, bold=True)
        arcade.draw_text('PRECISÃO', x_painel_direito + 470, y_cabecalho, arcade.color.GRAY, 20, bold=True)
        arcade.draw_text('ERROS', x_painel_direito + 610, y_cabecalho, arcade.color.GRAY, 20, bold=True)

        fatia_visivel = self.ranking[self.indice_rolagem : self.indice_rolagem + 10]

        for idx, entrada in enumerate(fatia_visivel):
            pos_real = self.indice_rolagem + idx
            y_linha = y_cabecalho - 42 - (idx * 45)
            
            cor_linha = arcade.color.GOLD if pos_real == 0 else arcade.color.WHITE
            
            texto_pos_nome = f"#{pos_real + 1:02d}  {entrada.get('nome', 'ANÔNIMO')[:16]}"
            texto_score = f"{entrada.get('pontuacao', 0)}"
            texto_prec = f"{entrada.get('precisao', 0.0):.2f}%"
            texto_erros = f"{entrada.get('falha', 0)}"

            arcade.draw_text(texto_pos_nome, x_painel_direito, y_linha, cor_linha, 20, bold=True)
            arcade.draw_text(texto_score, x_painel_direito + 320, y_linha, cor_linha, 20, bold=True)
            arcade.draw_text(texto_prec, x_painel_direito + 470, y_linha, cor_linha, 20, bold=True)
            arcade.draw_text(texto_erros, x_painel_direito + 610, y_linha, cor_linha, 20, bold=True)

        # ------------------------------------------
        # INSTRUÇÕES DE NAVEGAÇÃO
        # ------------------------------------------
        arcade.draw_text(
            'APERTE ESC PARA VOLTAR AO MENU',
            centro_x, altura_real * 0.06,
            arcade.color.GRAY, 22, anchor_x='center', bold=True
        )

    # ==========================================
    # LÓGICA DE SALVAR APENAS O MELHOR SCORE POR NOME
    # ==========================================
    def _registrar_melhor_score(self):
        nome_limpo = self.nome_jogador.strip().upper() or "ANÔNIMO"
        ranking_atual = carregar_ranking(self.nome_fase, self.dificuldade)

        registro_existente = None
        outros_jogadores = []

        for item in ranking_atual:
            nome_item = item.get("nome", "ANÔNIMO").strip().upper()
            if nome_item == nome_limpo:
                # Se houver mais de um registro antigo por algum motivo, pega o maior
                if registro_existente is None or item.get("pontuacao", 0) > registro_existente.get("pontuacao", 0):
                    registro_existente = item
            else:
                outros_jogadores.append(item)

        # Caso 1: Jogador ainda não está no ranking
        if registro_existente is None:
            salvar_no_ranking(
                self.nome_fase, self.dificuldade, nome_limpo,
                self.pontuacao, self.precisao, self.perfeito, self.bom, self.falha
            )
            self.mensagem_status = "RECORDE REGISTRADO!"
            self.cor_status = arcade.color.GREEN

        # Caso 2: Jogador já existe e superou sua pontuação anterior
        elif self.pontuacao > registro_existente.get("pontuacao", 0):
            apagar_ranking_fase(self.nome_fase, self.dificuldade)

            # Reinsere os outros jogadores mantendo seus dados intactos
            for outro in outros_jogadores:
                salvar_no_ranking(
                    self.nome_fase,
                    self.dificuldade,
                    outro.get("nome", "ANÔNIMO"),
                    outro.get("pontuacao", 0),
                    outro.get("precisao", 0.0),
                    outro.get("perfeito", 0),
                    outro.get("bom", 0),
                    outro.get("falha", 0),
                )

            # Salva o novo melhor score deste jogador substituindo o pior
            salvar_no_ranking(
                self.nome_fase, self.dificuldade, nome_limpo,
                self.pontuacao, self.precisao, self.perfeito, self.bom, self.falha
            )
            self.mensagem_status = "NOVO RECORDE PESSOAL ATUALIZADO!"
            self.cor_status = arcade.color.GOLD

        # Caso 3: Jogador já existe e fez pontuação menor ou igual
        else:
            melhor_antigo = registro_existente.get("pontuacao", 0)
            self.mensagem_status = f"MANTIDO SEU MELHOR SCORE ({melhor_antigo} pts)!"
            self.cor_status = arcade.color.YELLOW

        self.score_salvo = True
        self.ranking = carregar_ranking(self.nome_fase, self.dificuldade)

    # ==========================================
    # CAPTURA DE INPUTS (TECLADO)
    # ==========================================
    def on_key_press(self, key, modifiers):
        if key == arcade.key.ESCAPE:
            from telas.menu_fases import MenuFases
            from telas.menu_principal import MenuPrincipal
            
            self.window.show_view(MenuFases(MenuPrincipal()))
            return

        if key == arcade.key.ENTER and not self.score_salvo:
            self._registrar_melhor_score()
            return

        if key == arcade.key.BACKSPACE and not self.score_salvo:
            self.nome_jogador = self.nome_jogador[:-1]
            return

    # ==========================================
    # DIGITAÇÃO DE TEXTO ACUMULADA
    # ==========================================
    def on_text(self, text):
        if self.score_salvo or len(self.nome_jogador) >= 16:
            return

        if text in ('\r', '\n', '\t', '\b'):
            return

        self.nome_jogador += text.upper()
