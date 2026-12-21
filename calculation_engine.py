
import re
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP


def format_number(value, places=6):
    text = f"{value:.{places}f}"
    return text.rstrip("0").rstrip(".") if "." in text else text


def calculate_8051_uart_answer(question, verified_results):
    """
    Deterministic calculator for original 8051 Timer 1 Mode 2
    UART baud-rate and TH1 calculations.

    It only runs when the verified UART database record contains
    the expected original 8051 formula.
    """

    q = question.lower()

    # Avoid intercepting unrelated questions.
    if not re.search(r"timer\s*1", q):
        return None

    if not re.search(r"mode\s*2", q):
        return None

    if "baud" not in q:
        return None

    if not re.search(r"\bth1\b|reload\s*value", q):
        return None

    # Require the verified UART formula from the database.
    uart_record = next(
        (
            item for item in verified_results
            if item.get("title", "").lower() == "8051 uart"
        ),
        None
    )

    if uart_record is None:
        return None

    knowledge = uart_record.get("content", "")

    required_phrases = [
        "TH1 = 256",
        "384",
        "SMOD = 0, K = 1",
        "SMOD = 1, K = 2"
    ]

    if not all(phrase in knowledge for phrase in required_phrases):
        return None

    # Read crystal frequency.
    mhz_match = re.search(
        r"(\d+(?:\.\d+)?)\s*mhz\b",
        q,
        re.IGNORECASE
    )

    hz_match = re.search(
        r"(\d[\d,]*(?:\.\d+)?)\s*hz\b",
        q,
        re.IGNORECASE
    )

    try:
        if mhz_match:
            oscillator = Decimal(mhz_match.group(1)) * Decimal("1000000")
        elif hz_match:
            oscillator = Decimal(hz_match.group(1).replace(",", ""))
        else:
            return None

        # Read target baud rate.
        baud_match = re.search(
            r"(\d[\d,]*(?:\.\d+)?)\s*(?:baud|bps)\b",
            q,
            re.IGNORECASE
        )

        if not baud_match:
            baud_match = re.search(
                r"\bbaud(?:\s+rate)?\s*(?:=|:|of|is)?\s*"
                r"(\d[\d,]*(?:\.\d+)?)",
                q,
                re.IGNORECASE
            )

        if not baud_match:
            return None

        target_baud = Decimal(
            baud_match.group(1).replace(",", "")
        )

        # Read requested SMOD.
        smod_match = re.search(
            r"\bsmod\s*(?:=|is)\s*([01])\b",
            q,
            re.IGNORECASE
        )

        if not smod_match:
            return None

        requested_smod = int(smod_match.group(1))

    except InvalidOperation:
        return None

    if oscillator <= 0 or target_baud <= 0:
        return None

    # Original standard 8051 Timer 1 Mode 2 formula:
    #
    # Baud = (2^SMOD * Fosc) / (384 * (256 - TH1))
    #
    # Rearranged:
    #
    # TH1 = 256 - (2^SMOD * Fosc) / (384 * Baud)

    results = {}

    for smod in (0, 1):
        k = Decimal(2) ** smod

        required_count = (
            k * oscillator
            / (Decimal(384) * target_baud)
        )

        rounded_count = required_count.to_integral_value(
            rounding=ROUND_HALF_UP
        )

        th1 = Decimal(256) - rounded_count

        if not (Decimal(0) <= th1 <= Decimal(255)):
            results[smod] = None
            continue

        actual_baud = (
            k * oscillator
            / (Decimal(384) * (Decimal(256) - th1))
        )

        results[smod] = {
            "k": k,
            "required_count": required_count,
            "count": int(rounded_count),
            "th1": int(th1),
            "hex": f"{int(th1):02X}H",
            "actual_baud": actual_baud,
            "exact": required_count == rounded_count
        }

    selected = results[requested_smod]

    if selected is None:
        return None

    k = selected["k"]
    count = selected["count"]
    th1 = selected["th1"]

    lines = [
        "8051 Timer 1 Mode 2 Baud-Rate Calculation",
        "",
        "Verified formula from DEVANTRA knowledge:",
        "",
        r"\[\text{Baud}=\frac{2^{\text{SMOD}}\times F_{\text{osc}}}{384(256-\text{TH1})}\]",
        "",
        "Rearranged formula:",
        "",
        r"\[\text{TH1}=256-\frac{2^{\text{SMOD}}\times F_{\text{osc}}}{384\times\text{Baud}}\]",
        "",
        "Given:",
        f"- Oscillator frequency = {format_number(oscillator)} Hz",
        f"- Required baud rate = {format_number(target_baud)} baud",
        f"- Requested SMOD = {requested_smod}",
        "",
        "Symbolic derivation:",
        "",
        r"\[384\times\text{Baud}\times(256-\text{TH1})=2^{\text{SMOD}}\times F_{\text{osc}}\]",
        "",
        r"\[256-\text{TH1}=\frac{2^{\text{SMOD}}\times F_{\text{osc}}}{384\times\text{Baud}}\]",
        "",
        r"\[\text{TH1}=256-\frac{2^{\text{SMOD}}\times F_{\text{osc}}}{384\times\text{Baud}}\]",
        "",
        "Numerical calculation:",
        "",
        rf"\[\text{{TH1}}=256-\frac{{{format_number(k)}\times{format_number(oscillator)}}}{{384\times{format_number(target_baud)}}}\]",
        "",
        rf"\[\text{{TH1}}=256-{format_number(selected['required_count'])}\]",
        "",
        rf"\[\text{{TH1}}={th1}_{{10}}={selected['hex']}\]",
        "",
        "Comparison of both SMOD configurations:",
        "",
        "| SMOD | K | Count | TH1 decimal | TH1 hexadecimal | Actual baud |",
        "|---:|---:|---:|---:|---|---:|"
    ]



    for smod in (0, 1):
        item = results[smod]

        if item is None:
            lines.append(
                f"| {smod} | {2 ** smod} | Out of range | - | - | - |"
            )
            continue

        status = (
            format_number(item["actual_baud"])
            if item["exact"]
            else format_number(item["actual_baud"]) + " (nearest)"
        )

        lines.append(
            f"| {smod} | {int(item['k'])} | "
            f"{item['count']} | {item['th1']} | "
            f"{item['hex']} | {status} |"
        )

    lines.extend([
        "",
        "Verification using the original formula:",
        "",
        rf"\[\text{{Baud}}=\frac{{{format_number(k)}\times{format_number(oscillator)}}}{{384\times(256-{th1})}}\]",
        "",
        rf"\[\text{{Calculated baud}}={format_number(selected['actual_baud'])}\]",
        "",
    ])
    if selected["exact"]:
        lines.extend([
            "The calculated baud rate matches the required baud rate.",
            "",
            f"Final answer: TH1 = {th1} decimal = {selected['hex']}"
        ])
    else:
        lines.extend([
            "An exact integer reload value is not available.",
            "The displayed TH1 is the nearest integer configuration.",
            "The actual baud rate differs from the requested baud rate.",
            "",
            f"Nearest reload value: TH1 = {th1} decimal = {selected['hex']}"
        ])

    return "\n".join(lines)
