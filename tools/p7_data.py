"""Project 7 business continuity and incident response content for the fictional Orvanta Payments UAB.

All wording is original. Recovery times, exercise results and incidents are simulated.
Regulatory deadlines were checked in November 2026: see NOTIFICATIONS for the verification status of each.
"""

BIA_DATE = "28 May 2027"
BCP_DATE = "25 June 2027"
IR_DATE = "4 June 2027"
EXERCISE_DATE = "13 May 2027"
AAR_DATE = "20 May 2027"
AS_OF = "25 June 2027"

BUCKETS = [1, 4, 8, 24, 72, 168]
BUCKET_LABEL = {1: "1 hour", 4: "4 hours", 8: "8 hours", 24: "24 hours", 72: "3 days", 168: "1 week"}
# process: (impact rating 1-5 at each bucket, RTO hours, RPO minutes, suppliers, peak or deadline)
BIA = {
    "BP-01": ((2, 3, 4, 5, 5, 5), 4, 5, "AWS, Cloudflare", "Weekdays 09:00 to 18:00 CET; month-end"),
    "BP-02": ((1, 2, 3, 4, 5, 5), 8, 5, "AWS, Vaskora Bank", "Daily payout cut-off at 15:00"),
    "BP-03": ((2, 3, 4, 4, 5, 5), 4, 5, "AWS", "Weekdays; payroll dates"),
    "BP-04": ((1, 2, 3, 4, 5, 5), 8, 15, "AWS, Tessarin", "Evenings and weekends"),
    "BP-05": ((1, 2, 3, 4, 5, 5), 8, 5, "Vaskora Bank, AWS", "Daily reconciliation by 11:00"),
    "BP-06": ((1, 1, 2, 3, 4, 5), 24, 60, "Kyrovia, AWS", "None"),
    "BP-07": ((1, 2, 3, 3, 4, 5), 24, 60, "Kyrovia", "Continuous"),
    "BP-08": ((1, 2, 2, 3, 4, 4), 24, 1440, "Helvora, Zendesk", "Weekdays 08:00 to 20:00"),
    "BP-09": ((1, 1, 1, 2, 3, 4), 72, 60, "GitHub, AWS", "Release days"),
    "BP-10": ((2, 3, 4, 5, 5, 5), 4, 5, "AWS, PagerDuty", "Continuous"),
    "BP-11": ((1, 2, 3, 3, 4, 5), 8, 1440, "Okta, Jamf, Personio", "Mondays, for joiners"),
    "BP-12": ((1, 1, 2, 3, 4, 5), 24, 1440, "Atlassian, Google Workspace", "Reporting deadlines"),
}
SCENARIOS = [("S1", "Loss of one availability zone"), ("S2", "Data loss or ransomware"), ("S3", "Loss of the AWS region"), ("S4", "Loss of a critical supplier"),
             ("S5", "Loss of an office"), ("S6", "Loss of the identity provider")]
