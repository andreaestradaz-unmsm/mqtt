# reto/subscriber_reto.py
import json
from datetime import datetime
import paho.mqtt.client as mqtt
from pydantic import BaseModel, Field, ValidationError

BROKER = "broker.hivemq.com"
PUERTO = 1883
TOPICO = "unmsm/callao/camara/+/telemetria" # Comodín de un nivel

class LecturaSensor(BaseModel):
    sensor_id: str
    timestamp: float
    valor: float = Field(..., ge=-50.0, le=100.0)
    unidad: str

def registrar_error(mensaje_error):
    # Escribir el error en un archivo txt
    tiempo_actual = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open("log_errores.txt", "a") as log_file:
        log_file.write(f"[{tiempo_actual}] {mensaje_error}\n")

def on_connect(client, userdata, flags, rc, properties):
    if rc == 0:
        print("Conectado exitosamente al Broker MQTT")
        client.subscribe(TOPICO)
        print(f"Suscrito a: {TOPICO}")
    else:
        print(f"Error de conexión: {rc}")

def on_message(client, userdata, msg):
    raw_payload = msg.payload.decode()
    partes_topico = msg.topic.split("/")
    camara_id = partes_topico[3]

    try:
        datos_json = json.loads(raw_payload)
        lectura = LecturaSensor(**datos_json)

        # Validación del umbral de temperatura de la empresa
        if lectura.valor > 5.0:
            print(f"[PELIGRO] ¡Pérdida de cadena de frío en Cámara {camara_id}!")
        else:
            print(f"[OK] Cámara {camara_id} segura: {lectura.valor}°C")

    except json.JSONDecodeError as e:
        msg_err = f"JSON Invalido en {msg.topic}: {e}"
        print(f"[ALERTA] {msg_err}")
        registrar_error(msg_err)
    except ValidationError as e:
        # Se descarta el dato y se registra en log_errores.txt
        msg_err = f"Violación de integridad de Pydantic en {msg.topic}:\n{e}"
        print(f"[ALERTA DE SEGURIDAD] Datos descartados. Guardando en log...")
        registrar_error(msg_err)

def main():
    cliente = mqtt.Client(callback_api_version=mqtt.CallbackAPIVersion.VERSION2)
    cliente.on_connect = on_connect
    cliente.on_message = on_message
    cliente.connect(BROKER, PUERTO, 60)
    cliente.loop_forever()

if __name__ == "__main__":
    main()