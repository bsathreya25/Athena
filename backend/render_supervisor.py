import os
import signal
import subprocess
import sys
import time


shutdown_requested = False


def handle_shutdown(signum, frame):
    global shutdown_requested
    print(f"Received signal {signum}. Shutting down Athena...", flush=True)
    shutdown_requested = True


def stop_process(process, name):
    if process is None or process.poll() is not None:
        return

    print(f"Stopping {name}...", flush=True)
    process.terminate()

    try:
        process.wait(timeout=10)
    except subprocess.TimeoutExpired:
        print(f"{name} did not stop gracefully. Killing it.", flush=True)
        process.kill()
        process.wait()


def main():
    signal.signal(signal.SIGTERM, handle_shutdown)
    signal.signal(signal.SIGINT, handle_shutdown)

    port = os.getenv("PORT", "8000")

    consumer = None
    api = None
    exit_code = 0

    try:
        print("Starting Athena Kafka consumer...", flush=True)

        consumer = subprocess.Popen([
            sys.executable,
            "-u",
            "-m",
            "backend.consumer",
        ])

        print("Starting Athena FastAPI server...", flush=True)

        api = subprocess.Popen([
            sys.executable,
            "-u",
            "-m",
            "uvicorn",
            "backend.api:app",
            "--host",
            "0.0.0.0",
            "--port",
            port,
        ])

        print(f"Athena API configured on port {port}.", flush=True)

        while not shutdown_requested:
            consumer_status = consumer.poll()
            api_status = api.poll()

            if consumer_status is not None:
                print(
                    f"Kafka consumer exited with code {consumer_status}.",
                    flush=True,
                )
                exit_code = consumer_status or 1
                break

            if api_status is not None:
                print(
                    f"FastAPI exited with code {api_status}.",
                    flush=True,
                )
                exit_code = api_status or 1
                break

            time.sleep(1)

    except Exception as error:
        print(f"Supervisor failure: {error}", flush=True)
        exit_code = 1

    finally:
        stop_process(api, "FastAPI")
        stop_process(consumer, "Kafka consumer")

        print("Athena supervisor stopped.", flush=True)

    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
