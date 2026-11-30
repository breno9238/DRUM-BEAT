import time
import serial

PORTA = "COM3"
BAUD_RATE = 115200

TAMBORES = {
    "0": "🔴 VERMELHO (A0)",
    "1": "🟡 AMARELO  (A1)",
    "2": "🟢 VERDE    (A2)",
    "3": "🔵 AZUL     (A3)",
}

try:
  arduino = serial.Serial(PORTA, BAUD_RATE, timeout=0.05)
  time.sleep(2)
  arduino.reset_input_buffer()

  print(f"Conectado na {PORTA}! Bata nos sensores (Ctrl+C para sair)...\n")

  while True:
    if arduino.in_waiting > 0:
      sinal = arduino.readline().decode("utf-8", errors="ignore").strip()
      if sinal in TAMBORES:
        print(f"Batida -> {TAMBORES[sinal]}")
      elif sinal:
        print(f"Outro sinal recebido: {sinal}")

except serial.SerialException as e:
  print(f"Erro na {PORTA}: {e}")
except KeyboardInterrupt:
  print("\nTeste encerrado.")
finally:
  if "arduino" in locals() and arduino.is_open:
    arduino.close()
