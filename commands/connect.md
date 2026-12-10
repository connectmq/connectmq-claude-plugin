---
description: Generate code that connects a device or app to your ConnectMQ broker
argument-hint: "[platform, e.g. python, nodejs, esp32, browser, go, csharp, java, mosquitto]"
---

Use the connectmq-connect skill to write a minimal, working client for ConnectMQ on this platform: $ARGUMENTS

If no platform was given, look at the current project (package.json, requirements.txt, go.mod, *.csproj, pom.xml, platformio.ini, *.ino) to infer it, or ask.

Requirements:
- TLS on broker.connectmq.com:8883 (wss://broker.connectmq.com:8084/mqtt for browsers).
- Credentials from the CMQ_CLIENT_ID, CMQ_USERNAME and CMQ_PASSWORD environment variables; never hard-code real values.
- Client ID set to the issued client ID + "_" + a unique suffix.
- Subscribe in the on-connect handler, reconnect with backoff and jitter, publish JSON objects with QoS 1.

Finish by telling the user where to find their credentials (ConnectMQ console → Your Broker / MQTT Connection Settings) and how to run the code.
