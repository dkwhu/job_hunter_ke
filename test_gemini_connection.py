"""Small script to test Gemini connectivity before using the app.

Run:
    python3 test_gemini_connection.py

It will:
  - Check that GOOGLE_API_KEY is set
  - Try a tiny request against the configured Gemini model
  - Print a success or detailed error message
"""

from src.resume_match import quick_gemini_health_check


def main() -> None:
    try:
        result = quick_gemini_health_check()
    except Exception as exc:  # noqa: BLE001
        print(f"[FAIL] {exc}")
    else:
        print(f"[OK] Gemini responded with: {result!r}")


if __name__ == "__main__":
    main()