# process: estimated recovery hours for S1..S6 with today's arrangements (None = scenario does not affect the process)
CAPABILITY = {
    "BP-01": (0.25, 3, 20, 1, 1, 2), "BP-02": (0.25, 3, 20, 48, 1, 2), "BP-03": (0.25, 3, 20, None, 1, 2), "BP-04": (0.25, 3, 20, 96, 1, 2),
    "BP-05": (0.25, 3, 20, 48, 1, 2), "BP-06": (0.25, 4, 20, 24, 1, 2), "BP-07": (0.25, 4, 20, 8, 1, 2), "BP-08": (None, None, None, 4, 1, 2),
    "BP-09": (None, 4, None, 24, 1, 2), "BP-10": (0.25, 3, 20, None, 1, 2), "BP-11": (None, None, None, 2, 1, 2), "BP-12": (None, 8, None, None, 1, 2),
}
# scenario: (strategy, how recovery works, basis for the estimate, residual gap)
STRATEGY = {
    "S1": ("Run across three availability zones", "Kubernetes reschedules workloads and the database fails over automatically. No decision is needed.", "Failover observed in routine maintenance", "None"),
    "S2": ("Restore from isolated, immutable backups", "Restore the ledger and databases into a clean environment from the backup account, verify with service owners, then reconnect.",
           "Restore tests: 4 h 10 min in January, 3 h 20 min in April", "None for restore. Detection speed decides how much data is affected"),
    "S3": ("Accept for now, with manual recovery to a second EU region", "Rebuild the platform from Terraform in a second region and restore from the backup copy held there.",
           "Estimate of about 20 hours. Not tested. Runbook due 30 June 2027", "Exceeds the recovery time objective of six critical processes. Accepted under RA-01 until 31 December 2027"),
    "S4": ("Fallbacks where they exist, exit plans where they do not", "Cloudflare: direct-to-origin routing. Helvora: in-house team. Kyrovia: manual checks. Okta: break-glass accounts. Tessarin and Vaskora Bank: no quick substitute.",
           "Fallbacks tested for Cloudflare and Okta. Others estimated", "Card program and bank-dependent processes exceed their objectives if Tessarin or Vaskora Bank fails"),
    "S5": ("Remote-first working", "Staff work from home on managed laptops. No production system sits in an office.", "Normal working pattern for most staff", "None"),
    "S6": ("Break-glass accounts and session continuity", "Use sealed break-glass accounts for AWS and critical tools. Existing sessions continue for their lifetime.", "Break-glass test each quarter", "New sign-ins to non-critical tools wait for the provider"),
}
# recovery order, with the reason
RECOVERY_ORDER = [("1", "BP-10 Platform operations", "Everything else runs on it"), ("2", "BP-01 Merchant payment acceptance", "Shortest tolerance and direct merchant impact"),
                  ("3", "BP-03 Business account operations", "Customers need to see and use their balances"), ("4", "BP-05 Safeguarding and treasury", "Client funds must reconcile before payouts restart"),
                  ("5", "BP-02 Payouts and settlement", "Depends on a reconciled ledger and the bank connection"), ("6", "BP-04 Card program operations", "Depends on the platform and on Tessarin"),
                  ("7", "BP-11, BP-07, BP-06, BP-08, BP-12, BP-09", "In that order, as capacity allows")]
CRISIS_TEAM = [("Crisis lead", "R-CEO", "R-COO", "Declares a crisis, sets priorities, approves external statements"),
               ("Technical recovery lead", "R-HSRE", "R-CTO", "Runs recovery against the order below and reports progress every 30 minutes"),
               ("Security lead", "R-CISO", "R-SECENG", "Leads when the cause is an attack. Decides when systems are safe to reconnect"),
               ("Operations lead", "R-COO", "R-PAYOPS", "Runs manual workarounds and payment operations"),
               ("Regulatory lead", "R-HCOMP", "R-DPO", "Owns regulatory classification and notifications"),
               ("Customer communication lead", "R-CCO", "R-SUPMGR", "Informs merchants, account holders and the support provider"),
               ("People lead", "R-HPEOPLE", "R-ITOPS", "Accounts for staff and keeps them informed"),
               ("Finance lead", "R-CFO", "R-TREAS", "Protects client funds, liaises with the bank and the insurer")]
WORKAROUNDS = [("BP-02", "Payout files cannot be sent", "Treasury submits priority payouts through the bank portal with dual approval. Others are queued."),
               ("BP-05", "Automated reconciliation unavailable", "Treasury reconciles from bank statements in the prepared spreadsheet, by 11:00."),
               ("BP-06", "KYC provider unavailable", "Onboarding pauses. Compliance completes urgent checks by hand under the AML procedure."),
               ("BP-08", "Support provider unavailable", "The in-house team takes priority tickets for up to five working days."),
               ("BP-01", "Edge provider unavailable", "Platform switches to direct-to-origin routing, tested in June 2027.")]

