import sys
from .streaming_ingest import StreamingIngest
from .vad_detector import VADDetector
from .beep_detector import BeepDetector
from .decision_engine import DecisionEngine
from .playback_scheduler import PlaybackScheduler

def process_call(audio_path: str):
    ingest = StreamingIngest(audio_path)
    vad = VADDetector(mode=3)
    beep = BeepDetector()
    decision = DecisionEngine()
    
    scheduler = PlaybackScheduler(file_path="audios/vm1_output.wav")

    print(f"Processing {audio_path}...")

    last_action = None

    for frame, ts in ingest.stream():
        is_speech = vad.process_frame(frame, ts)
        beep_event = beep.process_frame(frame, ts)
        
        if beep_event:
             print(f"  [Event] {beep_event['type']} at {ts:.2f}s")

        action = decision.process(timestamp=ts, is_speech=is_speech, beep_event=beep_event)

        if action:
            scheduler.schedule(timestamp=ts, reason=decision.playback_reason())
            last_action = action
            
            
    scheduler.stop()

    if decision.playback_time() is None:
        return None, "no_trigger"
    else:
        return decision.playback_time(), decision.playback_reason()


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python -m src.main <path_to_audio_file>")
        sys.exit(1)

    audio_file = sys.argv[1]
    drop_time, reason = process_call(audio_file)

    print("-" * 30)
    if drop_time is None:
        print("RESULT: No voicemail dropped (Greeting never finished?)")
    else:
        print(f"RESULT: Playback scheduled at {drop_time:.2f}s")
        print(f"REASON: {reason}")
    print("-" * 30)