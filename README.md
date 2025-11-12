# IAM User Audit Scripts

A collection of Python scripts to audit and report on AWS IAM user activity and privileges.

## Scripts

### 1. inactive_users_report.py

Generates a report of IAM users with inactive console or programmatic access.

**Features:**
- Identifies users inactive for 90+ days (configurable)
- Tracks both AWS Console and programmatic (access key) usage
- Reports last activity timestamps in IST timezone
- Exports results to CSV format

**Output:** `inactive_iam_users.csv`

**Report Columns:**
- IAM Username
- AWS Console access status
- Console Last Activity (IST)
- Console Inactive flag (>= 90 days)
- Programmatic access status
- Programmatic Last Activity (IST)
- Programmatic Inactive flag (>= 90 days)

### 2. privilege_check_report.py

Audits IAM users for elevated privilege assignments.

**Features:**
- Checks for AdministratorAccess policy
- Checks for PowerUserAccess policy
- Scans both direct user attachments and group memberships
- Exports results to CSV format

**Output:** `iam_privilege_report.csv`

**Report Columns:**
- IAM Username
- AdministratorAccess (Yes/No)
- PowerUserAccess (Yes/No)

## Prerequisites

- Python 3.6 or higher
- AWS account with appropriate IAM permissions
- AWS credentials configured (see Configuration below)

## Installation

1. Clone or download these scripts

2. Install dependencies:
```bash
pip install -r requirements.txt
```

## Configuration

### AWS Credentials

Configure your AWS credentials using one of these methods:

**Option 1: AWS CLI Configuration**
```bash
aws configure
```

**Option 2: Environment Variables**
```bash
export AWS_ACCESS_KEY_ID="your_access_key"
export AWS_SECRET_ACCESS_KEY="your_secret_key"
export AWS_DEFAULT_REGION="us-east-1"
```

**Option 3: IAM Role (EC2/Lambda)**
- Attach an IAM role with required permissions to your EC2 instance or Lambda function

### Required IAM Permissions

The AWS credentials must have the following IAM permissions:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "iam:GenerateCredentialReport",
        "iam:GetCredentialReport",
        "iam:ListUsers",
        "iam:ListAttachedUserPolicies",
        "iam:ListGroupsForUser",
        "iam:ListAttachedGroupPolicies"
      ],
      "Resource": "*"
    }
  ]
}
```

## Usage

### Generate Inactive Users Report

```bash
python3 inactive_users_report.py
```

**Customization:**
- Modify `THRESHOLD_DAYS = 90` to change the inactivity threshold
- Modify `OUT = "inactive_iam_users.csv"` to change output filename

### Generate Privilege Check Report

```bash
python3 privilege_check_report.py
```

## Output Files

Both scripts generate CSV files that can be:
- Opened in Excel, Google Sheets, or any spreadsheet application
- Processed by other automation tools
- Version controlled for historical tracking
- Shared with compliance and security teams

## Notes

- **IAM is a global service** - these scripts work regardless of AWS region configuration
- The credential report may take a few seconds to generate (script handles polling automatically)
- Root account is excluded from reports
- Timestamps are converted to IST (UTC+5:30) in the inactive users report
- Users with disabled access methods (no password, no active keys) are still included if they meet inactivity criteria

## Troubleshooting

**Issue:** `Unable to locate credentials`
- **Solution:** Configure AWS credentials using one of the methods above

**Issue:** `An error occurred (AccessDenied)`
- **Solution:** Verify your IAM user/role has the required permissions

**Issue:** `Failed to generate credential report`
- **Solution:** Wait a few minutes and try again (AWS rate limits credential report generation)

## Security Considerations

- Store AWS credentials securely
- Use IAM roles instead of access keys when running on EC2/Lambda
- Regularly review users with AdministratorAccess
- Disable or delete inactive users to reduce security risk
- Rotate access keys for active users periodically

## License

These scripts are provided as-is for AWS IAM auditing purposes.