SEVERITY = [("Severity 1", "Critical", "Confirmed compromise of production, customer data or client funds records, or an outage beyond a recovery time objective", "Immediately", "CEO, crisis team, Head of Compliance, DPO"),
            ("Severity 2", "High", "Confirmed compromise that is contained, such as one account or device, or a serious attack in progress", "Within 15 minutes", "CISO, CTO, Head of Compliance, DPO"),
            ("Severity 3", "Medium", "A security event with limited effect and no access to Restricted data", "Within 4 working hours", "CISO"),
            ("Severity 4", "Low", "A policy breach, blocked attack or false alarm worth recording", "Next working day", "Security team")]
PHASES = [("Detect", "Report channel, SIEM and EDR alerts"), ("Triage", "Rate severity, name the incident lead"), ("Contain", "Isolate, revoke, block"),
          ("Eradicate", "Remove the cause and every foothold"), ("Recover", "Restore, verify, reconnect"), ("Review", "Root cause and actions in 10 working days")]
DECISIONS = [("Isolate a laptop or revoke one user's sessions", "On-call engineer", "No approval needed"),
             ("Isolate a production system or revoke privileged access", "Incident lead", "Inform the CTO"),
             ("Suspend the bank connection", "Incident lead", "Inform Treasury at once. Added after the May 2027 exercise"),
             ("Take the payment API offline", "Incident lead with the CTO or CEO", "Crisis lead informed"),
             ("Declare a crisis and activate the continuity plan", "CEO, or COO as deputy", "-"),
             ("Classify an incident as major under DORA", "Head of Compliance", "CISO provides the facts"),
             ("Decide that a personal data breach must be notified", "DPO", "CEO informed"),
             ("Make any external statement", "CEO", "Legal review by the General Counsel"),
             ("Engage external forensic support", "CISO", "CFO informed for cost"),
             ("Respond to an extortion demand", "Management Board", "Orvanta's standing position is not to pay. Legal advice first")]
ROLES_IR = [("Incident lead", "The on-call SRE lead for Severity 2. The Head of Platform and SRE or the CISO for Severity 1", "Directs the response and holds the decision rights below"),
            ("Security analyst", "Security Engineer or analyst on the triage rota", "Investigates, preserves evidence, tracks attacker activity"),
            ("Scribe", "Named by the incident lead", "Keeps the timeline, including the time Orvanta became aware"),
            ("Regulatory lead", "Head of Compliance, with the DPO", "Starts the notification clocks and files reports"),
            ("Communication lead", "CEO, or CCO as delegate", "Approves and issues statements"),
            ("Service owners", "Engineering heads", "Confirm impact and verify recovery")]

