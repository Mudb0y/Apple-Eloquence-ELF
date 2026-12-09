"""Run against a built module and an installed ECI engine; audio stays in the pipe.

Usage: python3 test_module_stream.py /path/to/sd_eloquence /path/to/eloquence.conf
"""

import signal
import subprocess
import sys
from contextlib import contextmanager


@contextmanager
def module(binary, config):
    process = subprocess.Popen([binary, config], stdin=subprocess.PIPE, stdout=subprocess.PIPE)
    try:
        send(process, "INIT")
        expect(process, b"299 OK LOADED SUCCESSFULLY")
        yield process
    finally:
        if process.poll() is None:
            process.kill()
        process.wait()
        process.stdin.close()
        process.stdout.close()


def send(process, command):
    process.stdin.write(command.encode() + b"\n")
    process.stdin.flush()


def expect(process, response):
    for line in process.stdout:
        if line.rstrip(b"\n") == response:
            return
        if line.startswith((b"3", b"4")):
            raise RuntimeError(f"Unexpected reply: {line!r}")
    raise RuntimeError(f"Module exited before {response!r}")


def speak(process, text, command="SPEAK"):
    send(process, command)
    expect(process, b"202 OK RECEIVING MESSAGE")
    send(process, text + "\n.")
    expect(process, b"701 BEGIN")


def main(binary, config):
    # On failure the context manager must still dispose of the child.
    def timed_out(*_):
        raise TimeoutError("Module protocol timed out")

    signal.signal(signal.SIGALRM, timed_out)
    signal.alarm(20)
    passage = "A sentence long enough to span several audio buffers. " * 24
    with module(binary, config) as process:
        for command, terminal in [("STOP", b"703 STOP"), ("PAUSE", b"704 PAUSE")]:
            speak(process, passage)
            expect(process, b"705 AUDIO")
            send(process, command)
            expect(process, terminal)
            speak(process, "a", "CHAR")
            expect(process, b"705 AUDIO")
            expect(process, b"702 END")

        # Change the settings and submit another utterance during output.
        speak(process, passage)
        expect(process, b"705 AUDIO")
        send(process, "SET\nrate=15\nsynthesis_voice=Reed-en-GB\n.")
        expect(process, b"203 OK SETTINGS RECEIVED")
        speak(process, "Second utterance.")
        expect(process, b"702 END")
        expect(process, b"705 AUDIO")
        expect(process, b"702 END")

        speak(process, passage)
        expect(process, b"705 AUDIO")
        send(process, "QUIT")
        expect(process, b"210 OK QUIT")
        assert process.wait(timeout=3) == 0
    signal.alarm(0)


if __name__ == "__main__":
    main(*sys.argv[1:])
