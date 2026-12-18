
BUCKET = "lab2-demo"

REGION = "us-east-1"

def banner(text):
    print("\n" + "=" * 70)
    print("  " + text.upper())
    print("=" * 70)


def step(n, text):
    print(f"\n--- {n} ----------------------------------------------------")
    print(text)
