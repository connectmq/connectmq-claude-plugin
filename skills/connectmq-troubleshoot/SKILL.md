---
name: connectmq-troubleshoot
description: Diagnose ConnectMQ MQTT connection and delivery problems. Use when a client cannot connect to broker.connectmq.com, gets an MQTT reason code (0x85, 0x86, 0x87, 0x89, 0x8A, 0x8E, 0x97, or MQTT 3.1.1 return codes 2, 3, 4, 5), has TLS or certificate errors, keeps connecting and disconnecting, messages or alerts do not show up in the ConnectMQ console, or alert e-mails/webhooks do not arrive.
---

# Troubleshoot ConnectMQ

Start from the **reason code**. Ask the user for it, or tell them how to get it: MQTT 5 gives precise codes; with mosquitto add `-d`; in libraries log the CONNACK / DISCONNECT / PUBACK reason. PubSubClient (ESP32) `state()` and MQTT 3.1.1 return codes map as shown below.

## Reason codes

| Code | Name | Usual cause | Fix |
|---|---|---|---|
| **0x85** (3.1.1: 2) | Client identifier not valid | Client ID is not the issued ID and does not start with `<issued ID>_`; often a library's random default ID | Use `<issued client ID>_<suffix>` |
| **0x86** (3.1.1: 4) | Bad user name or password | Wrong or deleted credentials, extra spaces when copying, or credentials not sent | Copy again from console → MQTT Connection Settings |
| **0x87** (3.1.1: 5) | Not authorized | ACL denies the topic, or the credential set lacks Publisher/Subscriber permission, or the account/credential is inactive | Check with **Test ACL Policies** on the ACL page; check the credential's permissions |
| **0x8A** | Banned | 10 failed logins in 10 min from one IP → 24 h block; >50 connection attempts in 10 s from one IP → 15 min block | Fix the credentials/client ID; the block lifts by itself |
| **0x8E** | Session taken over | Another client connected with the same client ID | Unique suffix per client (serial, MAC, hostname) |
| **0x97** (3.1.1: 3) | Quota exceeded | On CONNECT: concurrent connections or session minutes used up. On PUBACK: message > 256 KB, messages/second per client exceeded, more than 8 topic levels, retained-message limit, or monthly traffic used up | Check usage in the console; batch/shrink messages; disconnect idle clients; upgrade |
| **0x89** | Server busy | Too many new connections per second (Free 5, Basic 10, Scale 50) or a flooding client | Reconnect backoff with random jitter; spread publishes |

Messages that break a limit are dropped. QoS 0 publishers are not told; QoS 1/2 publishers on MQTT 5 get the reason code in PUBACK/PUBREC, so recommend QoS 1 while testing.

## Symptom checklist

**Connects and drops every few seconds** → two clients share a client ID (0x8E), e.g. same firmware with a hard-coded ID, or the same script started twice. The console's Devices → Connections tab shows the history.

**Sees other people's topics / not its own** → the client sends no username/password and landed on the public test broker. Add credentials.

**TLS errors**
- *Certificate verify failed / unknown CA*: device has no CA store → embed **ISRG Root X1**, or update the OS CA bundle.
- *Hostname mismatch*: connect to `broker.connectmq.com`, not an IP.
- *Wrong device clock*: sync with NTP.
- *Handshake timeout*: firewall blocks 8883 → use `wss://broker.connectmq.com:8084/mqtt`.

**Subscriptions stop after a network blip** → clean sessions: subscriptions are not restored after reconnect. Subscribe in the on-connect callback.

**Messages do not show up in the console**
1. Console shows **Connected** (top right)?
2. Device publishes to the topic you expect? Subscribe to `#` with mosquitto_sub.
3. Topic added on the dashboard (**Add Topic**)?
4. ACL on and *Web console → Full access* off → the console needs an allow rule.
5. Per-field values only appear for JSON objects.

**No alerts raised** → rule Active and not *Not evaluated* (over plan rule limit, or anomaly rule on Free); topic filter and field name match exactly (case sensitive); anomaly rules need their learning messages and numeric values; rule may be in cooldown.

**Alert e-mail / webhook not arriving** → e-mail address must be verified (max 30 alert e-mails/hour, then digest); webhook must be public HTTPS, answer 2xx within 5 s, no redirect; 10 consecutive failures disable the channel; the channel must be ticked under **Notify**.

## Run a connection check

`scripts/check_connection.py` connects to `broker.connectmq.com`, subscribes and publishes one QoS 1 test message to itself, and prints the CONNACK / SUBACK / PUBACK reason codes with an explanation. It needs Python 3.9+ and `pip install "paho-mqtt>=2.0"`.

```bash
# credentials are read from the environment; never put the password on the command line or in chat
export CMQ_CLIENT_ID=connectmq_client_123456
export CMQ_USERNAME=cmq_xxxxxxxxxxxx
export CMQ_PASSWORD='...'
python scripts/check_connection.py                 # TLS 8883
python scripts/check_connection.py --transport wss # 8084, when 8883 is blocked
python scripts/check_connection.py --topic acme/istanbul/assembly/line1/test/telemetry
```

Ask the user to set the environment variables themselves in their own terminal (or let them run the script), rather than having them paste the password into the conversation. The script only talks to the ConnectMQ broker and sends nothing else anywhere.

## Still stuck

Suggest contacting https://connectmq.com/support/ with the tenant code (console → Tenant & Billing Settings), client ID, time of the problem and the reason code. Never send the password. Full docs: https://docs.connectmq.com/reference/troubleshooting
