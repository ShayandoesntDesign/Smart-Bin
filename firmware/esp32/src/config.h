#pragma once
#include <Arduino.h>
// DRAFT pin map only. Confirm exact ESP32 variant and pin restrictions before wiring.
namespace Pins {
constexpr uint8_t STEP=26, DIR=27, DRIVER_ENABLE=25;
constexpr uint8_t ESTOP_OK=33, WASTE_PRESENT=32, STATUS_LED=2;
constexpr uint8_t POSITION[4]={13,14,18,19};
constexpr uint8_t COMPARTMENT_FULL[4]={21,22,23,4};
}
namespace Motion {
constexpr uint32_t STEP_PULSE_US=5, MOVE_TIMEOUT_MS=8000;
constexpr uint32_t SENSOR_STABLE_MS=40, MAX_STEPS_PER_MOVE=20000;
constexpr bool DIR_INVERTED=false;
}
namespace Protocol { constexpr uint32_t BAUD=115200, MAX_LINE=96; }
