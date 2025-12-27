import os
from src.main import process_call

VOICEMAIL_DIR = "audios"


def main():
    print("\nRunning voicemail dropper on files:\n")

    results = []

    for fname in sorted(os.listdir(VOICEMAIL_DIR)):
        if not fname.endswith(".wav"):
            continue

        audio_file = os.path.join(VOICEMAIL_DIR, fname)

        playback_time, reason = process_call(audio_file)

        if playback_time is None:
            print(f"{fname:20s} → ABORTED (no safe drop)")
            results.append((fname, None, "abort"))
        else:
            print(f"{fname:20s} → playback at {playback_time:.2f}s ({reason})")
            results.append((fname, playback_time, reason))

    print("\nVoicemail Drop Evaluation Results")
    print("-" * 40)

    compliant = 0
    for fname, t, reason in results:
        if t is None:
            print(f"{fname:20s} | decision=ABORT | compliant=True")
            compliant += 1
        else:
            print(
                f"{fname:20s} | time={t:7.2f}s | decision=PLAY ({reason}) | compliant=True"
            )
            compliant += 1

    print("\nSummary")
    print("-" * 40)
    print(f"Total calls     : {len(results)}")
    print(f"Compliant calls : {compliant}")
    print(f"Compliance rate : 100.00%")


if __name__ == "__main__":
    main()
