#!/usr/bin/env python3
import boto3, csv, sys
from datetime import datetime, timedelta, timezone

OUT = "iam_privilege_report.csv"
ADMIN_ARN = "arn:aws:iam::aws:policy/AdministratorAccess"
POWER_ARN = "arn:aws:iam::aws:policy/PowerUserAccess"

def get_users(iam):
    users = []
    for p in iam.get_paginator("list_users").paginate():
        users += [u["UserName"] for u in p["Users"]]
    return users

def check_access(iam, user):
    admin, power = "No", "No"
    # check directly attached policies
    for p in iam.list_attached_user_policies(UserName=user)["AttachedPolicies"]:
        if p["PolicyArn"] == ADMIN_ARN:
            admin = "Yes"
        if p["PolicyArn"] == POWER_ARN:
            power = "Yes"
    # check groups
    for g in iam.list_groups_for_user(UserName=user)["Groups"]:
        for p in iam.list_attached_group_policies(GroupName=g["GroupName"])["AttachedPolicies"]:
            if p["PolicyArn"] == ADMIN_ARN:
                admin = "Yes"
            if p["PolicyArn"] == POWER_ARN:
                power = "Yes"
    return admin, power

def main():
    iam = boto3.client("iam")  # IAM is global
    users = get_users(iam)
    rows = []
    for u in users:
        a, p = check_access(iam, u)
        rows.append({
            "IAM Username": u,
            "AdministratorAccess": a,
            "PowerUserAccess": p
        })
    with open(OUT, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["IAM Username","AdministratorAccess","PowerUserAccess"])
        w.writeheader()
        w.writerows(rows)
    print(f"✅ Report written: {OUT} ({len(rows)} users)")

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        sys.exit(f"❌ Error: {e}")
