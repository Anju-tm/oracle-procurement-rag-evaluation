"""Download Oracle's official Oracle Fusion Cloud Procurement 26D implementation guide."""
from pathlib import Path
from urllib.request import Request, urlopen

URL = "https://docs.oracle.com/en/cloud/saas/procurement/26d/oapro/implementing-procurement.pdf"
DEST = Path(__file__).resolve().parent / "pdfs" / "Oracle_Fusion_Cloud_Procurement_Implementing_Procurement_26D.pdf"

def main():
    DEST.parent.mkdir(parents=True, exist_ok=True)
    request = Request(URL, headers={"User-Agent": "Mozilla/5.0"})
    print("Downloading the official Oracle 26D PDF. This may take a minute...")
    with urlopen(request, timeout=60) as response, DEST.open("wb") as output:
        while True:
            chunk = response.read(1024 * 1024)
            if not chunk:
                break
            output.write(chunk)
    if DEST.stat().st_size < 100_000:
        DEST.unlink(missing_ok=True)
        raise RuntimeError("The downloaded file was unexpectedly small; download the PDF manually from Oracle Help Center.")
    print(f"Saved: {DEST} ({DEST.stat().st_size:,} bytes)")

if __name__ == "__main__":
    main()
