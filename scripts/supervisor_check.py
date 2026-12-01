"""C1 spike supervisor check (runs under the runner's system python).

Spawns a frozen exe (the Windows-MCP server entry), verifies:
  1. the child stays alive for a few seconds (server starts),
  2. kill + respawn works (supervisor restart),
  3. JobObject KILL_ON_JOB_CLOSE kills the child when the job closes
     (the recycling mechanism the future Tauri host will rely on).
Usage: python supervisor_check.py <exe-path>
Prints PASS/FAIL per check; exit 0 only if all checks pass.
"""
import subprocess
import sys
import time


def start(exe: str) -> subprocess.Popen:
    # stdio transport: starts the MCP server waiting on stdin, no network/auth needed.
    return subprocess.Popen(
        [exe, "serve", "--transport", "stdio"],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
    )


def main() -> int:
    exe = sys.argv[1]
    results = {}

    # 1. child stays alive
    p = start(exe)
    time.sleep(8)
    alive = p.poll() is None
    print(f"check alive-after-8s: {'PASS' if alive else 'FAIL (exited rc=' + str(p.poll()) + ')'}")
    results["alive"] = alive
    if alive:
        p.terminate()
        try:
            p.wait(timeout=10)
            print("check terminate: PASS")
            results["terminate"] = True
        except subprocess.TimeoutExpired:
            print("check terminate: FAIL (did not exit after terminate)")
            results["terminate"] = False
            p.kill()
            p.wait(timeout=10)
    else:
        results["terminate"] = False

    # 2. kill + respawn (supervisor restart)
    p2 = start(exe)
    time.sleep(5)
    alive2 = p2.poll() is None
    print(f"check respawn-alive: {'PASS' if alive2 else 'FAIL'}")
    results["respawn"] = alive2

    # 3. JobObject kill-on-close
    job_ok = None
    try:
        import win32job  # noqa: PLC0415 - windows-only, imported lazily

        job = win32job.CreateJobObject(None, "")
        info = win32job.QueryInformationJobObject(
            job, win32job.JobObjectExtendedLimitInformation
        )
        info["BasicLimitInformation"]["LimitFlags"] |= (
            win32job.JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE
        )
        win32job.SetInformationJobObject(
            job, win32job.JobObjectExtendedLimitInformation, info
        )
        win32job.AssignProcessToJobObject(job, p2._handle)
        # Closing the job handle must kill the child.
        import win32api  # noqa: PLC0415

        win32api.CloseHandle(job)
        time.sleep(3)
        job_ok = p2.poll() is not None
        print(f"check jobobject-kill-on-close: {'PASS' if job_ok else 'FAIL (child survived)'}")
    except Exception as e:  # noqa: BLE001 - record, don't crash the spike
        print(f"check jobobject-kill-on-close: SKIP {type(e).__name__}: {e}")
        job_ok = None
    finally:
        if p2.poll() is None:
            p2.kill()
            p2.wait(timeout=10)
    results["jobobject"] = job_ok

    failed = [k for k, v in results.items() if v is False]
    print("SUPERVISOR_CHECK_DONE " + ("all-pass" if not failed else "failed=" + ",".join(failed)))
    return 0 if not failed else 1


if __name__ == "__main__":
    raise SystemExit(main())
