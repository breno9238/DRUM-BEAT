import arcade
import configuracoes
from pathlib import Path


class GerenciadorMúsica:
    
    def __init__(self, arquivo_música):
        self.arquivo_música = Path(arquivo_música)
        # streaming=False decodifica o áudio inteiro na memória durante o carregamento
        self.música = arcade.load_sound(self.arquivo_música, streaming=False)
        self.player = None
    
    def play(self):
        volume = getattr(configuracoes, 'VOLUME', getattr(configuracoes, 'volume', 0.5))
        self.player = arcade.play_sound(self.música, volume=volume)
    
    def stop(self):
        if self.player:
            arcade.stop_sound(self.player)