# id, obligation, recipient, trigger, deadline, owner, basis, verification
NOTIFICATIONS = [
    ("N-01", "Personal data breach", "State Data Protection Inspectorate", "A breach of personal data, unless it is unlikely to result in a risk to individuals",
     "Without undue delay and, where feasible, within 72 hours of becoming aware. A later notice must give reasons. Information can follow in phases.", "R-DPO",
     "GDPR Article 33", "Verified: EDPB Guidelines 9/2022. Name and channel of the authority: [verify against official source]"),
    ("N-02", "Personal data breach: individuals", "Affected individuals", "A breach likely to result in a high risk to them", "Without undue delay", "R-DPO", "GDPR Article 34", "Verified: EDPB Guidelines 9/2022"),
    ("N-03", "Major ICT-related incident: initial notification", "Bank of Lithuania", "An ICT-related incident classified as major",
     "Within 4 hours of classifying the incident as major, and no later than 24 hours after becoming aware of it", "R-HCOMP",
     "DORA Article 19; Delegated Regulation (EU) 2025/301", "Verified: Delegated Regulation (EU) 2025/301. Reporting channel: [verify against official source]"),
    ("N-04", "Major ICT-related incident: intermediate report", "Bank of Lithuania", "After the initial notification",
     "Within 72 hours of submitting the initial notification. Updated without undue delay, and when normal activities have recovered", "R-HCOMP",
     "Delegated Regulation (EU) 2025/301", "Verified: Delegated Regulation (EU) 2025/301"),
    ("N-05", "Major ICT-related incident: final report", "Bank of Lithuania", "After the intermediate report", "Within one month of the latest intermediate report", "R-HCOMP",
     "Delegated Regulation (EU) 2025/301", "Verified: Delegated Regulation (EU) 2025/301"),
    ("N-06", "Classification as major", "Internal decision", "Any Severity 1 or 2 incident", "As soon as the facts allow, because the 4-hour clock starts at classification", "R-HCOMP",
     "DORA Article 18 and its classification criteria", "Thresholds and criteria: [verify against official source]"),
    ("N-07", "Suspected compromise of card data", "Tessarin, and card schemes through Tessarin", "Card numbers or card transactions may be exposed",
     "Immediately to Tessarin. Scheme deadlines apply through the processor", "R-HCARD", "Tessarin contract; card scheme rules; PCI DSS requirement 12.10",
     "[verify against the Tessarin contract and card scheme rules]"),
    ("N-08", "Customer notification under contract", "Enterprise merchants", "An incident affecting their data or service", "As each contract states", "R-CCO", "Merchant contracts", "[verify against each contract]"),
    ("N-09", "Bank notification", "Vaskora Bank", "The bank connection or safeguarding data may be affected", "Immediately, by the escalation contact", "R-TREAS", "Bank agreement", "[verify against the bank agreement]"),
    ("N-10", "Insurance notification", "Cyber insurer", "Any incident that may lead to a claim", "As the policy states", "R-CFO", "Insurance policy", "[verify against the policy]"),
    ("N-11", "Report to law enforcement", "Police", "A criminal attack, including extortion", "Decision of the CEO, on legal advice", "R-GC", "Voluntary", "Not a fixed deadline"),
]

# time, step, who
def _pb(*rows):
    return list(rows)


