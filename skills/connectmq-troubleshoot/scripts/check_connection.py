#!/usr/bin/env python3
"""ConnectMQ connection check.

Connects to broker.connectmq.com with the credentials in the environment
(CMQ_CLIENT_ID, CMQ_USERNAME, CMQ_PASSWORD), subscribes to a test topic,
publishes one QoS 1 message to it and waits for it to come back. Prints the
CONNACK, SUBACK and PUBACK reason codes with an explanation.

The script talks only to the ConnectMQ broker. It does not store or send the
credentials anywhere else, and it never prints the password.

Requires Python 3.9+ and paho-mqtt 2.x:  pip install "paho-mqtt>=2.0"
"""

from __future__ import annotations

import argparse
import json
import os
import secrets
import ssl
import sys
import threading
import time

try:
    import paho.mqtt.client as mqtt
    from paho.mqtt.properties import Properties
    from paho.mqtt.packettypes import PacketTypes
except ImportError:  # pragma: no cover
    sys.exit('paho-mqtt 2.x is required: pip install "paho-mqtt>=2.0"')

HOST = "broker.connectmq.com"
PORTS = {"tls": 8883, "wss": 8084, "tcp": 1883, "ws": 8083}

HINTS = {
    0x85: "Client ID not valid: use your issued client ID or <issued ID>_<suffix>.",
    0x86: "Bad user name or password: copy them again from MQTT Connection Settings (watch for spaces).",
    0x87: "Not authorized: an ACL rule or the credential's Publisher/Subscriber permission blocks this.",
    0x89: "Server busy: too many new connections per second. Add reconnect backoff with jitter.",
    0x8A: "Banned: too many failed attempts from this IP. Fix the cause; the block lifts by itself (max 24 h).",
    0x8E: "Session taken over: another client uses the same client ID. Give each client a unique suffix.",
    0x97: "Quota exceeded: connections, session minutes, message size/rate, topic levels, retained messages or traffic.",
}


def explain(code) -> str:
    value = getattr(code, "value", code)
    name = str(code)
    hint = HINTS.get(value, "")
    return f"0x{value:02X} {name}" + (f"  ->  {hint}" if hint else "")


