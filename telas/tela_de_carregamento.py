import arcade
from telas.tela_jogo import TelaGameplay


# ==========================================
# TELA DE CARREGAMENTO
# ==========================================
class TelaCarregamento(arcade.View):

    def __init__(self, view_anterior, fase):
        super().__init__()
        self.view_anterior = view_anterior
        self.fase = fase
        self.quadros_desenhados = 0
        self.carregamento_concluido = False

        self.texto_carregando = arcade.Text(
            f"CARREGANDO\n{self.fase.nome}...",
            0, 0,
            arcade.color.WHITE,
            34,
            anchor_x="center",
            anchor_y="center",
            align="center",
            multiline=True,
            width=800,
            bold=True,
        )

    def on_show_view(self):
        arcade.set_background_color((20, 10, 40))

    def on_draw(self):
        self.clear()
        self.texto_carregando.x = self.window.width / 2
        self.texto_carregando.y = self.window.height / 2
        self.texto_carregando.draw()
        self.quadros_desenhados += 1

    def on_update(self, delta_time):
        # Espera desenhar 2 quadros para garantir que "CARREGANDO..." apareça na tela antes de travar no disco
        if self.quadros_desenhados >= 2 and not self.carregamento_concluido:
            self.carregamento_concluido = True
            jogo_pronto = TelaGameplay(self.view_anterior, self.fase)
            self.window.show_view(jogo_pronto)
