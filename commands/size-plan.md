---
description: Estimate which ConnectMQ plan fits your MQTT workload
argument-hint: "[workload, e.g. 300 sensors, 1 msg/10 s, 200 bytes, 2 dashboards]"
---

Use the connectmq-plan-sizing skill to size a ConnectMQ plan for this workload: $ARGUMENTS

Ask only for the numbers that are missing and that change the result. Show the arithmetic per limit in a table (required vs Free/Basic/Scale), name the binding limit, recommend a plan with headroom, and suggest design changes (gateway aggregation, batching, connect-publish-disconnect) when they would allow a smaller plan. Point to https://connectmq.com/pricing/ as the authoritative price list.
