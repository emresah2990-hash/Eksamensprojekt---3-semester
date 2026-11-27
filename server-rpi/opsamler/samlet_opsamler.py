"""Kører MQTT og UART opsamleren samtidig i hver sin tråd."""
import threading

threading.Thread(target=__import__, args=("mqtt_opsamler",), daemon=True).start()
__import__("uart_opsamler")