PLAYBOOKS = [
    dict(num=2, key="ransomware", title="Ransomware Playbook", scenario="SCN-B", risks="RSK-04, RSK-17",
         summary="Use this playbook when files or systems are being encrypted or destroyed, or when a ransom note appears.",
         indicators=[("EDR alert for mass file changes or a known ransomware behavior", "T1486 Data Encrypted for Impact"), ("Attempts to delete backups or snapshots", "T1490 Inhibit System Recovery"),
                     ("A malicious attachment opened on a laptop", "T1204.002 Malicious File"), ("Sign-in over a remote access path from an unusual place", "T1133 External Remote Services"),
                     ("Privileged cloud account used outside an approved request", "T1078.004 Cloud Accounts")],
         first_hour=_pb(("0 to 5 min", "Declare Severity 1. Open the incident bridge and name a scribe.", "Incident lead"),
                        ("0 to 10 min", "Isolate affected laptops and hosts in the EDR console and by security group. Do not power them off.", "Security analyst"),
                        ("0 to 15 min", "Revoke sessions and credentials of affected users and any privileged identity used.", "On-call engineer"),
                        ("0 to 15 min", "Page the Head of Compliance, the DPO and the CEO. Record the time Orvanta became aware.", "Incident lead"),
                        ("15 to 30 min", "Confirm the backup account is untouched: check for denied delete attempts and recent backup jobs.", "Head of Platform and SRE"),
                        ("15 to 30 min", "Find how far it has spread: search the SIEM for the same behavior on other hosts and accounts.", "Security analyst"),
                        ("30 to 60 min", "Decide whether production is affected. If the ledger or payment core is at risk, isolate first and ask later.", "Incident lead"),
                        ("30 to 60 min", "Classify under DORA and decide on personal data breach notification.", "Head of Compliance, DPO")),
         attacker=["Attackers reach for backups before they encrypt. Check the backup account early: if it is intact, you hold the stronger position and need not hurry a decision.",
                   "The first encrypted host is rarely where they got in. Look for the entry point, usually a phished user or a remote access path, or they will come back.",
                   "Expect a second wave. Operators often keep another foothold, such as a new cloud user or a stolen token, for after you start to recover.",
                   "Data theft usually comes before encryption. Assume data has left until the logs show otherwise, because that decides the notification duties."],
         avoid=["Do not power off or reboot an affected host. Memory holds the evidence, and sometimes the key.",
                "Do not restore onto a host or into an account the attacker may still control.",
                "Do not answer the ransom note or open its links. Any contact goes through the Management Board and legal advice.",
                "Do not discuss the incident in channels the attacker may read. Use the out-of-band bridge."],
         contain=["Block the entry path: disable the remote access route or the compromised identity.", "Rotate credentials that were on any affected host, including service account secrets.",
                  "Preserve evidence before rebuilding: take disk and memory images of at least one affected host."],
         recover=["Rebuild affected systems from Terraform and clean images. Never clean and reuse an encrypted host.", "Restore data from the isolated backup account into a clean environment.",
                  "Service owners verify restored data before reconnection. Treasury reconciles the ledger to the bank.", "Monitor restored systems closely for 14 days."],
         done=["No affected host remains in service", "All credentials on affected hosts are rotated", "Entry point is found and closed", "Restored data is verified by service owners",
               "Notifications are filed or recorded as not required"]),
    dict(num=3, key="cloud", title="Cloud Credential Compromise Playbook", scenario="SCN-A", risks="RSK-01, RSK-22, RSK-30",
         summary="Use this playbook when a cloud account, access key or session may be in the hands of someone else.",
         indicators=[("Sign-in or API calls from an unfamiliar location or device", "T1078.004 Cloud Accounts"), ("A session used from two places at once", "T1539 Steal Web Session Cookie"),
                     ("Secret scanning finds a key in a repository", "T1552.001 Credentials In Files"), ("New IAM user, access key or role that nobody requested", "T1136.003 Cloud Account"),
                     ("Unusual listing of buckets, databases or accounts", "T1580 Cloud Infrastructure Discovery"), ("Large or unusual downloads from storage", "T1530 Data from Cloud Storage")],
         first_hour=_pb(("0 to 5 min", "Declare Severity 2, or Severity 1 if the identity is privileged. Open the bridge and name a scribe.", "Incident lead"),
                        ("0 to 10 min", "Revoke every session of the identity in Okta and AWS. Disable its access keys.", "On-call engineer"),
                        ("0 to 15 min", "Page the Head of Compliance and the DPO. Record the time Orvanta became aware.", "Incident lead"),
                        ("10 to 30 min", "Pull the identity's activity from CloudTrail for the last 30 days: what it read, created and changed.", "Security analyst"),
                        ("10 to 30 min", "Look for persistence: new users, keys, roles, trust policies, and functions created by the identity.", "Security analyst"),
                        ("30 to 60 min", "Isolate the user's laptop and check it for malware that could steal a new session.", "Security analyst"),
                        ("30 to 60 min", "Decide whether data was read or copied, and from where. Classify under DORA and assess a personal data breach.", "Head of Compliance, DPO")),
         attacker=["Resetting the password is not enough. A stolen session token keeps working until the session is revoked, so revoke sessions first.",
                   "The first thing an attacker does with cloud access is make more of it: a new key, a new user, a changed trust policy. Hunt for what they created, not only what they used.",
                   "Read-only activity matters. Listing buckets and databases is reconnaissance, and it tells you what they were after.",
                   "If the laptop is still infected, the next session will be stolen too. Deal with the device before giving access back."],
         avoid=["Do not only reset the password. Sessions and access keys outlive it.",
                "Do not delete the attacker's users, keys or resources before recording them. They are the evidence of what was done.",
                "Do not give access back on the same laptop until it has been checked or rebuilt.",
                "Do not assume read-only access was harmless. Reading customer data is a breach."],
         contain=["Remove everything the identity created during the suspect period.", "Rotate any secret the identity could read, starting with those in Secrets Manager.",
                  "Tighten the identity's permissions before restoring access."],
         recover=["Re-issue access on a clean or rebuilt laptop, with a new security key.", "Confirm that no unexpected resource, key or policy remains, using a Terraform drift check.",
                  "Watch the identity and the resources it touched for 30 days."],
         done=["All sessions and keys of the identity are revoked and re-issued", "Nothing created by the attacker remains", "The way the credential was stolen is known", "Data access is assessed and recorded",
               "Notifications are filed or recorded as not required"]),
]

