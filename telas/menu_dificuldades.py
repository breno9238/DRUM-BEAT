import arcade
import configuracoes

class MenuDificuldades(arcade.View):
    def __init__(self, tela_anterior=None):
        super().__init__()
        self.tela_anterior = tela_anterior
        
        # Lista ordenada para controlar a navegação por índice pelas setas
        self.lista_dificuldades = ['facil', 'medio', 'dificil', 'desafio']
        self.indice_selecionado = 1  # Inicia no 'medio' como padrão

        # Posições X e Y calculadas para o Arcade 3.0+ (Left/Bottom)
        # Quadrados de 250x250 distribuídos perfeitamente na tela 1920x1080
        self.botoes = {
            'facil':   {"x": 133,  "y": 415, "largura": 250, "altura": 250, "cor": (46, 204, 113),  "texto": "FÁCIL"},
            'medio':   {"x": 516,  "y": 415, "largura": 250, "altura": 250, "cor": (241, 196, 15), "texto": "MÉDIO"},
            'dificil': {"x": 900,  "y": 415, "largura": 250, "altura": 250, "cor": (230, 126, 34), "texto": "DIFÍCIL"},
            'desafio': {"x": 1283, "y": 415, "largura": 250, "altura": 250, "cor": (231, 76, 60),  "texto": "DESAFIO"}
        }

    def on_draw(self):
        self.clear()
        
        # Título centralizado
        arcade.draw_text(
            "SELECIONE A DIFICULDADE", 
            configuracoes.LARGURA_TELA / 2, 
            850, 
            arcade.color.WHITE, 
            font_size=42, 
            bold=True,
            anchor_x="center"
        )

        # Renderização dos quadrados
        for i, nome in enumerate(self.lista_dificuldades):
            dados = self.botoes[nome]
            
            # Desenha o destaque branco se o quadrado estiver selecionado
            if i == self.indice_selecionado:
                arcade.draw_rect_filled(
                    arcade.XYWH(dados["x"] - 10, dados["y"] - 10, dados["largura"] + 20, dados["altura"] + 20),
                    arcade.color.WHITE
                )

            # Desenha o quadrado colorido principal
            arcade.draw_rect_filled(
                arcade.XYWH(dados["x"], dados["y"], dados["largura"], dados["altura"]),
                dados["cor"]
            )
            
            # Texto interno perfeitamente centralizado no quadrado
            centro_x = dados["x"] + (dados["largura"] / 2)
            centro_y = dados["y"] + (dados["altura"] / 2)
            
            arcade.draw_text(
                dados["texto"], 
                centro_x, centro_y, 
                arcade.color.BLACK, 
                font_size=26, 
                bold=True,
                anchor_x="center", 
                anchor_y="center"
            )

    def on_key_press(self, key, modifiers):
        if key == arcade.key.LEFT:
            self.indice_selecionado = (self.indice_selecionado - 1) % len(self.lista_dificuldades)
            
        elif key == arcade.key.RIGHT:
            self.indice_selecionado = (self.indice_selecionado + 1) % len(self.lista_dificuldades)
            
        elif key in (arcade.key.ENTER, arcade.key.SPACE):
            self.confirmar_selecao()
            
        elif key == arcade.key.ESCAPE and self.tela_anterior:
            self.window.show_view(self.tela_anterior)

    def on_mouse_press(self, x, y, button, modifiers):
        for i, nome in enumerate(self.lista_dificuldades):
            dados = self.botoes[nome]
            
            if (dados["x"] < x < dados["x"] + dados["largura"]) and \
                (dados["y"] < y < dados["y"] + dados["altura"]):
                self.indice_selecionado = i
                self.confirmar_selecao()
                break

    def confirmar_selecao(self):
        """Salva a dificuldade e inicia o jogo direto."""
        dificuldade_escolhida = self.lista_dificuldades[self.indice_selecionado]
        configuracoes.dificuldade_atual = dificuldade_escolhida
        
        # AQUI INICIA O SEU JOGO DIRETO:
        # Substitua pelas chamadas reais da sua gameplay para carregar a música
        print(f"Dificuldade configurada para: {configuracoes.dificuldade_atual}. Iniciando o jogo...")
