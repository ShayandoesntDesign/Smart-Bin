# USB Serial Protocol v1
115200 baud, 8N1, ASCII, newline-delimited. CRLF accepted.

Commands:
- `STATUS`
- `SORT,<1..4>,<request-id>` (legacy `SORT,1` parses, but host must use IDs)
- `STOP`
- `RESET`

Responses:
- `READY,KAILABD_CTRL,PROTO=1`
- `ACK,<request-id>,ACCEPTED,OP=<n>`
- `ACK,<request-id>,ERR,<reason>`
- `EVENT,START,OP=<n>,DEST=<n>`
- `DONE,OP=<n>,DEST=<n>,POS=<n>` only after selected position sensor is stable
- `EVENT,FAULT,<fault>,OP=<n>`
- `STATUS,STATE=<...>,POS=<0..4>,ESTOP=<OK|TRIPPED>,FAULT=<...>,OP=<n>`
- `ERR,INVALID_COMMAND`, `STOPPED`, `RESET,OK`

Host must wait for ACK and then DONE/fault. ACK is not completion. On timeout/disconnect, outcome is unknown: query STATUS before any retry. Never automatically resend with a new request ID. STOP is not a substitute for hardwired E-stop.

Firmware currently caches only the latest request ID in RAM. It is not a durable transaction ledger. Full homing, calibrated travel, closed-loop encoder, acceleration profile and robust deduplication remain engineering work.
