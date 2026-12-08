"""Seed the local sample database with demo data for manual testing.

Run from the repo root:   python scripts/seed_demo.py
Safe to re-run. To start over:
    cp testData/test.db data/checkMeIn.db && python scripts/seed_demo.py

Adds to active team TFI123 (team_id 4):
  students: Alex Anderson, Alex Brown, Alex Garcia
  mentor:   Alex Harris
  others:   Alex Jackson, Alex Johnson
(Cameron Anderson and Daughter N are already coaches of TFI123.)

Creates a coach login (Daughter N, barcode 100090):
  user: coach   password: coachpass   role: Coach only

Checks in: Alex Anderson, Alex Harris, Alex Jackson.
Left out (so you can check them in yourself): Alex Brown, Alex Garcia,
Alex Johnson, Cameron Anderson, Daughter N.

Note: accounts are inserted directly rather than with Accounts.addUser(),
because addUser() also tries to send an email.
"""
import os
import sqlite3
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, REPO)

from passlib.apps import custom_app_context as pwd_context  # noqa: E402
from accounts import Role  # noqa: E402
from teams import Teams, TeamMemberType  # noqa: E402
from visits import Visits  # noqa: E402

DB = os.path.join(REPO, "data", "checkMeIn.db")
TEAM_ID = 4  # TFI123

TEAM_MEMBERS = [
    ("200080", TeamMemberType.student),   # Alex Anderson
    ("200040", TeamMemberType.student),   # Alex Brown
    ("200220", TeamMemberType.student),   # Alex Garcia
    ("200160", TeamMemberType.mentor),    # Alex Harris
    ("200120", TeamMemberType.other),     # Alex Jackson
    ("200020", TeamMemberType.other),     # Alex Johnson
]
CHECK_IN = ["200080", "200160", "200120"]

COACH_USER = "coach"
COACH_PASSWORD = "coachpass"
COACH_BARCODE = "100090"  # Daughter N


def main():
    conn = sqlite3.connect(DB)
    teams = Teams()
    visits = Visits()

    for barcode, memberType in TEAM_MEMBERS:
        teams.addMember(conn, TEAM_ID, barcode, memberType)

    if not conn.execute("SELECT 1 FROM accounts WHERE user = ?",
                        (COACH_USER,)).fetchone():
        role = Role()
        role.setCoach(True)
        conn.execute(
            "INSERT INTO accounts(user, password, barcode, role) VALUES(?,?,?,?)",
            (COACH_USER, pwd_context.hash(COACH_PASSWORD), COACH_BARCODE,
             role.getValue()))

    for barcode in CHECK_IN:
        if not visits.inBuilding(conn, barcode):
            visits.checkInMember(conn, barcode)

    conn.commit()

    print("TFI123 roster:")
    for m in teams.getTeamMembers(conn, TEAM_ID):
        print("  %-18s %-8s %s" % (m.name, TeamMemberType(m.type).name,
                                   "IN" if m.present else "-"))
    counts, total = teams.getMemberCounts(teams.getTeamMembers(conn, TEAM_ID))
    print("checked in:", total, {k.name: v for k, v in counts.items()})


if __name__ == "__main__":
    main()
