# ConnectMQ client snippets

All snippets read `CMQ_CLIENT_ID`, `CMQ_USERNAME` and `CMQ_PASSWORD` from the environment and connect over TLS on port 8883 unless noted. Topic examples follow the ISA-95 pattern `<enterprise>/<site>/<area>/<line>/<device>/<signal>`.

## Contents

- Command line (mosquitto)
- Python (`connectmq` package / plain paho-mqtt)
- Node.js (`@connectmq/mqtt`)
- Browser (MQTT.js over WebSockets)
- Go (`github.com/connectmq/mqtt-go`)
- C# / .NET (`ConnectMQ.Mqtt`)
- Java (Eclipse Paho)
- ESP32 / Arduino (PubSubClient)
- Other languages

## Command line (mosquitto)

Install: `sudo apt install mosquitto-clients`, `brew install mosquitto`, or the Windows installer from mosquitto.org.

```bash
# terminal 1: subscribe
mosquitto_sub -h broker.connectmq.com -p 8883 --capath /etc/ssl/certs \
  -i "${CMQ_CLIENT_ID}_sub" -u "$CMQ_USERNAME" -P "$CMQ_PASSWORD" \
  -t 'acme/istanbul/assembly/#' -v -V mqttv5

# terminal 2: publish
mosquitto_pub -h broker.connectmq.com -p 8883 --capath /etc/ssl/certs \
  -i "${CMQ_CLIENT_ID}_pub" -u "$CMQ_USERNAME" -P "$CMQ_PASSWORD" \
  -t 'acme/istanbul/assembly/line1/cnc-01/telemetry' \
  -m '{"temperature":62.4,"spindleRpm":11950}' -q 1 -V mqttv5
```

- macOS / Windows: replace `--capath /etc/ssl/certs` with `--tls-use-os-certs` (Mosquitto 2.0+). Never use `--insecure`.
- `-d` prints CONNACK reason codes; `-r` publishes retained; `--will-topic` / `--will-payload` set a Last Will.

## Python

```bash
pip install connectmq   # Python 3.9+, installs paho-mqtt 2.x
```

```python
import os, time
import connectmq

with connectmq.Client(
    transport="tls",                                         # tls 8883, wss 8084, tcp 1883, ws 8083
    client_id=os.environ["CMQ_CLIENT_ID"] + "_python-demo",  # issued ID + "_" + unique suffix
    username=os.environ["CMQ_USERNAME"],
    password=os.environ["CMQ_PASSWORD"],
) as client:
    stop = client.subscribe("acme/istanbul/#", lambda msg: print(msg.topic, msg.json()), qos=1)
    while True:
        client.publish("acme/istanbul/assembly/line1/cnc-01/telemetry",
                       {"temperature": 62.4, "spindleRpm": 11950}, qos=1)  # dicts sent as JSON
        time.sleep(5)
```

- One-off: `connectmq.publish(topic, payload, qos=1, retain=True, **auth)`, `connectmq.once(topic, timeout=10, **auth)`, `for msg in connectmq.subscribe(filter, count=100, **auth)`.
- `Client` raises `ConnectionError` when refused and `TimeoutError` when it cannot connect. `client.mqtt` is the paho client.
- Paho reconnects but does not restore subscriptions: check `client.is_connected` and resubscribe, or recreate the `Client`.

Plain paho-mqtt 2.x:

```python
import os, paho.mqtt.client as mqtt

def on_connect(client, userdata, flags, reason_code, properties):
    print("connected:", reason_code)
    client.subscribe("acme/istanbul/#", qos=1)   # resubscribe on every (re)connect

c = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2,
                client_id=os.environ["CMQ_CLIENT_ID"] + "_paho",
                protocol=mqtt.MQTTv5)
c.username_pw_set(os.environ["CMQ_USERNAME"], os.environ["CMQ_PASSWORD"])
c.tls_set()                                       # system CA store
c.on_connect = on_connect
c.on_message = lambda cl, ud, m: print(m.topic, m.payload.decode())
c.connect("broker.connectmq.com", 8883, keepalive=60)
c.loop_forever()
```