def main() -> int:
    parser = argparse.ArgumentParser(description="Check a connection to a ConnectMQ broker.")
    parser.add_argument("--transport", choices=sorted(PORTS), default="tls",
                        help="tls 8883 (default), wss 8084, tcp 1883, ws 8083")
    parser.add_argument("--topic", default=None,
                        help="test topic (default: connectmq-check/<random>/ping)")
    parser.add_argument("--suffix", default=None,
                        help="client ID suffix (default: check-<random>)")
    parser.add_argument("--timeout", type=float, default=10.0, help="seconds to wait per step")
    parser.add_argument("--mqtt311", action="store_true", help="use MQTT 3.1.1 instead of MQTT 5")
    args = parser.parse_args()

    issued = os.environ.get("CMQ_CLIENT_ID", "").strip()
    username = os.environ.get("CMQ_USERNAME", "").strip()
    password = os.environ.get("CMQ_PASSWORD", "")
    missing = [n for n, v in (("CMQ_CLIENT_ID", issued), ("CMQ_USERNAME", username), ("CMQ_PASSWORD", password)) if not v]
    if missing:
        print("Missing environment variables: " + ", ".join(missing))
        print("Without credentials a client lands on the public test broker, not on your private broker.")
        return 2

    rnd = secrets.token_hex(3)
    client_id = f"{issued}_{args.suffix or 'check-' + rnd}"
    topic = args.topic or f"connectmq-check/{rnd}/ping"
    port = PORTS[args.transport]
    protocol = mqtt.MQTTv311 if args.mqtt311 else mqtt.MQTTv5

    print(f"Broker    : {args.transport}://{HOST}:{port}" + ("/mqtt" if args.transport in ("ws", "wss") else ""))
    print(f"Protocol  : {'MQTT 3.1.1' if args.mqtt311 else 'MQTT 5'}")
    print(f"Client ID : {client_id}")
    print(f"Username  : {username}")
    print(f"Topic     : {topic}")
    print()

    transport = "websockets" if args.transport in ("ws", "wss") else "tcp"
    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id=client_id,
                         protocol=protocol, transport=transport)
    client.username_pw_set(username, password)
    if transport == "websockets":
        client.ws_set_options(path="/mqtt")
    if args.transport in ("tls", "wss"):
        client.tls_set(cert_reqs=ssl.CERT_REQUIRED)  # system CA store, verifies the hostname

    connected = threading.Event()
    subscribed = threading.Event()
    published = threading.Event()
    received = threading.Event()
    state: dict = {"connack": None, "suback": None, "puback": None, "disconnect": None}
    payload = json.dumps({"check": rnd, "sent": time.time()})

    def on_connect(c, userdata, flags, reason_code, properties):
        state["connack"] = reason_code
        connected.set()

    def on_disconnect(c, userdata, flags, reason_code, properties):
        state["disconnect"] = reason_code
        connected.set()

    def on_subscribe(c, userdata, mid, reason_codes, properties):
        state["suback"] = reason_codes[0] if reason_codes else None
        subscribed.set()

    def on_publish(c, userdata, mid, reason_code, properties):
        state["puback"] = reason_code
        published.set()

    def on_message(c, userdata, msg):
        if msg.topic == topic and msg.payload.decode(errors="replace") == payload:
            received.set()

    client.on_connect = on_connect
    client.on_disconnect = on_disconnect
    client.on_subscribe = on_subscribe
    client.on_publish = on_publish
    client.on_message = on_message

    started = time.monotonic()
    try:
        client.connect(HOST, port, keepalive=30)
    except ssl.SSLError as exc:
        print(f"TLS error: {exc}")
        print("Check the device clock, the CA store (ISRG Root X1) and that you connect to the host name, not an IP.")
        return 1
    except OSError as exc:
        print(f"Network error: {exc}")
        print(f"Port {port} may be blocked. Try --transport wss (port 8084).")
        return 1

    client.loop_start()
    try:
        if not connected.wait(args.timeout) or state["connack"] is None:
            if state["disconnect"] is not None:
                print("Disconnected before CONNACK: " + explain(state["disconnect"]))
            else:
                print(f"No CONNACK within {args.timeout:.0f} s. The network may block port {port}.")
            return 1
        rc = state["connack"]
        print(f"CONNACK   : {explain(rc)}  ({(time.monotonic() - started) * 1000:.0f} ms)")
        if rc.is_failure:
            return 1

        client.subscribe(topic, qos=1)
        if not subscribed.wait(args.timeout):
            print("SUBACK    : no answer")
            return 1
        print(f"SUBACK    : {explain(state['suback'])}")

        props = None
        if not args.mqtt311:
            props = Properties(PacketTypes.PUBLISH)
            props.MessageExpiryInterval = 60
        t0 = time.monotonic()
        client.publish(topic, payload, qos=1, properties=props)
        if not published.wait(args.timeout):
            print("PUBACK    : no answer")
            return 1
        print(f"PUBACK    : {explain(state['puback'])}")

        sub_ok = state["suback"] is not None and not state["suback"].is_failure
        pub_ok = state["puback"] is not None and not state["puback"].is_failure
        if sub_ok and pub_ok:
            if received.wait(args.timeout):
                print(f"Round trip: {(time.monotonic() - t0) * 1000:.0f} ms")
                print("\nResult    : OK - connect, subscribe, publish and receive all work.")
                return 0
            print("Round trip: message not received back")
            return 1
        print("\nResult    : connected, but publish or subscribe was refused (see codes above).")
        return 1
    finally:
        client.disconnect()
        client.loop_stop()


if __name__ == "__main__":
    sys.exit(main())
