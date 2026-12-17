# Hardware architecture
Laptop performs camera capture, AI inference, waste-category mapping, UI and high-level decision. ESP32 owns local sequencing, actuator interface, sensor sampling, interlocks and faults. Driver switches actuator power. Four destinations are logical IDs 1–4; categories are configured by laptop software, not firmware.

Flow: host SORT -> interlock checks -> ACK -> movement -> position feedback debounce -> driver disable -> DONE. Position confirmation proves diverter position only, not that waste successfully entered the intended compartment.