## Node.js

```bash
npm install @connectmq/mqtt   # Node 18+, ESM
```

```js
import { connect, subscribe, publish } from '@connectmq/mqtt'

const client = await connect({
  transport: 'tls',
  clientId: `${process.env.CMQ_CLIENT_ID}_node-service`,
  username: process.env.CMQ_USERNAME,
  password: process.env.CMQ_PASSWORD,
  reconnectPeriod: 2000,          // connect() does not reconnect unless this is set
})

await subscribe('acme/istanbul/+/+/+/telemetry', (msg) => console.log(msg.topic, msg.payload), { client, qos: 1 })

setInterval(() => publish('acme/istanbul/assembly/line1/robot-01/telemetry',
  { temperature: 41.8, cycleTime: 12.4 }, { client, qos: 1 }), 5000)
```

`connect()` returns an MQTT.js `MqttClient`; any MQTT.js option is passed through. Default `protocolVersion` is 5.

## Browser (WebSockets)

```html
<script type="module">
  import mqtt from 'https://cdn.jsdelivr.net/npm/mqtt@5.10.1/+esm'
  const client = mqtt.connect('wss://broker.connectmq.com:8084/mqtt', {
    clientId: 'connectmq_client_123456_web-' + Math.random().toString(16).slice(2, 8), // unique per tab
    username: 'SUBSCRIBE_ONLY_USERNAME',
    password: 'SUBSCRIBE_ONLY_PASSWORD',
    protocolVersion: 5,
  })
  client.on('connect', () => client.subscribe('acme/istanbul/+/+/+/telemetry'))
  client.on('message', (topic, payload) => console.log(topic, JSON.parse(payload.toString())))
</script>
```

HTTPS pages must use `wss://…:8084/mqtt` (mixed-content rule). Credentials in the page are public: use a Subscriber-only credential set restricted by ACL.

## Go

```bash
go get github.com/connectmq/mqtt-go   # Go 1.24+
```

```go
c, err := connectmq.Connect(ctx, &connectmq.Options{
    Transport: connectmq.TLS,
    ClientID:  os.Getenv("CMQ_CLIENT_ID") + "_go-service",
    Username:  os.Getenv("CMQ_USERNAME"),
    Password:  os.Getenv("CMQ_PASSWORD"),
})
if err != nil { log.Fatal(err) }
defer c.Close()

unsubscribe, _ := c.Subscribe(ctx, "acme/istanbul/#", 1, func(m connectmq.Message) { fmt.Println(m.Topic, m.String()) })
defer unsubscribe()

_ = c.Publish(ctx, "acme/istanbul/assembly/line1/cnc-01/telemetry",
    map[string]float64{"temperature": 62.4}, 1, false)   // non-byte values are JSON-encoded
```

Import as `connectmq "github.com/connectmq/mqtt-go"`. Uses MQTT 3.1.1 and auto-reconnects, but subscriptions are not restored: check `c.IsConnected()` and resubscribe. `c.Messages(ctx, filter, qos)` returns a channel; `c.WaitForMessage(ctx, filter)` waits for one.

## C# / .NET

```bash
dotnet add package ConnectMQ.Mqtt   # .NET 8+
```

```csharp
using System.Text.Json;
using ConnectMQ.Mqtt;
using MQTTnet.Protocol;

await using var client = await ConnectMQClient.ConnectAsync(new ConnectMQOptions
{
    Transport = MqttTransport.Tls,
    ClientId = Environment.GetEnvironmentVariable("CMQ_CLIENT_ID") + "_dotnet-service",
    Username = Environment.GetEnvironmentVariable("CMQ_USERNAME"),
    Password = Environment.GetEnvironmentVariable("CMQ_PASSWORD"),
});

await using var sub = await client.SubscribeAsync("acme/istanbul/#",
    msg => Console.WriteLine($"{msg.Topic}: {msg.Payload}"), MqttQualityOfServiceLevel.AtLeastOnce);

await client.PublishAsync("acme/istanbul/assembly/line1/robot-01/telemetry",
    JsonSerializer.Serialize(new { temperature = 41.8 }), MqttQualityOfServiceLevel.AtLeastOnce);
```