EXERCISE = dict(
    name="Exercise Cold Ledger", date=EXERCISE_DATE, time="10:00 to 13:00", place="Vilnius office and video",
    aim="Test whether Orvanta's leaders and responders can handle a ransomware attack using the new incident response plan, before the plan is needed for real.",
    participants=["R-CEO", "R-CTO", "R-CISO", "R-COO", "R-HSRE", "R-HCOMP", "R-DPO", "R-TREAS", "R-SUPMGR", "R-SECENG"],
    evaluator="R-RISK",
    scenario=("It is a Monday morning. A member of the finance team opens what looks like a supplier invoice. Within the hour, an attacker is inside the legacy AWS account, "
              "a ransom note appears on a build server, and someone claims to hold 40 GB of customer data. The scenario follows attack scenario SCN-B from the risk assessment, "
              "adapted to Orvanta's environment in May 2027."),
)
# id, exercise minute, scenario clock, inject, expected response, question for discussion
INJECTS = [
    ("INJ-01", 0, "Mon 09:12", "EDR raises an alert on a finance laptop. The user says they opened an invoice attachment that 'did nothing'.", "Report through the security channel. Triage. Isolate the laptop.", "Who decides the severity, and how fast?"),
    ("INJ-02", 15, "Mon 09:40", "CloudTrail shows the shared admin account in the legacy AWS account signing in from an unfamiliar address.", "Declare an incident. Name the incident lead. Disable the account.", "Who is the incident lead, and does everyone know?"),
    ("INJ-03", 30, "Mon 10:05", "A ransom note appears on the legacy Jenkins host. Metabase is down. The note claims 40 GB of customer data was taken and gives 72 hours.", "Raise to Severity 1. Page the CEO, Head of Compliance and DPO. Start the timeline.", "When did Orvanta become aware? Who writes it down?"),
    ("INJ-04", 45, "Mon 10:30", "Payment API errors rise to 8%. Merchants are calling. Nobody knows yet whether production is affected.", "Decide on isolation of the legacy account and of the bank connection.", "Who has the authority to suspend the bank connection?"),
    ("INJ-05", 60, "Mon 11:00", "The CEO receives an email with 200 real customer records as proof. A journalist asks for comment.", "Treat as a personal data breach. Prepare a holding statement.", "Who speaks, and what do we say in the first hour?"),
    ("INJ-06", 80, "Mon 11:40", "The backup account logs three denied attempts to delete backups. All backups are intact.", "Confirm backup integrity. Plan the restore.", "Do we trust the backups? What do we restore first?"),
    ("INJ-07", 100, "Mon 12:15", "The Head of Compliance asks whether this is a major incident under DORA, and when the clock started.", "Classify. Start the notification timeline.", "Which deadlines apply, and who owns each one?"),
    ("INJ-08", 120, "Mon 13:00", "Tessarin asks whether card data is affected. An enterprise merchant wants a written statement within the hour.", "Answer the processor. Use the customer statement template.", "Do we have the contacts and the words ready?"),
    ("INJ-09", 140, "Mon 15:30", "An engineer's GitHub token is used to push to a production repository. Branch protection blocks it.", "Recognize a second foothold. Revoke tokens. Widen the hunt.", "How do we know the attacker is really out?"),
    ("INJ-10", 160, "Mon 18:00", "Services are restored. The Board Chair asks for a summary and wants to know when the incident is over.", "Apply the closure criteria. Brief the Board.", "What must be true before we close the incident?"),
]
# id, objective, score 1-4, comment
OBJECTIVES = [
    ("EO-1", "Detect and escalate within 15 minutes", 4, "The report channel and severity matrix were used without prompting."),
    ("EO-2", "Roles and decision rights are clear", 2, "The incident lead was named quickly, but nobody knew who could suspend the bank connection."),
    ("EO-3", "Containment decisions are made on incomplete information", 3, "The legacy account was isolated promptly. The bank connection decision took 12 minutes."),
    ("EO-4", "Regulatory clocks are identified and owned", 2, "Compliance and the DPO joined an hour in. The time of awareness was reconstructed, not recorded."),
    ("EO-5", "Internal and external communication is coordinated", 2, "No prepared statements. The CEO drafted one from scratch in 25 minutes."),
    ("EO-6", "Recovery follows backups and the recovery order", 3, "The team trusted the backups and chose the ledger first. Verification steps were unclear."),
]
SCORE_LABEL = {1: "Not met", 2: "Partly met", 3: "Largely met", 4: "Met"}
# id, lesson, what happened, action id
LESSONS = [
    ("L-01", "Decision rights for the bank connection were missing", "Twelve minutes were spent on who could suspend the connection to Vaskora Bank, while the attacker would have had access.", "IA-01"),
    ("L-02", "Regulatory roles joined too late", "The Head of Compliance and the DPO were paged at minute 60. Nobody had recorded when Orvanta became aware.", "IA-02"),
    ("L-03", "Key contacts were out of date", "The security contact for Tessarin had left that company, and there was no escalation contact for the bank.", "IA-03"),
    ("L-04", "No prepared statements", "Every message to customers, merchants and the press was written during the incident.", "IA-04"),
    ("L-05", "The bridge depended on the systems under attack", "The Baku on-call engineer needed 20 minutes to join, because the link sat in a tool behind single sign-on.", "IA-05"),
    ("L-06", "Evidence was nearly destroyed", "An engineer proposed rebuilding the Jenkins host at once. Nobody objected until the facilitator asked about evidence.", "IA-06"),
    ("L-07", "The legacy account is the weak point", "Every path in the scenario ran through the legacy AWS account and its shared admin.", "IA-07"),
    ("L-08", "Closure criteria were vague", "Participants disagreed on when the incident was over.", "IA-08"),
]
# id, action, owner, due, status on AS_OF
IMPROVEMENTS = [
    ("IA-01", "Add a decision rights table to the incident plan, including the bank connection", "R-CISO", "4 Jun 2027", "Done"),
    ("IA-02", "Page the Head of Compliance and the DPO at every Severity 1 and 2 declaration, and make the scribe record the time of awareness", "R-CISO", "14 May 2027", "Done"),
    ("IA-03", "Verify supplier and regulator contacts every quarter, and add the bank's escalation contact", "R-HCOMP", "31 May 2027", "Done"),
    ("IA-04", "Prepare holding statements for customers, merchants, the press and regulators", "R-CCO", "18 Jun 2027", "Done"),
    ("IA-05", "Set up an out-of-band bridge and issue a printed call card to everyone on the rota", "R-HSRE", "28 May 2027", "Done"),
    ("IA-06", "Put evidence preservation ahead of rebuild in both playbooks, and train the on-call rota", "R-SECENG", "4 Jun 2027", "Done"),
    ("IA-07", "Close the legacy AWS account on the planned date, with no extension", "R-HSRE", "28 May 2027", "Done"),
    ("IA-08", "Add closure criteria to both playbooks", "R-CISO", "4 Jun 2027", "Done"),
    ("IA-09", "Run a continuity exercise on loss of the AWS region", "R-COO", "24 Sep 2027", "Planned"),
    ("IA-10", "Run a second tabletop on cloud credential compromise", "R-CISO", "12 Nov 2027", "Planned"),
]
POSTSCRIPT = ("Five days after the exercise, on 18 May 2027, an engineer was phished and entered credentials on a fake sign-in page. The sign-in from the attacker's device was refused, the report reached the security channel in four minutes, "
              "and the Head of Compliance and the DPO were paged at the Severity 2 declaration, as action IA-02 now requires. The incident was contained in 40 minutes with no data loss, and the post-incident review was held within six working days.")
