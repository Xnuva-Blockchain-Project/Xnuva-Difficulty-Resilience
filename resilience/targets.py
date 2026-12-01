"""Research-only integer target arithmetic. No node or network integration.

ASERT integer approximation follows the Bitcoin Cash November 2020 specification:
https://upgradespecs.bitcoincashnode.org/2020-11-15-asert/
The parameters and activation rules of BCH are not adopted here.
"""
MAX_UINT256 = (1 << 256) - 1


def decode(bits: int) -> int:
    if not 0 <= bits <= 0xffffffff or bits & 0x00800000:
        raise ValueError("invalid compact target")
    size, word = bits >> 24, bits & 0x007fffff
    target = word >> (8 * (3 - size)) if size <= 3 else word << (8 * (size - 3))
    if not 1 <= target <= MAX_UINT256:
        raise ValueError("zero or overflowing target")
    return target


def encode(target: int) -> int:
    if not 1 <= target <= MAX_UINT256:
        raise ValueError("target outside uint256")
    size = (target.bit_length() + 7) // 8
    word = target << (8 * (3 - size)) if size <= 3 else target >> (8 * (size - 3))
    if word & 0x00800000:
        word >>= 8
        size += 1
    return (size << 24) | word


def trunc_div(a: int, b: int) -> int:
    if b <= 0:
        raise ValueError("nonpositive divisor")
    return a // b if a >= 0 else -((-a) // b)


def asert_next_bits(*, anchor_bits: int, anchor_height: int,
                    anchor_parent_time: int, parent_height: int,
                    parent_time: int, spacing: int, half_life: int,
                    pow_limit: int) -> int:
    """Parent-only candidate for next nBits; no clock or network inputs."""
    target = decode(anchor_bits)
    if not (1 <= anchor_height <= parent_height and spacing > 0 and
            half_life > 0 and target <= pow_limit <= MAX_UINT256):
        raise ValueError("invalid ASERT inputs")
    drift = parent_time - anchor_parent_time - spacing * (parent_height - anchor_height + 1)
    exponent = trunc_div(drift * 65536, half_life)
    shifts, frac = divmod(exponent, 65536)
    factor = 65536 + ((195766423245049 * frac + 971821376 * frac**2 +
                       5127 * frac**3 + (1 << 47)) >> 48)
    # Bound shifts before allocating huge arbitrary-precision integers.
    if shifts >= 256:
        return encode(pow_limit)
    if shifts <= -257:
        return encode(1)
    value = target * factor
    value = (value << shifts) if shifts >= 0 else (value >> -shifts)
    return encode(max(1, min(pow_limit, value >> 16)))


def europa_legacy_next_bits(*, parent_height: int, parent_bits: int,
                            parent_time: int, retarget_reference_time: int,
                            pow_limit: int, spacing: int = 300) -> int:
    """Reference for Europa's two-block mainnet retarget (non-genesis).
    Caller supplies parent-of-parent-of-parent timestamp on retarget.
    Mirrors historical one-bit intermediate shift; not a generic DAA.
    """
    target = decode(parent_bits)
    if not (parent_height >= 2 and spacing > 0 and target <= pow_limit <= MAX_UINT256):
        raise ValueError("invalid legacy inputs")
    if (parent_height + 1) % 2:
        return parent_bits
    span = 2 * spacing
    elapsed = max(span // 4, min(span * 4, parent_time - retarget_reference_time))
    shift = target.bit_length() > pow_limit.bit_length() - 1
    value = ((target >> int(shift)) * elapsed // span) << int(shift)
    return encode(min(pow_limit, value))