The client does not reconnect on its own: in a `BackgroundService`, wrap connect + publish loop in an outer retry loop that reconnects when `IsConnected` is false. `WaitForMessageAsync(topic, timeout)` supports request/reply (start waiting before publishing).

## Java (Eclipse Paho v3)

Maven `org.eclipse.paho:org.eclipse.paho.client.mqttv3:1.2.5`.

```java
MqttAsyncClient client = new MqttAsyncClient("ssl://broker.connectmq.com:8883",
        System.getenv("CMQ_CLIENT_ID") + "_java-service", new MemoryPersistence());
MqttConnectOptions o = new MqttConnectOptions();
o.setUserName(System.getenv("CMQ_USERNAME"));
o.setPassword(System.getenv("CMQ_PASSWORD").toCharArray());
o.setKeepAliveInterval(60);
o.setCleanSession(true);
o.setAutomaticReconnect(true);
client.setCallback(new MqttCallbackExtended() {
    public void connectComplete(boolean reconnect, String uri) {
        try { client.subscribe("acme/istanbul/#", 1); } catch (MqttException e) { e.printStackTrace(); }
    }
    public void messageArrived(String t, MqttMessage m) { System.out.println(t + ": " + new String(m.getPayload())); }
    public void connectionLost(Throwable c) { }
    public void deliveryComplete(IMqttDeliveryToken t) { }
});
client.connect(o).waitForCompletion();
```

Do not use `MqttClient.generateClientId()` (refused with 0x85). `ssl://` uses the JVM trust store (Java 8u141+).

## ESP32 / Arduino (WiFiClientSecure + PubSubClient)

```cpp
#include <WiFi.h>
#include <WiFiClientSecure.h>
#include <PubSubClient.h>

const char* CLIENT_ID_PREFIX = "connectmq_client_123456";   // issued client ID
const char* MQTT_USER = "YOUR_USERNAME";
const char* MQTT_PASS = "YOUR_PASSWORD";
// ISRG Root X1 from https://letsencrypt.org/certs/isrgrootx1.pem
const char* ROOT_CA = R"PEM(
-----BEGIN CERTIFICATE-----
...paste the certificate here...
-----END CERTIFICATE-----
)PEM";

WiFiClientSecure net;
PubSubClient mqtt(net);

void connectMqtt() {
  while (!mqtt.connected()) {
    String id = String(CLIENT_ID_PREFIX) + "_esp32-" + String((uint32_t)ESP.getEfuseMac(), HEX);
    if (mqtt.connect(id.c_str(), MQTT_USER, MQTT_PASS)) {
      mqtt.subscribe("acme/istanbul/assembly/line1/esp32-01/cmd");
    } else {
      Serial.printf("MQTT connect failed, state=%d\n", mqtt.state());
      delay(2000 + random(0, 2000));   // backoff with jitter
    }
  }
}

void setup() {
  // ... WiFi.begin(...) and wait for WL_CONNECTED ...
  net.setCACert(ROOT_CA);
  mqtt.setServer("broker.connectmq.com", 8883);
  mqtt.setBufferSize(1024);   // default 256 bytes is too small for most JSON
}

void loop() {
  if (!mqtt.connected()) connectMqtt();
  mqtt.loop();
}
```

PubSubClient: QoS 0 publish, MQTT 3.1.1; `state()` 5 = not authorized (bad username/password), 2 = identifier rejected (bad client ID). For QoS 1/2 or MQTT 5 on ESP-IDF use `esp-mqtt` with the same host, port and certificate. `net.setInsecure()` is for isolating a certificate problem only, never for shipped firmware.

## Other languages

Any MQTT 3.1.1/5 client works: host `broker.connectmq.com`, port 8883 with TLS and system CAs, username/password, client ID `<issued ID>_<suffix>`. More samples (Rust, Dart/Flutter, Swift, Kotlin, PowerShell, Node-RED, Home Assistant): https://github.com/connectmq/mqtt-code-samples and https://docs.connectmq.com/connect/other-languages
