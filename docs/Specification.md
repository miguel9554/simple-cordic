# CORDIC Module Specification

## Overview
This module implements a CORDIC (COordinate Rotation DIgital Computer) algorithm in rotation mode to compute sine and cosine of an input angle. It uses a serial, iterative architecture that performs 15 rotation steps to achieve the desired accuracy.

## Interface Ports

| Port | Direction | Width | Description |
|------|-----------|-------|-------------|
| `clk` | Input | 1-bit | Clock signal |
| `rst_n` | Input | 1-bit | Active-low asynchronous reset |
| `start` | Input | 1-bit | Initiates computation when asserted |
| `angle_in` | Input | 16-bit signed | Input angle in radians (Q1.14 format) |
| `cos_out` | Output | 16-bit signed | Cosine result (Q1.14 format) |
| `sin_out` | Output | 16-bit signed | Sine result (Q1.14 format) |
| `done` | Output | 1-bit | Asserted when computation completes |

## Signaling Interface

**Start-Done Handshake Protocol:**
- Assert `start` for one clock cycle to initiate computation
- The module transitions from IDLE → ROTATE → DONE states
- `done` signal asserts when results are ready (after 17 clock cycles total)
- **Latency:** 17 clock cycles from `start` assertion to `done` assertion
  - 1 cycle for initialization (IDLE → ROTATE transition)
  - 15 cycles for CORDIC iterations
  - 1 cycle for result latching (DONE state)

## Serial Implementation

The CORDIC algorithm is implemented as a **serial iterative architecture**:
- Performs one rotation per clock cycle over 15 iterations
- Each iteration rotates the vector by progressively smaller angles (arctan(2^-i))
- Uses a 3-state FSM (IDLE, ROTATE, DONE) to control the computation flow
- Iteration counter tracks progress through the 15 rotation steps
- Reduces hardware resources compared to parallel implementations at the cost of throughput

## Fixed-Point Format

**Q1.14 Format** (1 sign bit, 1 integer bit, 14 fractional bits):
- **Range:** -2.0 to +1.99993896484375
- **Resolution:** 2^-14 ≈ 0.00006103515625
- **Input angle range:** -π/2 to +π/2 radians (-1.5708 to +1.5708)
- All internal computations and outputs use this format

## CORDIC Constants

### Scaling Factor
**K = 0.607252935008881**

### Arctan Lookup Table

| Iteration (i) | arctan(2^-i) in radians |
|---------------|-------------------------|
| 0 | 0.785398163 |
| 1 | 0.463647609 |
| 2 | 0.244978663 |
| 3 | 0.124354995 |
| 4 | 0.062418810 |
| 5 | 0.031239833 |
| 6 | 0.015623729 |
| 7 | 0.007812341 |
| 8 | 0.003906230 |
| 9 | 0.001953123 |
| 10 | 0.000976562 |
| 11 | 0.000488281 |
| 12 | 0.000244141 |
| 13 | 0.000122070 |
| 14 | 0.000061035 |
