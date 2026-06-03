# 📝 Cuestionario de Evaluación - Laboratorio 10: Protocolo MQTT

### ❓ Enunciado
¿Por qué no es viable utilizar una arquitectura síncrona HTTP REST para interconectar 10,000 sensores industriales que reportan datos cada 100 milisegundos? Justifique su respuesta basándose en hilos de ejecución de servidor y sobrecarga de paquetes.

### 💡 Respuesta Técnica
No es viable debido a la **saturación crítica instantánea** de los recursos de red y cómputo del servidor. El análisis se divide en dos factores determinantes:

* **Sobrecarga de Paquetes (Network Overhead):**
    * **Volumen de carga:** 10,000 sensores transmitiendo cada 100 ms generan un flujo masivo de **100,000 peticiones por segundo (100k RPS)**.
    * **El problema de HTTP:** Cada petición HTTP REST requiere el envío de cabeceras obligatorias (*Request Method, User-Agent, Host, Cookies, Accept-Encoding*, etc.) que oscilan entre **200 y 800 bytes**, para transportar un cuerpo (payload) JSON de apenas 30 o 50 bytes.
    * **Impacto de ancho de banda:** Estimando una cabecera promedio conservadora de 500 bytes, 100,000 peticiones/seg equivalen a **~50 MB/s (~400 Mbps)** de tráfico desperdiciado únicamente en metadatos redundancy (*overhead*).
    * **La alternativa MQTT:** MQTT reduce la cabecera fija a solo **2 bytes**, disminuyendo drásticamente el uso de ancho de banda y previniendo la congestión de los canales de la planta.

* **Hilos de Ejecución y Concurrencia en el Servidor:**
    * **Acoplamiento Síncrono:** HTTP REST se basa en el modelo síncrono de solicitud-respuesta (*Request-Response*).
    * **Agotamiento de Hilos:** En un servidor web tradicional basado en el modelo *Thread-per-Request* (un hilo por petición), el *thread pool* se agotaría de inmediato. El costo de conmutación de contexto (*context switching*) y el consumo de memoria RAM por cada hilo colapsarían el sistema operativo.
    * **Límites de Arquitecturas Asíncronas en HTTP:** Incluso implementando servidores reactivos (como Node.js o Netty) orientados a bucles de eventos (*Event Loops*), el procesamiento continuo del ciclo de vida de HTTP (handshake TCP/TLS frecuente, parseo complejo de cabeceras de texto plano y cierre de conexiones) elevaría el uso de la CPU a niveles no lineales.
    * **Eficiencia Pub/Sub de MQTT:** MQTT mantiene **conexiones TCP persistentes y livianas** a través de un Broker. Al estar orientado a eventos y desacoplado, elimina la necesidad de crear y destruir sockets constantemente, permitiendo despachar millones de mensajes con un consumo mínimo de CPU y RAM.

---

### ❓ Enunciado
Explique en qué escenarios de desarrollo de software es imperativo utilizar el nivel QoS 2 en lugar de QoS 0.

### 💡 Respuesta Técnica
El nivel **QoS 2 (Exactly Once / Exactamente una vez)** asegura, mediante un protocolo de saludo de cuatro vías (*4-way handshake*: `PUBLISH` → `PUBREC` → `PUBREL` → `PUBCOMP`), que el mensaje llegue al destinatario final **única y estrictamente una vez**, previniendo tanto la pérdida de información como la duplicación de paquetes.

Es obligatorio utilizar QoS 2 en escenarios donde un mensaje duplicado altere la lógica de negocio, genere pérdidas económicas o ponga en riesgo la seguridad:

1.  **Transacciones Financieras e IoT Banking:**
    * Sistemas de peaje automático (telepeaje por RFID), pasarelas de pago IoT o cobro automatizado por consumo de recursos. Un mensaje de débito duplicado debido a reintentos de red (característicos de QoS 1) cobraría dos o más veces al usuario por un único servicio.
2.  **Sistemas de Actuación Crítica y Seguridad Industrial:**
    * Comandos dirigidos a maquinaria pesada, brazos robóticos o válvulas de presión. Si se envía la orden `"ABRIR_VALVULA_5_GRADOS"`, una duplicidad del mensaje haría que la válvula se abriese 10 grados o más, desestabilizando calderas o líneas de producción y provocando fallos catastróficos.
3.  **Gestión de Inventarios Automatizados (Smart Warehousing):**
    * Almacenes robotizados donde los sensores notifican la salida o ingreso de stock. Si un mensaje se duplica, los algoritmos predictivos registrarán un inventario falso, desencadenando órdenes de compra erróneas o desabastecimiento severo.
4.  **Telemedicina y Alertas de Soporte Vital:**
    * Monitoreo médico donde un dispositivo reporta un evento crítico único (ej. la activación de un desfibrilador automático). Un paquete duplicado alteraría el historial de reanimación y confundiría los sistemas automatizados de dosificación médica en emergencias.

> 📊 **Nota:** QoS 0 (*Best Effort*) se reserva para telemetría de alta frecuencia y baja criticidad, como la lectura de temperatura ambiental del laboratorio base, donde la pérdida de un paquete es irrelevante porque será reemplazada por otra lectura nueva en segundos.

---

### ❓ Enunciado
El uso ineficiente de protocolos de red aumenta el procesamiento en centros de datos, incrementando la huella de carbono. ¿Cómo contribuye el diseño de protocolos eficientes como MQTT a la sostenibilidad tecnológica de las regiones rurales del Perú?

### 💡 Respuesta Ética y Sostenible
La optimización del software y la elección de protocolos ligeros no es únicamente una decisión técnica, sino un **acto de responsabilidad ética** que mitiga el impacto ambiental y reduce la exclusión social. El uso de MQTT en entornos rurales peruanos aporta en tres pilares clave:

* **Mitigación de la Huella de Carbono Digital:**
    * Los centros de datos globales consumen cantidades masivas de energía para procesar peticiones pesadas y mantener sus sistemas de refrigeración. Al reducir el tamaño de las transmisiones (de cientos de bytes en HTTP a solo 2 bytes en MQTT), disminuimos los ciclos de reloj de las CPU en los servidores. Menor procesamiento se traduce directamente en un menor consumo eléctrico y una reducción de las emisiones de CO₂.
* **Sostenibilidad en Infraestructuras Energéticas Aisladas:**
    * En la sierra y selva profunda del Perú, las estaciones de monitoreo automatizado (agrícola, meteorológico o alerta temprana de huaicos/heladas) operan con **paneles solares y baterías limitadas**. Protocolos ineficientes como HTTP obligan a los microcontroladores (ESP32, Raspberry Pi) a mantener las antenas de comunicación de radio o celulares encendidas por más tiempo, agotando la batería. La ligereza de MQTT permite transmisiones ultrarrápidas y el uso de modos de sueño profundo (*deep sleep*), extendiendo la vida útil del hardware y minimizando la generación de basura electrónica (baterías químicas desechadas).
* **Inclusión Tecnológica ante la Brecha Digital Rural:**
    * La conectividad en las zonas rurales del Perú suele depender de redes satelitales costosas o conexiones celulares inestables (2G/3G) con alta latencia y tarifas por megabyte consumido. Implementar arquitecturas pesadas como HTTP REST haría inviables económicamente los proyectos comunitarios. MQTT, al requerir un ancho de banda insignificante, viabiliza la implementación de soluciones IoT de bajo costo, permitiendo que las comunidades rurales accedan a tecnologías de prevención y desarrollo de forma justa, sostenible y equitativa.
