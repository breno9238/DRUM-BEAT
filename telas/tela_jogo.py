import arcade
import serial
import configuracoes

from pathlib import Path
from entidades.nota import Nota
from telas.tela_resultados import TelaResultados
from sistemas.gerenciador_skin import GerenciadorSkin
from sistemas.gerenciador_notas import GerenciadorNotas
from sistemas.gerenciador_música import GerenciadorMúsica


# ==========================================
# TELA GAMEPLAY
# ==========================================
class TelaGameplay(arcade.View):
    
    def __init__(self, view_anterior, fase):
        super().__init__()
        self.view_anterior = view_anterior
        self.fase = fase
        
        # ------------------------------------------
        # CARREGAMENTO DE RECURSOS
        # ------------------------------------------
        pasta_skin_atual = Path('skins') / configuracoes.skin_atual
        
        self.notas = GerenciadorNotas(self.fase.notas)
        self.skin = GerenciadorSkin(pasta_skin_atual)
        self.música = GerenciadorMúsica(self.fase.música)
        
        # ------------------------------------------
        # ESTRUTURA DE DADOS DAS NOTAS
        # ------------------------------------------
        self.lista_notas = arcade.SpriteList()
        self.notas_restantes = self.notas.data
        
        # ------------------------------------------
        # REQUISITOS DE PONTUAÇÃO E PLACAR
        # ------------------------------------------
        self.pontuação = 0
        self.combo = 0
        self.max_combo = 0
        self.resultado = ''
        
        # Lê o offset salvo nas configurações (-10.0s a +10.0s)
        self.offset_audio = float(getattr(configuracoes, "offset_audio", 0.0))
        print(f"[GAMEPLAY] Offset carregado: {self.offset_audio:.2f}s")
        
        # Relógio geral da tela e relógio exclusivo das notas
        self.tempo_geral = 0.0
        self.tempo = 0.0
        
        # ------------------------------------------
        # INDICADORES DE PRECISÃO
        # ------------------------------------------
        self.notas_processadas = 0
        self.notas_acertadas = 0
        self.precisao = 100.00
        
        self.cont_perfeito = 0
        self.cont_bom = 0
        self.cont_falha = 0
        
        # ------------------------------------------
        # TEMPORIZADORES DE INÍCIO E FIM
        # ------------------------------------------
        self.musica_iniciada = False
        self.indice = 0
        self.arduino = None
        self.tempo_fim_partida = 0.0
        
        if not configuracoes.usar_teclado:
            try:
                self.arduino = serial.Serial('COM3', 115200, timeout=0, dsrdtr=False)
                self.arduino.reset_input_buffer()
                print("CONEXÃO: Arduino Uno conectado com sucesso.")
            except Exception as e:
                configuracoes.usar_teclado = True
                print(f"AVISO: Arduino não encontrado. Chaveando para modo TECLADO automaticamente: {e}")
        
        # ------------------------------------------
        # GEOMETRIA E POSICIONAMENTO DA PISTA
        # ------------------------------------------
        self.largura_real = self.window.width
        self.altura_real = self.window.height
        self.largura_total_pista = 800
        self.centro_da_tela = self.largura_real / 2
        
        self.colunas_gigantes = [
            self.centro_da_tela - 300,
            self.centro_da_tela - 100,
            self.centro_da_tela + 100,
            self.centro_da_tela + 300
        ]
        
        self.tempo_spawn = ((self.altura_real - configuracoes.Y_RECEPTOR) / configuracoes.velocidade_queda)
        
        # ------------------------------------------
        # RELATÓRIOS VISUAIS EM TEXTO
        # ------------------------------------------
        self.pontuação_display = arcade.Text(
            f'PONTOS: {self.pontuação}',
            50, self.altura_real - 80,
            arcade.color.WHITE, 38, bold=True
        )
        self.precisao_display = arcade.Text(
            f'PRECISÃO:\n{self.precisao:.2f}%',
            50, self.altura_real - 220,
            arcade.color.YELLOW, 38, anchor_x='left', multiline=True, width=400, bold=True
        )
        self.combo_display = arcade.Text(
            f'COMBO: {self.combo}',
            self.centro_da_tela, (self.altura_real / 2) - 60,
            arcade.color.WHITE, 38, anchor_x='center', bold=True
        )
        self.resultado_display = arcade.Text(
            self.resultado,
            self.centro_da_tela, (self.altura_real / 2) + 20,
            arcade.color.WHITE, 32, anchor_x='center', bold=True
        )
    
        # ------------------------------------------
        # CONSTRUÇÃO DOS RECEPTORES FIXOS
        # ------------------------------------------
        self.receptores = arcade.SpriteList()
        for i, x in enumerate(self.colunas_gigantes):
            receptor = arcade.Sprite(self.skin.texturas_receptor[i])
            receptor.center_x = x
            receptor.center_y = configuracoes.Y_RECEPTOR
            receptor.width = 130
            receptor.height = 130
            self.receptores.append(receptor)

    def on_show_view(self):
        # Garante que a janela receba imediatamente os inputs ao trocar de tela
        if self.window:
            self.window.activate()

    # ==========================================
    # ATUALIZAÇÃO LÓGICA
    # ==========================================
    def on_update(self, delta_time):
        delta_time = min(delta_time, 0.05)
        self.tempo_geral += delta_time

        # Se offset_audio >= 0: música espera 'offset_audio' segundos para tocar
        # Se offset_audio < 0: música toca imediatamente em 0.0s e as notas esperam
        atraso_play_musica = max(0.0, self.offset_audio)
        atraso_inicio_notas = max(0.0, -self.offset_audio)

        if not self.musica_iniciada and self.tempo_geral >= atraso_play_musica:
            self.música.play()
            self.musica_iniciada = True

        # Atualiza o relógio das notas descontando o atraso se o offset for negativo
        self.tempo = self.tempo_geral - atraso_inicio_notas
        
        # Leitura do controle físico Arduino
        if not configuracoes.usar_teclado and self.arduino and self.arduino.in_waiting > 0:
            try:
                while self.arduino.in_waiting > 0:
                    sinal = self.arduino.readline().decode('utf-8', errors='ignore').strip().lower()
                    
                    mapa_colunas = {
                        "d": 0, "0": 0,
                        "f": 1, "1": 1,
                        "j": 2, "2": 2,
                        "k": 3, "3": 3
                    }
                    
                    if sinal in mapa_colunas:
                        coluna = mapa_colunas[sinal]
                        print(f"Tecla detectada: {sinal.upper()}")
                        self.processar_batida(coluna)
                        arcade.schedule_once(lambda dt, c=coluna: self.soltar_receptor(c), 0.08)
            except Exception as e:
                print(f"Erro ao ler serial: {e}")
        
        # Atualiza os textos na tela
        self.pontuação_display.text = f'PONTOS: {self.pontuação}'
        self.combo_display.text = f'COMBO: {self.combo}'
        self.precisao_display.text = f'PRECISÃO:\n{self.precisao:.2f}%'
        self.resultado_display.text = self.resultado

        # ------------------------------------------
        # GERAÇÃO DE NOVAS NOTAS (SPAWN) - IGUAL AO ORIGINAL
        # ------------------------------------------
        while self.indice < len(self.notas_restantes):
            tempo_nota, coluna = self.notas_restantes[self.indice]
            if self.tempo < (tempo_nota - self.tempo_spawn):
                break
            
            tempo_restante = tempo_nota - self.tempo
            y_inicial = configuracoes.Y_RECEPTOR + (tempo_restante * configuracoes.velocidade_queda)
            
            nova_nota = Nota(
                coluna,
                y_inicial,
                self.skin.texturas_notas[coluna],
                self.skin.largura_nota,
                self.skin.altura_nota
            )
            nova_nota.center_x = self.colunas_gigantes[coluna]
            nova_nota.width = 130
            nova_nota.height = 130
            
            self.lista_notas.append(nova_nota)
            self.indice += 1
        # ------------------------------------------
        # MOVIMENTAÇÃO E DECAIMENTO DAS NOTAS
        # ------------------------------------------
        for nota in self.lista_notas:
            nota.atualizar(delta_time)
            
            if nota.center_y < (configuracoes.Y_RECEPTOR - 150) and not hasattr(nota, 'computou_miss'):
                self.combo = 0
                self.resultado = 'FALHA'
                self.resultado_display.color = arcade.color.RED
                nota.computou_miss = True
                
                self.cont_falha += 1
                self.notas_processadas += 1
                if self.notas_processadas > 0:
                    self.precisao = (self.notas_acertadas / self.notas_processadas) * 100
            
            if nota.center_y <= -50: 
                nota.remove_from_sprite_lists()
        
        # ------------------------------------------
        # CONCLUSÃO DA PARTIDA (COM DELAY DE 2s)
        # ------------------------------------------
        if self.indice >= len(self.notas_restantes) and len(self.lista_notas) == 0 and self.musica_iniciada:
            self.tempo_fim_partida += delta_time
            
            if self.tempo_fim_partida >= 2.0:
                self.música.stop()
                
                if self.arduino:
                    self.arduino.close()
                
                self.window.show_view(
                    TelaResultados(
                        self.fase.nome,
                        self.fase.dificuldade_atual,
                        self.pontuação,
                        self.max_combo,
                        self.precisao,
                        self.cont_perfeito,
                        self.cont_bom,
                        self.cont_falha
                    )
                )

    # ==========================================
    # RENDERIZAÇÃO GRÁFICA
    # ==========================================
    def on_draw(self):
        self.clear()
        
        esquerda_pista = self.centro_da_tela - (self.largura_total_pista / 2)
        direita_pista = self.centro_da_tela + (self.largura_total_pista / 2)
        
        arcade.draw_lrbt_rectangle_filled(esquerda_pista, direita_pista, 0, self.altura_real, (24, 22, 33))
        
        for x in self.colunas_gigantes:
            arcade.draw_line(x, 0, x, self.altura_real, (38, 35, 53), 3)
        
        self.receptores.draw()
        self.lista_notas.draw()
        self.pontuação_display.draw()
        self.combo_display.draw()
        self.precisao_display.draw()
        self.resultado_display.draw()

    # ==========================================
    # TRATAMENTO DE INPUTS (PRESSIONAR)
    # ==========================================
    def on_key_press(self, key, modifiers):
        if key == arcade.key.ESCAPE:
            self.música.stop()
            if self.arduino:
                self.arduino.close()
                
            from telas.menu_fases import MenuFases
            from telas.menu_principal import MenuPrincipal
            
            self.window.show_view(MenuFases(MenuPrincipal()))
            return True
        
        if not configuracoes.usar_teclado:
            return True
        
        if key not in configuracoes.TECLAS_COLUNAS:
            return True
        
        coluna = configuracoes.TECLAS_COLUNAS[key]
        self.processar_batida(coluna)
        return True

    # ==========================================
    # TRATAMENTO DE INPUTS (SOLTAR)
    # ==========================================
    def on_key_release(self, key, modifiers):
        if not configuracoes.usar_teclado:
            return True

        if key in configuracoes.TECLAS_COLUNAS:
            coluna = configuracoes.TECLAS_COLUNAS[key]
            self.soltar_receptor(coluna)
        
        return True

    # ==========================================
    # MÉTODOS UNIFICADOS DE BATIDA E RECEPTOR
    # ==========================================
    def soltar_receptor(self, coluna):
        self.receptores[coluna].texture = self.skin.texturas_receptor[coluna]
        self.receptores[coluna].width = 130
        self.receptores[coluna].height = 130

    def processar_batida(self, coluna):
        self.receptores[coluna].texture = self.skin.texturas_receptor_clicado[coluna]
        self.receptores[coluna].width = 130
        self.receptores[coluna].height = 130
        
        notas_coluna = [n for n in self.lista_notas if n.coluna == coluna]
        if not notas_coluna:
            return
        
        nota = min(notas_coluna, key=lambda n: abs(n.center_y - configuracoes.Y_RECEPTOR))
        distancia = abs(nota.center_y - configuracoes.Y_RECEPTOR)
        
        if distancia <= 150:
            nota.remove_from_sprite_lists()
            self.combo += 1
            self.max_combo = max(self.max_combo, self.combo)
            
            self.notas_processadas += 1
            self.notas_acertadas += 1
            if self.notas_processadas > 0:
                self.precisao = (self.notas_acertadas / self.notas_processadas) * 100
            
            if distancia <= 75:
                self.pontuação += 300
                self.resultado = 'PERFEITO'
                self.resultado_display.color = arcade.color.LIGHT_GREEN
                self.cont_perfeito += 1
            else:
                self.pontuação += 100
                self.resultado = 'BOM'
                self.resultado_display.color = arcade.color.LIGHT_BLUE
                self.cont_bom += 1
