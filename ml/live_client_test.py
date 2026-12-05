"""Test client for live.py: prints what the website would receive.

    python ml/live_client_test.py          # press Enter here to send {"type": "reset"}
"""
import argparse
import asyncio
import json

import websockets


async def main(url):
    async with websockets.connect(url) as ws:
        print(f"Connected to {url}. Press Enter to send a reset, Ctrl+C to quit.")

        async def resets():
            while True:
                await asyncio.get_running_loop().run_in_executor(None, input)
                await ws.send(json.dumps({"type": "reset"}))
                print(">>> reset sent")

        asyncio.create_task(resets())
        signals, shown = 0, None
        async for text in ws:
            message = json.loads(text)
            if message["type"] == "signal":  # ~50 a second: only count them
                signals += 1
                continue
            if message["type"] == "verdict":
                key = (message["verdict"], message["score"], message["n_events"])
                extra = f"   [{signals} signal messages since the last line]"
                signals = 0
                if key == shown:  # unchanged once-a-second repeat: one short line
                    print(f"  . {message['verdict']}  bpm {message['bpm']}{extra}")
                    continue
                shown = key
                print(json.dumps(message) + extra)
            else:
                print(json.dumps(message))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--url", default="ws://localhost:8765/live")
    try:
        asyncio.run(main(ap.parse_args().url))
    except KeyboardInterrupt:
        pass
