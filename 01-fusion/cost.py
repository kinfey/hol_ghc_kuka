"""December 2026 example USD rates per million tokens; not a billing API."""
import argparse

parser = argparse.ArgumentParser()
parser.add_argument("tokens", nargs=3, type=int, metavar="TOKENS",
                    help="uncached input, cached input, output")
args = parser.parse_args()
if min(args.tokens) < 0:
    parser.error("token counts must be nonnegative")


def price(rates):
    return sum(n * rate for n, rate in zip(args.tokens, rates)) / 1_000_000


code = price((.50, .025, 2.50))
flash = price((.05, .005, .25))
print(f"MAI Code 2        ${code:.6f}")
print(f"MAI Code 2 Flash  ${flash:.6f}")
print(f"Flash + Code redo ${flash + code:.6f}")
