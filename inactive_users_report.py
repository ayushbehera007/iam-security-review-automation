#!/usr/bin/env python3
import boto3, csv, sys, time
from io import StringIO
from datetime import datetime, timedelta, timezone

THRESHOLD_DAYS = 90
OUT = "inactive_iam_users.csv"
IST = timezone(timedelta(hours=5, minutes=30))  # IST offset

def parse_date(s):
    if not s or s.lower() in ("n/a","no_information","not_applicable"): 
        return None
    try:
        d = datetime.fromisoformat(s.replace("Z","+00:00"))
        if d.tzinfo is None:
            d = d.replace(tzinfo=timezone.utc)
        return d.astimezone(IST)
    except:
        return None

def get_credential_report(iam):
    # generate once, then poll until COMPLETE
    iam.generate_credential_report()
    for _ in range(15):
        r = iam.get_credential_report()
        # get_credential_report returns Content only when ready
        # but older approach used generate_credential_report() state; using get_credential_report() is reliable
        try:
            content = r.get("Content")
            if content:
                return list(csv.DictReader(StringIO(content.decode())))
        except Exception:
            pass
        time.sleep(2)
    sys.exit("Failed to generate credential report")

def fmt_last(d, now):
    if not d:
        return "Never"
    days = (now - d).days
    return f"{d.strftime('%Y-%m-%d %H:%M:%S %Z')} ({days} days ago)"

def main():
    iam = boto3.client("iam")  # IAM is global
    report = get_credential_report(iam)
    now = datetime.now(IST)
    cutoff = now - timedelta(days=THRESHOLD_DAYS)
    rows = []

    for u in report:
        user = u.get("user")
        if not user or user == "<root_account>":
            continue

        # Console info
        console_enabled = u.get("password_enabled","false").lower() == "true"
        console_last = parse_date(u.get("password_last_used"))

        # Programmatic info (access keys)
        ak1_active = u.get("access_key_1_active","false").lower() == "true"
        ak2_active = u.get("access_key_2_active","false").lower() == "true"
        prog_enabled = ak1_active or ak2_active
        ak1_last = parse_date(u.get("access_key_1_last_used_date"))
        ak2_last = parse_date(u.get("access_key_2_last_used_date"))
        prog_last = max([d for d in (ak1_last, ak2_last) if d], default=None)

        # Inactivity checks: inactive if never used OR last-used < cutoff
        console_inactive = (not console_enabled) or (console_last is None) or (console_last < cutoff)
        prog_inactive = (not prog_enabled) or (prog_last is None) or (prog_last < cutoff)

        # Include user if either console or programmatic access is inactive for >= THRESHOLD_DAYS
        if not (console_inactive or prog_inactive):
            continue

        rows.append({
            "IAM Username": user,
            "AWS Console access": "Yes" if console_enabled else "No",
            "Console Last Activity (IST)": fmt_last(console_last, now),
            "Console Inactive (>= {}d)".format(THRESHOLD_DAYS): "Yes" if console_inactive else "No",
            "Programmatic access (keys)": "Yes" if prog_enabled else "No",
            "Programmatic Last Activity (IST)": fmt_last(prog_last, now),
            "Programmatic Inactive (>= {}d)".format(THRESHOLD_DAYS): "Yes" if prog_inactive else "No",
        })

    # Write CSV
    fieldnames = [
        "IAM Username",
        "AWS Console access",
        "Console Last Activity (IST)",
        "Console Inactive (>= {}d)".format(THRESHOLD_DAYS),
        "Programmatic access (keys)",
        "Programmatic Last Activity (IST)",
        "Programmatic Inactive (>= {}d)".format(THRESHOLD_DAYS),
    ]
    with open(OUT,"w",newline="",encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(rows)

    print(f"✅ Report: {OUT} ({len(rows)} inactive users)")

if __name__=="__main__":
    main()
