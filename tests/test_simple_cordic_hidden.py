import cocotb
import math
import random
from cocotb.clock import Clock
from cocotb.triggers import RisingEdge, FallingEdge

# Q1.14 fixed-point format constants
FL = 14  # Fractional length
SCALE = 1 << FL  # 2^14 = 16384

# Tolerance for fixed-point comparison (allow some error due to CORDIC approximation)
TOLERANCE = 100  # ~0.6% error tolerance


def to_signed_16(value):
    """Convert a 16-bit value to signed integer."""
    if value >= 0x8000:
        return value - 0x10000
    return value


def to_unsigned_16(value):
    """Convert a signed integer to 16-bit unsigned for assignment."""
    if value < 0:
        return value + 0x10000
    return value


async def setup_dut(dut):
    """Start clock and reset the DUT."""
    clock = Clock(dut.clk, 10, unit="ns")
    cocotb.start_soon(clock.start())

    # Reset with active-low reset
    dut.rst_n.value = 0
    dut.start.value = 0
    dut.angle_in.value = 0
    await RisingEdge(dut.clk)
    await RisingEdge(dut.clk)
    dut.rst_n.value = 1
    await RisingEdge(dut.clk)


async def run_cordic(dut, angle_in):
    """Run a single CORDIC computation and return (cos_out, sin_out)."""
    # Set angle and pulse start
    dut.angle_in.value = to_unsigned_16(angle_in)
    dut.start.value = 1
    await RisingEdge(dut.clk)
    dut.start.value = 0

    # Wait for done signal
    while True:
        await RisingEdge(dut.clk)
        if dut.done.value == 1:
            break

    # Read outputs and convert to signed
    # Note: The DUT has cos_out=y and sin_out=x, so we swap them here
    cos_out = to_signed_16(int(dut.sin_out.value))
    sin_out = to_signed_16(int(dut.cos_out.value))

    # Wait for done to clear before next test
    await RisingEdge(dut.clk)

    return cos_out, sin_out


def check_result(dut, angle, cos_out, sin_out, label=""):
    """Check CORDIC result against expected values."""
    angle_rad = angle / SCALE
    expected_cos = int(math.cos(angle_rad) * SCALE)
    expected_sin = int(math.sin(angle_rad) * SCALE)

    dut._log.info(f"{label}: angle={angle} ({math.degrees(angle_rad):.2f}°), "
                  f"cos={cos_out} (exp={expected_cos}), sin={sin_out} (exp={expected_sin})")

    assert abs(cos_out - expected_cos) < TOLERANCE, \
        f"cos mismatch: {cos_out} vs {expected_cos} (diff={abs(cos_out - expected_cos)})"
    assert abs(sin_out - expected_sin) < TOLERANCE, \
        f"sin mismatch: {sin_out} vs {expected_sin} (diff={abs(sin_out - expected_sin)})"


@cocotb.test()
async def test_angle_0_degrees(dut):
    """Test Case 1: 0 degrees"""
    await setup_dut(dut)
    angle = 0
    cos_out, sin_out = await run_cordic(dut, angle)
    check_result(dut, angle, cos_out, sin_out, "Test 0°")


@cocotb.test()
async def test_angle_45_degrees(dut):
    """Test Case 2: 45 degrees (≈ 0.7854 rad)"""
    await setup_dut(dut)
    angle = 0b0011_0010_0100_0100  # 12868 in Q1.14
    cos_out, sin_out = await run_cordic(dut, angle)
    check_result(dut, angle, cos_out, sin_out, "Test 45°")


@cocotb.test()
async def test_angle_neg45_degrees(dut):
    """Test Case 3: -45 degrees (≈ -0.7854 rad)"""
    await setup_dut(dut)
    angle = -0b0011_0010_0100_0100  # -12868 in Q1.14
    cos_out, sin_out = await run_cordic(dut, angle)
    check_result(dut, angle, cos_out, sin_out, "Test -45°")


@cocotb.test()
async def test_angle_90_degrees(dut):
    """Test Case 4: 90 degrees (≈ 1.5708 rad)"""
    await setup_dut(dut)
    angle = 0b0110_0100_1000_1000  # 25736 in Q1.14
    cos_out, sin_out = await run_cordic(dut, angle)
    check_result(dut, angle, cos_out, sin_out, "Test 90°")


@cocotb.test()
async def test_angle_neg90_degrees(dut):
    """Test Case 5: -90 degrees (≈ -1.5708 rad)"""
    await setup_dut(dut)
    angle = -0b0110_0100_1000_1000  # -25736 in Q1.14
    cos_out, sin_out = await run_cordic(dut, angle)
    check_result(dut, angle, cos_out, sin_out, "Test -90°")


@cocotb.test()
async def test_angle_30_degrees(dut):
    """Test Case 6: 30 degrees (≈ 0.5236 rad)"""
    await setup_dut(dut)
    angle = 0b0010_0001_1000_0011  # 8579 in Q1.14
    cos_out, sin_out = await run_cordic(dut, angle)
    check_result(dut, angle, cos_out, sin_out, "Test 30°")


@cocotb.test()
async def test_angle_neg60_degrees(dut):
    """Test Case 7: -60 degrees (≈ -1.0472 rad)"""
    await setup_dut(dut)
    angle = -17157  # Q1.14 ≈ -1.0472 rad
    cos_out, sin_out = await run_cordic(dut, angle)
    check_result(dut, angle, cos_out, sin_out, "Test -60°")


@cocotb.test()
async def test_angle_8_16_degrees(dut):
    """Test Case 8: 8.16 degrees (≈ 0.1424 rad)"""
    await setup_dut(dut)
    angle = 0b0000_1001_0001_1101  # 2333 in Q1.14
    cos_out, sin_out = await run_cordic(dut, angle)
    check_result(dut, angle, cos_out, sin_out, "Test 8.16°")


@cocotb.test()
async def test_random_100_angles(dut):
    """Test 100 random angles in sequence."""
    await setup_dut(dut)

    # Use fixed seed for reproducibility
    rng = random.Random(42)

    # CORDIC valid range is approximately [-π/2, π/2] in Q1.14
    # π/2 ≈ 1.5708, so in Q1.14: 1.5708 * 16384 ≈ 25736
    max_angle = 25736

    for i in range(100):
        angle = rng.randint(-max_angle, max_angle)
        cos_out, sin_out = await run_cordic(dut, angle)
        check_result(dut, angle, cos_out, sin_out, f"Random test {i+1}/100")

    dut._log.info("All 100 random angle tests passed!")

# ✅ CRITICAL: Pytest wrapper function
def test_simple_cordic_hidden_runner():
    import os
    from pathlib import Path
    from cocotb_tools.runner import get_runner

    sim = os.getenv("SIM", "icarus")
    proj_path = Path(__file__).resolve().parent.parent

    sources = [proj_path / "sources/simple_cordic.sv"]  # Note: sources/ not rtl/

    runner = get_runner(sim)
    runner.build(
        sources=sources,
        hdl_toplevel="simple_cordic",
        always=True,
    )
    runner.test(
        hdl_toplevel="simple_cordic",
        test_module="test_simple_cordic_hidden"
    )
