# CORDIC Module Specification

## Overview
This module implements a CORDIC (COordinate Rotation DIgital Computer) algorithm in rotation mode to compute sine and cosine of an input angle. It uses a serial, iterative architecture that performs 15 rotation steps to achieve the desired accuracy.

## CORDIC Algorithm

The CORDIC algorithm performs rotation mode computation to calculate sine and cosine through iterative micro-rotations:

**Initialization:**
- **x₀ = K** (scaling factor to compensate for CORDIC gain)
- **y₀ = 0**
- **z₀ = angle_in** (target angle to rotate)

**Iterative Rotation (for i = 0 to 14):**

At each iteration, the algorithm performs a conditional rotation based on the sign of the remaining angle z:

- If **z ≥ 0** (rotate counter-clockwise):
  - x_{i+1} = x_i - y_i × 2^-i
  - y_{i+1} = y_i + x_i × 2^-i
  - z_{i+1} = z_i - arctan(2^-i)

- If **z < 0** (rotate clockwise):
  - x_{i+1} = x_i + y_i × 2^-i
  - y_{i+1} = y_i - x_i × 2^-i
  - z_{i+1} = z_i + arctan(2^-i)

**Final Results:**
- After 15 iterations, z converges to ~0
- **cos(angle_in) = x_final**
- **sin(angle_in) = y_final**

The algorithm works by decomposing the target rotation angle into a sum of progressively smaller angles from the arctan lookup table, rotating the initial vector (K, 0) accordingly.

## Interface Ports

| Port | Direction | Width | Description |
|------|-----------|-------|-------------|
| `clk` | Input | 1-bit | Clock signal |
| `rst_n` | Input | 1-bit | Active-low asynchronous reset |
| `start` | Input | 1-bit | Initiates computation when asserted |
| `angle_in` | Input | 16-bit signed | Input angle in radians (Q1.14 fixed-point format) |
| `cos_out` | Output | 16-bit signed | Cosine result (Q1.14 fixed-point format) |
| `sin_out` | Output | 16-bit signed | Sine result (Q1.14 fixed-point format) |
| `done` | Output | 1-bit | Asserted when computation completes |

## Signaling Interface

**Start-Done Handshake Protocol:**
- Assert `start` for one clock cycle to initiate computation
- `done` signal asserts when results are ready (after 17 clock cycles total)
- **Latency:** 17 clock cycles from `start` assertion to `done` assertion
  - 1 cycle for initialization
  - 15 cycles for CORDIC iterations
  - 1 cycle for result latching

## Serial Implementation

The CORDIC algorithm is implemented as a **serial iterative architecture**:
- Performs one rotation per clock cycle over 15 iterations
- Each iteration rotates the vector by progressively smaller angles (arctan(2^-i))
- Iteration counter tracks progress through the 15 rotation steps
- Reduces hardware resources compared to parallel implementations at the cost of throughput

## Fixed-Point Format

**Input and Output Format: Q1.14** (1 sign bit, 1 integer bit, 14 fractional bits)

This format applies to:
- **angle_in** (input angle)
- **cos_out** (cosine output)
- **sin_out** (sine output)

**Format Properties:**
- **Range:** -2.0 to +1.99993896484375
- **Resolution:** 2^-14 ≈ 0.00006103515625
- **Valid input angle range:** -π/2 to +π/2 radians (-1.5708 to +1.5708)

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
