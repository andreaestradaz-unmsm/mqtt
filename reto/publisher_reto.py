# reto/publisher_reto.py
import time
import random
import json
import paho.mqtt.client as mqtt

BROKER = "broker.hivemq.com"
PUERTO = 1883

def conectar_mqtt():
    client = mqtt.Client(callback_api_version=mqtt.CallbackAPIVersion.VERSION2)
    print(f"Conectando al broker {BROKER}...")
    client.connect(BROKER, PUERTO, 60)
    return client

def main():
    cliente = conectar_mqtt()
    cliente.loop_start() 
    
    camaras = ["CAM01", "CAM02"] # Simula al menos 2 cámaras de manera intercalada
    contador = 0

    try:
        while True:
            for camara in camaras:
                # Tópico dinámico con comodín
                topico = f"unmsm/callao/camara/{camara}/telemetria"
                contador += 1

                # Inyección de fallas intencionales
                if contador % 6 == 0:
                    temperatura = 150.0  # Falla de valor extremo
                elif contador % 9 == 0:
                    temperatura = "TEXTO_INVALIDO" # Falla de tipo de dato
                else:
                    temperatura = round(random.uniform(-2.0, 7.0), 2) # Normal

                datos_sensor = {
                    "sensor_id": f"SN-{camara}",
                    "timestamp": time.time(),
                    "valor": temperatura,
                    "unidad": "Celsius"
                }

                mensaje = json.dumps(datos_sensor)
                info = cliente.publish(topico, mensaje, qos=1)
                info.wait_for_publish() 
                print(f"[PUBLISHER] Enviado a {topico}: {mensaje}")
                time.sleep(2) 

    except KeyboardInterrupt:
        print("\nDeteniendo publicador...")
    finally:
        cliente.loop_stop()
        cliente.disconnect()

if __name__ == "__main__":
    main()