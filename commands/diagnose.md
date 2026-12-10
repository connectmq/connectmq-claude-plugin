---
description: Diagnose a ConnectMQ connection or delivery problem from a reason code, error or log
argument-hint: "[reason code, error message or symptom]"
---

Use the connectmq-troubleshoot skill to diagnose this ConnectMQ problem: $ARGUMENTS

1. Identify the MQTT reason code or symptom (ask for the CONNACK/PUBACK/SUBACK reason or the log if it is missing).
2. If there is client code in the project, read the connection part and check host, port, TLS, client ID rule, credentials source, resubscribe-on-reconnect and topic rules.
3. Give the most likely cause first, then the exact fix (code change or console setting).
4. If the user wants to verify the fix, offer the skill's check_connection.py script and ask them to set the CMQ_* environment variables in their own terminal. Never ask for the password in the chat.
