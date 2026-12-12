"""
check_timetable.py - run this before you push.

Asks whether your timetable is still the same or has changed:
  same    -> records today's date in last_checked.txt, commits and pushes
             (so GitHub sees fresh activity and the Action keeps running)
  changed -> runs update_timetable.py (read new images, preview, save),
             then commits and pushes timetable.json

Run:  python check_timetable.py
"""
import subprocess
import sys
from datetime import date
from pathlib import Path

HERE = Path(__file__).parent


def git(*args: str) -> bool:
    r = subprocess.run(["git", *args], cwd=HERE, capture_output=True, text=True)
    out = (r.stdout + r.stderr).strip()
    if r.returncode != 0:
        if args[0] == "commit" and "nothing to commit" in out:
            print("Nothing new to commit.")
            return True
        print(f"git {' '.join(args)} failed:\n{out}")
        return False
    return True


def push(files: list[str], message: str) -> None:
    if git("add", *files) and git("commit", "-m", message) and git("push"):
        print("Pushed to GitHub.")


def main() -> None:
    answer = input("Is your timetable the SAME as the one already pushed? "
                   "[y = same, n = it changed]: ").strip().lower()

    if answer == "y":
        (HERE / "last_checked.txt").write_text(f"{date.today().isoformat()}\n", encoding="utf-8")
        push(["last_checked.txt"], f"Timetable confirmed unchanged on {date.today()}")
        return

    print("\nOK, let's update it. Pick your new timetable image(s).")
    import update_timetable
    try:
        update_timetable.main()  # reads images, previews, saves, offers to push
    except SystemExit as e:
        if e.code not in (None, 0):
            print(e.code)
            sys.exit(1)

    if input("\nPush timetable.json now (skip if you already pushed above)? [y/n]: ").strip().lower() == "y":
        push(["timetable.json"], "Update timetable")


if __name__ == "__main__":
    main()
