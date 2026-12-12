"""Project 8 data: the Orvanta Unified Control Framework.

Common controls are written once here and mapped to six frameworks. Status, owner,
policy requirements and evidence are not typed in: they are derived from the
Statement of Applicability (Project 4), so this project cannot drift from it.

Run this module to export the two CSV files that tools/ucf_coverage.py reads.
All descriptions are our own wording. Framework entries are identifiers and short
topic labels only.
"""
import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
PROJECT = ROOT / "08-unified-control-framework"
DATA = PROJECT / "data"
SOA_FILE = ROOT / "04-statement-of-applicability" / "data" / "statement_of_applicability.json"
MASTER = json.loads((ROOT / "00-company-profile" / "data" / "orvanta_master.json").read_text(encoding="utf-8"))

DOC_DATE = "21 May 2027"
STATUS_DATE = "30 April 2027"          # Statement of Applicability v1.1
ROLE = {r["id"]: r for r in MASTER["roles"]}
NAME_TO_ROLE = {r["name"]: r["id"] for r in MASTER["roles"]}

FRAMEWORKS = [
    # key, short name, full name, unit of mapping, verification of the identifier list
    ("ISO", "ISO/IEC 27001", "ISO/IEC 27001:2022 Annex A", "Control",
     "Control numbers and short names as used in the Statement of Applicability (Project 4)."),
    ("NIST", "NIST CSF 2.0", "NIST Cybersecurity Framework 2.0", "Category",
     "Verified: 22 category identifiers and names read from NIST CSWP 29, the official publication."),
    ("SOC2", "SOC 2", "SOC 2 Trust Services Criteria: security, availability and confidentiality", "Criterion",
     "Series names and the total of 33 common criteria checked against secondary sources. Numbering inside each series: [verify against official source]."),
    ("GDPR", "GDPR Art. 32", "GDPR Article 32, security of processing", "Element",
     "Structure of the article checked against a published copy of the regulation. EUR-Lex could not be reached: [verify against official source]."),
    ("DORA", "DORA", "DORA, Regulation (EU) 2022/2554", "Article",
     "Article numbers and titles checked against a secondary source. EUR-Lex could not be reached: [verify against official source]."),
    ("PCI", "PCI DSS v4.0.1", "PCI DSS v4.0.1", "Requirement section",
     "The 63 two-level sections checked against a secondary source. Scope split with the card processor is a working assumption: [verify against official source]."),
]
FW_KEYS = [f[0] for f in FRAMEWORKS]

# ---------------------------------------------------------------------------
# Framework catalogs: (framework, id, group, topic in our own words, scope, note)
# scope: In scope | Not applicable | Processor | To confirm
# ---------------------------------------------------------------------------
NIST = [
    ("GV.OC", "Govern", "Organizational Context"), ("GV.RM", "Govern", "Risk Management Strategy"),
    ("GV.RR", "Govern", "Roles, Responsibilities, and Authorities"), ("GV.PO", "Govern", "Policy"),
    ("GV.OV", "Govern", "Oversight"), ("GV.SC", "Govern", "Cybersecurity Supply Chain Risk Management"),
    ("ID.AM", "Identify", "Asset Management"), ("ID.RA", "Identify", "Risk Assessment"), ("ID.IM", "Identify", "Improvement"),
    ("PR.AA", "Protect", "Identity Management, Authentication, and Access Control"), ("PR.AT", "Protect", "Awareness and Training"),
    ("PR.DS", "Protect", "Data Security"), ("PR.PS", "Protect", "Platform Security"), ("PR.IR", "Protect", "Technology Infrastructure Resilience"),
    ("DE.CM", "Detect", "Continuous Monitoring"), ("DE.AE", "Detect", "Adverse Event Analysis"),
    ("RS.MA", "Respond", "Incident Management"), ("RS.AN", "Respond", "Incident Analysis"),
    ("RS.CO", "Respond", "Incident Response Reporting and Communication"), ("RS.MI", "Respond", "Incident Mitigation"),
    ("RC.RP", "Recover", "Incident Recovery Plan Execution"), ("RC.CO", "Recover", "Incident Recovery Communication"),
]

SOC2_SERIES = [("CC1", "Control environment", 5), ("CC2", "Communication and information", 3), ("CC3", "Risk assessment", 4),
               ("CC4", "Monitoring activities", 2), ("CC5", "Control activities", 3), ("CC6", "Logical and physical access", 8),
               ("CC7", "System operations", 5), ("CC8", "Change management", 1), ("CC9", "Risk mitigation", 2),
               ("A1", "Availability", 3), ("C1", "Confidentiality", 2)]
SOC2_TOPIC = {
    "CC1.1": "Integrity and ethical values", "CC1.2": "Board oversight", "CC1.3": "Structure and reporting lines", "CC1.4": "Competent people",
    "CC1.5": "Accountability", "CC2.1": "Quality information", "CC2.2": "Internal communication", "CC2.3": "External communication",
    "CC3.1": "Clear objectives", "CC3.2": "Risk identification and analysis", "CC3.3": "Fraud risk", "CC3.4": "Assessing change",
    "CC4.1": "Ongoing and separate evaluations", "CC4.2": "Reporting deficiencies", "CC5.1": "Selecting control activities",
    "CC5.2": "Technology general controls", "CC5.3": "Policies and procedures", "CC6.1": "Logical access security",
    "CC6.2": "Registering and removing users", "CC6.3": "Role-based access and least privilege", "CC6.4": "Physical access",
    "CC6.5": "Disposal of assets and data", "CC6.6": "Protection against outside threats", "CC6.7": "Data in transit and on devices",
    "CC6.8": "Malicious software", "CC7.1": "Detecting vulnerabilities and configuration drift", "CC7.2": "Monitoring for anomalies",
    "CC7.3": "Evaluating security events", "CC7.4": "Responding to incidents", "CC7.5": "Recovering from incidents",
    "CC8.1": "Managing change", "CC9.1": "Mitigating business disruption", "CC9.2": "Vendor and partner risk",
    "A1.1": "Capacity", "A1.2": "Backup, recovery and environmental protection", "A1.3": "Recovery testing",
    "C1.1": "Protecting confidential information", "C1.2": "Disposing of confidential information",
}

GDPR = [("32(1)(a)", "Pseudonymization and encryption"), ("32(1)(b)", "Ongoing confidentiality, integrity, availability and resilience"),
        ("32(1)(c)", "Timely restoration after an incident"), ("32(1)(d)", "Regular testing and evaluation of the measures"),
        ("32(2)", "Risk considered when setting the level of security"), ("32(4)", "People act only on the controller's instructions")]

DORA = [
    ("Art. 5", "ICT risk management", "Governance and organisation", "In scope", ""),
    ("Art. 6", "ICT risk management", "ICT risk management framework", "In scope", ""),
    ("Art. 7", "ICT risk management", "ICT systems, protocols and tools", "In scope", ""),
    ("Art. 8", "ICT risk management", "Identification", "In scope", ""),
    ("Art. 9", "ICT risk management", "Protection and prevention", "In scope", ""),
    ("Art. 10", "ICT risk management", "Detection", "In scope", ""),
    ("Art. 11", "ICT risk management", "Response and recovery", "In scope", ""),
    ("Art. 12", "ICT risk management", "Backup, restoration and recovery", "In scope", ""),
    ("Art. 13", "ICT risk management", "Learning and evolving", "In scope", ""),
    ("Art. 14", "ICT risk management", "Communication", "In scope", ""),
    ("Art. 15", "ICT risk management", "Further harmonisation (technical standards)", "Not applicable", "A mandate for technical standards, not a duty on Orvanta. The standards themselves still need mapping."),
    ("Art. 16", "ICT risk management", "Simplified ICT risk management framework", "To confirm", "Applies only to certain small entities. Legal confirmation needed that Orvanta is outside it."),
    ("Art. 17", "Incident management", "ICT-related incident management process", "In scope", ""),
    ("Art. 18", "Incident management", "Classification of incidents and cyber threats", "In scope", ""),
    ("Art. 19", "Incident management", "Reporting of major incidents", "In scope", ""),
    ("Art. 20", "Incident management", "Harmonisation of reporting content and templates", "Not applicable", "A mandate for technical standards."),
    ("Art. 21", "Incident management", "Centralisation of incident reporting", "Not applicable", "Addressed to the supervisory authorities."),
    ("Art. 22", "Incident management", "Supervisory feedback", "Not applicable", "Addressed to the supervisory authorities."),
    ("Art. 23", "Incident management", "Payment-related operational or security incidents", "To confirm", "Relevant to payment institutions. Scope and effect need legal confirmation."),
    ("Art. 24", "Resilience testing", "General requirements for resilience testing", "In scope", ""),
    ("Art. 25", "Resilience testing", "Testing of ICT tools and systems", "In scope", ""),
    ("Art. 26", "Resilience testing", "Advanced testing based on TLPT", "To confirm", "Applies only if the authority identifies Orvanta for threat-led testing."),
    ("Art. 27", "Resilience testing", "Requirements for TLPT testers", "To confirm", "Follows Art. 26."),
    ("Art. 28", "ICT third-party risk", "General principles", "In scope", ""),
    ("Art. 29", "ICT third-party risk", "Assessment of ICT concentration risk", "In scope", ""),
    ("Art. 30", "ICT third-party risk", "Key contractual provisions", "In scope", ""),
    ("Art. 45", "Information sharing", "Information-sharing arrangements", "In scope", "Voluntary. Orvanta joined a sharing group in March 2027."),
]

PCI_GROUP = {1: "Network security controls", 2: "Secure configurations", 3: "Stored account data", 4: "Transmission encryption", 5: "Malware protection",
             6: "Secure systems and software", 7: "Access by business need", 8: "Identification and authentication", 9: "Physical access",
             10: "Logging and monitoring", 11: "Security testing", 12: "Policies and programs"}
PCI = {
    "1.1": "Network security processes", "1.2": "Configuring network security controls", "1.3": "Restricting access to the card environment",
    "1.4": "Trusted and untrusted network boundaries", "1.5": "Devices that connect to both", "2.1": "Secure configuration processes",
    "2.2": "Secure configuration of components", "2.3": "Wireless environments", "3.1": "Account data storage processes",
    "3.2": "Keeping stored account data to a minimum", "3.3": "Sensitive authentication data", "3.4": "Display and copying of card numbers",
    "3.5": "Protecting stored card numbers", "3.6": "Protecting cryptographic keys", "3.7": "Key lifecycle procedures",
    "4.1": "Transmission security processes", "4.2": "Protecting card numbers in transit", "5.1": "Anti-malware processes",
    "5.2": "Preventing and detecting malware", "5.3": "Anti-malware kept active and monitored", "5.4": "Anti-phishing measures",
    "6.1": "Secure development processes", "6.2": "Secure development of custom software", "6.3": "Identifying and fixing vulnerabilities",
    "6.4": "Protecting public-facing web applications", "6.5": "Managing change", "7.1": "Access control processes",
    "7.2": "Assigning access appropriately", "7.3": "Access control systems", "8.1": "Identification and authentication processes",
    "8.2": "Managing user identities", "8.3": "Strong authentication", "8.4": "Multi-factor authentication",
    "8.5": "Configuring multi-factor authentication", "8.6": "Application and system accounts", "9.1": "Physical security processes",
    "9.2": "Physical access controls", "9.3": "Access for staff and visitors", "9.4": "Media storage and handling",
    "9.5": "Point-of-interaction devices", "10.1": "Logging processes", "10.2": "Generating audit logs", "10.3": "Protecting audit logs",
    "10.4": "Reviewing audit logs", "10.5": "Retaining audit logs", "10.6": "Time synchronization", "10.7": "Detecting failures of security controls",
    "11.1": "Security testing processes", "11.2": "Wireless access point detection", "11.3": "Vulnerability scanning",
    "11.4": "Penetration and segmentation testing", "11.5": "Intrusion and file change detection", "11.6": "Payment page change detection",
    "12.1": "Information security policy", "12.2": "Acceptable use", "12.3": "Targeted risk analysis", "12.4": "Responsibility for compliance",
    "12.5": "Scope and inventory", "12.6": "Security awareness", "12.7": "Personnel screening", "12.8": "Managing service providers",
    "12.9": "Service provider acknowledgments", "12.10": "Incident response",
}
PCI_SCOPE = {
    "3.3": ("Processor", "Tessarin authorizes transactions and holds the vault. Orvanta must confirm it never receives this data."),
    "3.5": ("Processor", "Card numbers are stored in the Tessarin vault, not in Orvanta systems."),
    "3.6": ("Processor", "Keys for stored card data are held by Tessarin."),
    "3.7": ("Processor", "Key lifecycle for stored card data is run by Tessarin."),
    "9.5": ("Not applicable", "Orvanta has no point-of-interaction devices."),
    "2.3": ("To confirm", "Office wireless is expected to be outside the card environment. Confirm with the assessor."),
    "11.2": ("To confirm", "Follows the wireless scope decision."),
    "11.6": ("To confirm", "Depends on whether Orvanta serves any payment page that takes card data."),
    "3.1": ("In scope", "Shared with Tessarin. Orvanta's part is card data that reaches support tickets."),
    "3.2": ("In scope", "Shared with Tessarin. Orvanta's part is card data that reaches support tickets."),
    "3.4": ("In scope", "Shared with Tessarin. Card numbers have appeared in tickets and must be redacted."),
}


def catalog():
    """Every framework requirement the mapping is measured against."""
    soa = json.loads(SOA_FILE.read_text(encoding="utf-8"))["controls"]
    rows = []
    for c in soa:
        applicable = c["applicable"] == "Yes"
        rows.append(("ISO", c["id"], c["theme"], c["name"], "In scope" if applicable else "Not applicable", "" if applicable else "Excluded in the Statement of Applicability."))
    for cid, function, name in NIST:
        rows.append(("NIST", cid, function, name, "In scope", ""))
    for series, name, count in SOC2_SERIES:
        for i in range(1, count + 1):
            cid = f"{series}.{i}"
            rows.append(("SOC2", cid, f"{series} {name}", SOC2_TOPIC[cid], "In scope", ""))
    for cid, topic in GDPR:
        rows.append(("GDPR", cid, "Article 32", topic, "In scope", ""))
    for cid, group, title, scope, note in DORA:
        rows.append(("DORA", cid, group, title, scope, note))
    for cid, topic in PCI.items():
        scope, note = PCI_SCOPE.get(cid, ("In scope", ""))
        rows.append(("PCI", cid, f"{cid.split('.')[0]} {PCI_GROUP[int(cid.split('.')[0])]}", topic, scope, note))
    return rows


# ---------------------------------------------------------------------------
# Common controls
# id | name | description | ISO | NIST | SOC2 | GDPR | DORA | PCI | how it is tested | frequency
# ---------------------------------------------------------------------------
DOMAINS = [("GOV", "Governance and compliance"), ("RSK", "Risk management"), ("HRS", "People"), ("AST", "Assets and data"),
           ("IAM", "Identity and access"), ("CRY", "Cryptography"), ("END", "Endpoints"), ("NET", "Network and cloud platform"),
           ("SDL", "Secure development and change"), ("VUL", "Vulnerability and testing"), ("LOG", "Logging and monitoring"),
           ("INC", "Incident management"), ("BCM", "Continuity and backup"), ("TPR", "Third parties"), ("PHY", "Physical security")]

_RAW = """
GOV-01|Security policy set|A top-level policy and eleven topic policies are approved, published and reviewed every year.|5.1|GV.PO|CC5.3;CC2.2|||12.1|Inspect approvals, versions and review dates|Yearly
GOV-02|Roles and control ownership|Security roles are assigned in a RACI, and every control has a named owner.|5.2;5.4|GV.RR|CC1.3;CC1.5||Art. 5||Compare the owner list with the organization chart|Yearly
GOV-03|Management oversight|The Management Board reviews security performance each quarter and holds a formal management review each year.||GV.OV;GV.RR|CC1.2;CC4.2||Art. 5|12.4|Inspect minutes, decisions and action tracking|Quarterly
GOV-04|Objectives and measures|Ten security objectives are measured monthly on a KPI dashboard.||GV.OV;ID.IM|CC2.1;CC3.1|32(1)(d)|Art. 6||Recalculate two KPIs from source data|Quarterly
GOV-05|Segregation of duties|No person can both make and approve a production change, a payment release or a backup deletion.|5.3|PR.AA|CC5.1||Art. 9|6.5|Sample changes and releases for a second approver|Quarterly
GOV-06|Legal and regulatory register|Legal, regulatory and contractual security duties are listed with an owner and reviewed twice a year.|5.31|GV.OC|CC3.1||Art. 5||Inspect the register and its last review|Twice a year
GOV-07|Contact with authorities and peers|Contacts for regulators and authorities are kept current, and Orvanta takes part in a threat-sharing group.|5.5;5.6|GV.OC;RS.CO|CC2.3||Art. 45||Check contacts are current and membership active|Quarterly
GOV-08|Security in projects|Projects that change systems or data go through a security and privacy check before build.|5.8|GV.RM;ID.RA|CC3.4||Art. 8||Sample projects for a completed check|Twice a year
GOV-09|Documented operating procedures|Runbooks exist for security-relevant operations and are kept under version control.|5.37|GV.PO;PR.PS|CC5.3||Art. 9||Sample runbooks for owner, date and use|Yearly
GOV-10|Intellectual property and licensing|Software is licensed, and open-source licenses are checked in the build.|5.32|GV.OC|||||Inspect license scan results|Yearly
GOV-11|Records protection and retention|Records are kept for the period in the retention schedule and protected from loss and change.|5.33|PR.DS|C1.1|32(1)(b)||3.1|Sample records against the schedule|Yearly
GOV-12|Control testing program|Control owners test their controls to a calendar, and results go to the ISMS steering group.|5.36|ID.IM;GV.OV|CC4.1;CC4.2|32(1)(d)|Art. 6;Art. 13||Inspect the test calendar and results|Quarterly
GOV-13|Internal audit|An independent internal audit covers the whole ISMS over a three-year program.|5.35|ID.IM;GV.OV|CC4.1|32(1)(d)|Art. 6||Inspect the program, plan and report|Yearly
GOV-14|Threat intelligence|Threat information is collected, reviewed monthly and fed into risk assessment and detection rules.|5.7|ID.RA|CC3.2||Art. 13|6.3|Inspect review notes and resulting changes|Quarterly
GOV-15|Security training for the Management Board|Board members receive yearly training on ICT risk so that they can challenge what they approve.||PR.AT;GV.RR|CC1.4||Art. 5;Art. 13||Inspect attendance and content|Yearly
GOV-16|Card data scope and responsibility matrix|The card data environment is defined, and a matrix shows which duties sit with Orvanta and which with the processor.||ID.AM;GV.SC||||12.5;12.9|Inspect the scope document and matrix|Yearly
RSK-01|Risk assessment|Risks are assessed with one method and criteria, recorded in a register and reviewed at least yearly.||GV.RM;ID.RA|CC3.1;CC3.2|32(2)|Art. 6;Art. 8|12.3|Re-perform the scoring of five risks|Yearly
RSK-02|Risk treatment and acceptance|Each risk above appetite has a treatment plan or a time-limited acceptance signed by the CEO.||GV.RM;ID.RA|CC5.1;CC9.1|32(2)|Art. 6|12.3|Check plans, due dates and acceptance conditions|Quarterly
HRS-01|Screening|Candidates are screened before they start, in proportion to the role.|6.1|GV.RR|CC1.4|||12.7|Sample new joiners for completed checks|Twice a year
HRS-02|Employment terms and confidentiality|Contracts and confidentiality agreements set out security duties that continue after leaving.|6.2;6.6|GV.RR|CC1.1;C1.1|32(4)|||Sample contracts for the clauses|Yearly
HRS-03|Awareness and role-based training|All staff complete induction and yearly training; engineers and administrators get role-based modules.|6.3|PR.AT|CC1.4;CC2.2|32(4)|Art. 13|12.6;6.2|Reconcile completions with the staff list|Quarterly
HRS-04|Disciplinary process|Breaches of policy are handled through a defined and fair process.|6.4|GV.RR|CC1.5||||Inspect the procedure and any cases|Yearly
HRS-05|Leaver and mover process|Access is removed and equipment returned on the last working day; access is re-approved on a role change.|6.5;5.11|PR.AA;ID.AM|CC6.2;CC6.3||Art. 9|8.2|Sample leavers for removal time|Quarterly
HRS-06|Acceptable use|Staff acknowledge the rules for using systems, data and devices.|5.10|GV.PO;PR.AT|CC1.1;CC2.2|32(4)||12.2|Reconcile acknowledgments with the staff list|Yearly
HRS-07|Reporting of security events|Anyone can report a suspected incident through one channel, a phishing button or the on-call number.|6.8|RS.MA;PR.AT|CC2.2;CC7.3||Art. 17|12.10|Run a simulated report and time it|Twice a year
HRS-08|Remote working|Remote work is allowed only from managed devices through single sign-on.|6.7|PR.AA;PR.IR|CC6.7|32(1)(b)|Art. 9||Inspect device trust settings and exceptions|Quarterly
AST-01|Asset inventory and ownership|Systems, data sets and devices are recorded with an owner, classification and criticality.|5.9|ID.AM|CC6.1|32(2)|Art. 8||Reconcile the register with cloud and device sources|Quarterly
AST-02|Classification and labelling|Information is classified into four levels, and Restricted data is labelled where tools allow.|5.12;5.13|ID.AM;PR.DS|C1.1||Art. 8|9.4|Sample data sets for correct class and label|Twice a year
AST-03|Information transfer|Restricted data leaves Orvanta only through approved, encrypted channels under an agreement.|5.14|PR.DS|CC6.7|32(1)(b)|Art. 9|4.2|Sample transfers for channel and agreement|Twice a year
AST-04|Retention and deletion|Data is deleted at the end of its retention period, including in backups and with suppliers.|8.10|PR.DS;ID.AM|C1.2;CC6.5|32(1)(b)||3.2|Sample expired data for deletion evidence|Twice a year
AST-05|Masking and redaction|Card numbers and other sensitive values are masked on screen and redacted from tickets and logs.|8.11|PR.DS|C1.1|32(1)(a)|Art. 9|3.4|Search tickets and logs for card numbers|Monthly
AST-06|Test data protection|Production data is not used in test environments unless masked and approved.|8.33|PR.DS|C1.1|32(1)(a)||6.5|Inspect test data sets and approvals|Twice a year
AST-07|Data leakage prevention|Tools detect and block Restricted data leaving through email, cloud storage and removable media.|8.12|PR.DS;DE.CM|CC6.7|32(1)(b)|Art. 9||Test with sample data on each channel|Twice a year
AST-08|Media handling and disposal|Removable media is blocked by default, and devices are wiped with a record before reuse or disposal.|7.10;7.14|PR.DS;ID.AM|CC6.5;C1.2|32(1)(b)||9.4|Sample disposal records|Twice a year
AST-09|Personal data protection|Processing is recorded, transfers to Baku are assessed, and privacy checks are part of change.|5.34|GV.OC;PR.DS|C1.1|32(1)(b);32(2)|||Inspect the record of processing and assessments|Yearly
IAM-01|Access control policy and least privilege|Access is granted by role, on business need, with the least privilege that does the job.|5.15|PR.AA|CC6.1;CC6.3|32(1)(b);32(4)|Art. 9|7.1;7.2|Compare role definitions with granted access|Quarterly
IAM-02|Unique identities|Every person and service has its own identity. Shared accounts are not allowed.|5.16|PR.AA|CC6.1;CC6.2|32(1)(b)|Art. 9|8.1;8.2|List accounts and look for shared or orphaned ones|Monthly
IAM-03|Single sign-on and multi-factor authentication|Applications sit behind single sign-on with multi-factor authentication; administrators use security keys.|8.5|PR.AA|CC6.1;CC6.6|32(1)(b)|Art. 9|8.3;8.4;8.5|Report applications outside single sign-on|Monthly
IAM-04|Secrets and credential management|Passwords, keys and tokens are stored in approved vaults, rotated and never placed in code.|5.17|PR.AA;PR.DS|CC6.1|32(1)(b)|Art. 9|8.3;8.6|Run secret scanning and check rotation ages|Monthly
IAM-05|Access provisioning by request|Access is granted only through an approved request, and removed when no longer needed.|5.18|PR.AA|CC6.2;CC6.3|32(4)|Art. 9|7.2|Sample grants for an approved ticket|Quarterly
IAM-06|Periodic access review|System owners review who has access every quarter and remove what is not needed.|5.18|PR.AA|CC6.3;CC4.1|32(1)(d)|Art. 9|7.2|Inspect review records and removals|Quarterly
IAM-07|Just-in-time privileged access|Administrator rights are granted for a limited time on request and are logged.|8.2|PR.AA|CC6.1;CC6.3|32(1)(b)|Art. 9|7.2|Compare standing admin rights with the approved list|Monthly
IAM-08|Privileged utilities and break-glass|Powerful tools and emergency accounts are restricted, sealed and reviewed after every use.|8.18|PR.AA;PR.PS|CC6.1||Art. 9|7.3|Inspect break-glass use and its review|Quarterly
IAM-09|Access to source code|Repositories are private, access is by team, and protected branches need review.|8.4|PR.AA|CC6.1;CC8.1||Art. 9|7.2|Inspect repository permissions and branch rules|Quarterly
IAM-10|Access enforcement in systems|Applications and data stores enforce access by role, and deny by default.|8.3|PR.AA;PR.DS|CC6.1;C1.1|32(1)(b)|Art. 9|7.3|Test access with a role that should be denied|Twice a year
CRY-01|Encryption at rest|Databases, storage, backups and laptops are encrypted with approved algorithms.|8.24|PR.DS|CC6.1;C1.1|32(1)(a)|Art. 9||Scan cloud resources for unencrypted storage|Monthly
CRY-02|Encryption in transit|Data in transit is protected with current TLS, inside and outside the platform.|8.24|PR.DS|CC6.7|32(1)(a)|Art. 9|4.1;4.2|Scan endpoints for protocol and cipher|Quarterly
CRY-03|Key management|Keys have an owner and a rotation period, and are held in a managed key service.|8.24|PR.DS|CC6.1|32(1)(a)|Art. 9||Inspect the key inventory and rotation dates|Twice a year
END-01|Managed and hardened laptops|Laptops are enrolled in device management, encrypted, patched and locked automatically.|8.1|PR.PS;PR.DS|CC6.7;CC6.8|32(1)(a)|Art. 9|1.5|Reconcile enrolled devices with the asset register|Monthly
END-02|Malware protection|Endpoint detection and response runs on every laptop and server image and alerts the security team.|8.7|PR.PS;DE.CM|CC6.8|32(1)(b)|Art. 9;Art. 10|5.1;5.2;5.3|Report devices without an active agent|Monthly
END-03|Web and phishing protection|Malicious sites are blocked, and email is filtered for phishing and impersonation.|8.23|PR.PS|CC6.8||Art. 9|5.4|Inspect filter settings and simulation results|Quarterly
END-04|Clear desk and screen lock|Screens lock after a short idle time, and Restricted information is not left on desks.|7.7|PR.DS|CC6.1|32(1)(b)|||Inspect lock settings and walk the office|Twice a year
END-05|Protection of equipment off site|Devices used outside the office are encrypted, tracked and can be wiped remotely.|7.9|PR.DS;ID.AM|CC6.7||||Test a remote wipe on a spare device|Yearly
NET-01|Network security controls|Inbound and outbound traffic is denied by default and allowed by documented rules.|8.20|PR.IR|CC6.6|32(1)(b)|Art. 9|1.1;1.2;1.4|Review rules against the documented standard|Twice a year
NET-02|Network segregation|Production, non-production and corporate networks are separated, and sensitive services sit in private subnets.|8.22|PR.IR|CC6.6;CC6.1|32(1)(b)|Art. 9|1.3|Test that a blocked path stays blocked|Twice a year
NET-03|Protection of public services|Public endpoints sit behind an edge service with a web application firewall and volumetric attack protection.|8.21|PR.IR|CC6.6;A1.2||Art. 9|6.4|Inspect firewall rules and blocked-request reports|Quarterly
NET-04|Secure configuration baseline|Infrastructure is defined as code against a hardened baseline, and drift is detected.|8.9|PR.PS|CC7.1;CC8.1|32(1)(b)|Art. 9|2.1;2.2|Run a drift check and inspect exceptions|Monthly
NET-05|Cloud service security|Cloud accounts follow a standard: organization guardrails, no root use, and reviewed shared-responsibility duties.|5.23|GV.SC;PR.PS|CC9.2|32(1)(b)|Art. 9;Art. 28||Inspect guardrails and the responsibility review|Twice a year
NET-06|Capacity management|Capacity is monitored and scaled automatically, with alerts before limits are reached.|8.6|PR.IR|A1.1|32(1)(b)|Art. 7||Inspect capacity alerts and scaling events|Quarterly
NET-07|Redundancy across zones|Production runs across three availability zones with automatic failover.|8.14|PR.IR|A1.2|32(1)(b);32(1)(c)|Art. 7;Art. 11||Observe failover during maintenance|Twice a year
NET-08|Time synchronization|All systems take time from one trusted source, so that logs can be correlated.|8.17|PR.PS|CC7.2|||10.6|Inspect time settings on a sample of systems|Yearly
NET-09|Controlled software on production|Only software built by the pipeline or approved in the image runs in production.|8.19|PR.PS|CC6.8;CC8.1||Art. 9|6.5|Compare running images with approved builds|Quarterly
NET-10|Separation of environments|Development, test and production are separate accounts with separate access.|8.31|PR.IR;PR.PS|CC8.1|32(1)(b)|Art. 9|6.5|Inspect account boundaries and cross-account access|Twice a year
SDL-01|Secure development lifecycle|Security activities are defined for each stage from design to release, with gates in the pipeline.|8.25|PR.PS|CC8.1||Art. 9|6.1;6.2|Inspect pipeline gates and bypass records|Quarterly
SDL-02|Security requirements|Security and privacy requirements are written for new features that touch money or personal data.|8.26|PR.PS;ID.RA|CC8.1;CC3.4|32(1)(b)|||Sample features for recorded requirements|Twice a year
SDL-03|Secure architecture principles|Architecture standards set out secure defaults, and designs that depart from them are reviewed.|8.27|PR.PS;PR.IR|CC5.2;CC8.1||Art. 7||Sample design reviews|Twice a year
SDL-04|Secure coding and review|Code is reviewed by a second engineer and scanned for flaws and secrets before merge.|8.28|PR.PS|CC8.1|||6.2|Sample merges for review and scan results|Quarterly
SDL-05|Security testing before release|Automated security tests run in the pipeline, and high-risk changes get manual testing.|8.29|PR.PS;ID.RA|CC8.1;CC7.1|32(1)(d)|Art. 25|6.2|Inspect test results for sampled releases|Quarterly
SDL-06|Change management|Production changes are approved, tested, traceable to a ticket and can be rolled back.|8.32|PR.PS|CC8.1|32(1)(b)|Art. 9|6.5|Sample deployments for approval and ticket|Quarterly
SDL-07|Software supply chain|Dependencies are pinned and scanned, and a software bill of materials is produced for each release.|5.21|GV.SC;ID.RA|CC9.2|||6.3|Inspect dependency alerts and the bill of materials|Quarterly
SDL-08|Safe conduct of audits and tests|Audit and penetration tests are scoped and scheduled so that they do not harm production.|8.34|ID.IM|||Art. 24|11.4|Inspect scoping records for the last test|Yearly
VUL-01|Vulnerability scanning and remediation|Systems, images and code are scanned continuously, and findings are fixed inside set time limits.|8.8|ID.RA;PR.PS|CC7.1|32(1)(d)|Art. 25|6.3;11.3|Report findings past their time limit|Monthly
VUL-02|Penetration testing|An independent firm tests the platform every year and after major change.|8.8;8.34|ID.RA;ID.IM|CC4.1;CC7.1|32(1)(d)|Art. 24;Art. 25|11.1;11.4|Inspect the report and the closure of findings|Yearly
VUL-03|Patch management|Operating systems, images and laptops are patched to a schedule based on severity.|8.8|PR.PS|CC7.1|32(1)(b)|Art. 9|6.3|Report systems behind the patch schedule|Monthly
VUL-04|Resilience testing program|A yearly program sets out which resilience tests run on which systems, based on risk.||ID.IM;ID.RA|CC4.1|32(1)(d)|Art. 24;Art. 25|11.1|Inspect the program and completed tests|Yearly
LOG-01|Central audit logging|Security-relevant events from all accounts and key applications are sent to a central log account.|8.15|PR.PS;DE.CM|CC7.2|32(1)(b)|Art. 10|10.1;10.2|Reconcile log sources with the asset register|Quarterly
LOG-02|Log protection and retention|Logs cannot be changed or deleted by the teams they record, and are kept for twelve months.|8.15|PR.PS;PR.DS|CC7.2||Art. 10|10.3;10.5|Attempt a deletion with an operator role|Twice a year
LOG-03|Detection and alert triage|Detection rules mapped to attack techniques raise alerts that are triaged every working day.|8.16|DE.CM;DE.AE|CC7.2;CC7.3|32(1)(b)|Art. 10|10.4;10.7;11.5|Replay a test event and time the triage|Quarterly
LOG-04|Review of privileged activity|Administrator and break-glass activity is reviewed each month by someone who did not act.|8.16;8.2|DE.CM;PR.AA|CC7.2;CC4.1|32(1)(d)|Art. 10|10.4|Inspect monthly reviews and follow-up|Monthly
INC-01|Incident plan, roles and playbooks|An approved plan sets severity levels, roles and decision rights, with playbooks for the main attack scenarios.|5.24|RS.MA;GV.RR|CC7.3;CC7.4||Art. 17|12.10|Inspect the plan, playbooks and on-call rota|Yearly
INC-02|Event triage and severity|Events are assessed against a severity matrix, and Severity 1 and 2 are declared incidents.|5.25|DE.AE;RS.MA|CC7.3||Art. 17;Art. 18|12.10|Sample events for recorded severity|Quarterly
INC-03|Response and containment|Responders contain, eradicate and recover following the plan, and record a timeline.|5.26|RS.MA;RS.MI;RS.AN|CC7.4|32(1)(c)|Art. 11;Art. 17|12.10|Inspect incident records against the plan|Quarterly
INC-04|Evidence collection|Evidence is preserved before systems are rebuilt, with a record of who handled it.|5.28|RS.AN|CC7.4||Art. 17|12.10|Inspect evidence logs for sampled incidents|Yearly
INC-05|Post-incident review|Severity 1 and 2 incidents get a review within ten working days, and actions are tracked.|5.27|ID.IM;RS.AN|CC7.5|32(1)(d)|Art. 13;Art. 17|12.10|Inspect reviews and action closure|Quarterly
INC-06|Regulatory and customer notification|A matrix lists who must be told, by when and by whom, and the time of awareness is recorded.|5.5;5.26|RS.CO;RC.CO|CC2.3;CC7.4||Art. 14;Art. 19|12.10|Walk through the matrix for a test incident|Twice a year
INC-07|Incident exercises|The plan is exercised at least once a year, and lessons update the plan.|5.24|ID.IM;RS.MA|CC7.5|32(1)(d)|Art. 11|12.10|Inspect the exercise record and resulting changes|Yearly
BCM-01|Business impact analysis|Recovery objectives are set for every business process and compared with what recovery can deliver.|5.30|ID.RA;GV.OC|CC9.1;A1.2|32(1)(c)|Art. 11||Inspect the analysis and its yearly review|Yearly
BCM-02|Continuity plan and crisis team|A plan names the crisis team, the recovery order and the manual workarounds.|5.29;5.30|RC.RP;RC.CO|CC9.1;A1.2|32(1)(c)|Art. 11;Art. 14||Inspect the plan and call cards|Yearly
BCM-03|Isolated and immutable backup|Backups are taken to a schedule, copied to a separate account and cannot be deleted by production administrators.|8.13|PR.DS;RC.RP|A1.2|32(1)(c)|Art. 12||Inspect backup jobs and the deletion guard|Monthly
BCM-04|Restore testing|A full restore of critical databases is tested every quarter and timed against the objective.|8.13|RC.RP;ID.IM|A1.3|32(1)(c);32(1)(d)|Art. 12||Inspect restore records and timings|Quarterly
BCM-05|Continuity exercise|A continuity scenario is exercised every year, and results update the plan.|5.30|ID.IM;RC.RP|A1.3|32(1)(d)|Art. 11||Inspect the exercise report|Yearly
TPR-01|Supplier inventory and tiering|Suppliers are listed and tiered by the data they hold and how critical they are.|5.19|GV.SC|CC9.2||Art. 28|12.8|Reconcile the inventory with payments and sign-on|Twice a year
TPR-02|Due diligence before onboarding|Security is assessed before a supplier is engaged, in proportion to its tier.|5.19|GV.SC|CC9.2||Art. 28|12.8|Sample new suppliers for an assessment|Twice a year
TPR-03|Security terms in contracts|Contracts with suppliers carry security, audit, incident and exit terms from a checklist.|5.20|GV.SC|CC9.2;CC2.3||Art. 30|12.8;12.9|Sample contracts against the checklist|Yearly
TPR-04|Supplier monitoring and review|Critical suppliers are reviewed every year, and their incidents and assurance reports are tracked.|5.22|GV.SC|CC9.2;CC4.1|32(1)(d)|Art. 28|12.8|Inspect yearly reviews and open findings|Yearly
TPR-05|Register of ICT third-party arrangements|A register of contractual arrangements with ICT suppliers is kept current for the supervisor.|5.19|GV.SC;ID.AM|||Art. 28||Reconcile the register with the supplier inventory|Twice a year
TPR-06|Exit plans for critical suppliers|Each critical supplier has an exit plan that says how the service would be moved or replaced.|5.22|GV.SC|CC9.1||Art. 28||Inspect exit plans and their review dates|Yearly
TPR-07|ICT concentration risk assessment|Before a critical contract is signed, dependence on one supplier or group is assessed and recorded.||GV.SC;GV.RM|CC9.2||Art. 29||Inspect assessments for critical contracts|Yearly
PHY-01|Office perimeter and entry|Offices are locked, entry is by badge, and visitors are signed in and escorted.|7.1;7.2|PR.AA|CC6.4|32(1)(b)||9.1;9.2;9.3|Walk the office and inspect visitor logs|Twice a year
PHY-02|Securing rooms and monitoring|Rooms with network equipment are locked, and entrances are monitored.|7.3;7.4|PR.AA;DE.CM|CC6.4|||9.2|Walk the office and inspect camera coverage|Twice a year
PHY-03|Environmental protection and utilities|Production runs in the cloud provider's data centers, and its assurance reports are reviewed each year.|7.5;7.11|PR.IR|A1.2||||Inspect the yearly review of assurance reports|Yearly
PHY-04|Equipment siting, cabling and maintenance|Office equipment is placed, cabled and maintained so that it is not exposed to damage or tampering.|7.8;7.12;7.13|ID.AM|CC6.4||||Walk the office and inspect maintenance records|Yearly
"""

# Controls with no Annex A anchor: status, owner, evidence and source are stated here, with the basis.
NO_ANCHOR = {
    "GOV-03": ("Partially implemented", "R-CEO", "EV-30", "Clause 9.3", "Quarterly steering meetings run. The first formal management review is planned for August 2027."),
    "GOV-04": ("Implemented", "R-CISO", "EV-30", "Clauses 6.2 and 9.1", "Objectives OBJ-01 to OBJ-10 are measured on the KPI dashboard."),
    "GOV-15": ("Planned", "R-CEO", "-", "DORA extension", "No board training on ICT risk has been held. First session planned for the fourth quarter of 2027."),
    "GOV-16": ("Planned", "R-CISO", "-", "PCI DSS extension", "Scope is understood informally. No written scope or responsibility matrix exists yet."),
    "RSK-01": ("Implemented", "R-RISK", "EV-29", "Clauses 6.1.2 and 8.2", "Thirty risks assessed under ORV-RISK-001."),
    "RSK-02": ("Partially implemented", "R-RISK", "EV-29", "Clauses 6.1.3 and 8.3", "Treatment plan in progress. One acceptance, RA-01, carries conditions that need tracking."),
    "VUL-04": ("Planned", "R-CISO", "-", "DORA extension", "Tests are run, but not under one written, risk-based program."),
    "TPR-07": ("Planned", "R-HCOMP", "-", "DORA extension", "Concentration risk is discussed for the bank and the card processor but not assessed in writing."),
}

STATUS_ORDER = ["Implemented", "Partially implemented", "Planned"]


def controls():
    """Common controls with status, owner, requirements and evidence derived from the SoA."""
    soa = {c["id"]: c for c in json.loads(SOA_FILE.read_text(encoding="utf-8"))["controls"]}
    out = []
    for line in _RAW.strip().splitlines():
        cid, name, desc, iso, nist, soc2, gdpr, dora, pci, test, freq = line.split("|")
        split = lambda v: [x for x in v.split(";") if x]
        iso_ids = ["A." + x for x in split(iso)]
        row = dict(id=cid, domain=dict(DOMAINS)[cid[:3]], name=name, description=desc, test=test, frequency=freq,
                   ISO=iso_ids, NIST=split(nist), SOC2=split(soc2), GDPR=split(gdpr), DORA=split(dora), PCI=split(pci))
        if iso_ids:
            linked = [soa[i] for i in iso_ids]
            row["status"] = max((c["status"] for c in linked), key=STATUS_ORDER.index)
            row["owner"] = NAME_TO_ROLE[linked[0]["owner"]]
            reqs, evs = [], []
            for c in linked:
                reqs += [r for r in c["reqs"].split(", ") if r and r != "-" and r not in reqs]
                evs += [e for e in c["evidence"].split(", ") if e and e != "-" and e not in evs]
            row["requirements"], row["evidence"] = reqs, evs
            row["source"] = "Statement of Applicability"
            row["basis"] = ""
        else:
            status, owner, ev, source, basis = NO_ANCHOR[cid]
            row.update(status=status, owner=owner, requirements=[], evidence=[] if ev == "-" else [ev], source=source, basis=basis)
        row["owner_name"] = ROLE[row["owner"]]["name"]
        row["owner_title"] = ROLE[row["owner"]]["title"]
        out.append(row)
    return out


def export():
    DATA.mkdir(parents=True, exist_ok=True)
    cat = catalog()
    with open(DATA / "framework_catalog.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["framework", "requirement_id", "group", "topic", "scope", "note"])
        w.writerows(cat)
    ctl = controls()
    with open(DATA / "ucf_controls.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["control_id", "domain", "name", "description", "status", "owner_role", "owner", "source", "policy_requirements", "evidence",
                    "test", "frequency"] + FW_KEYS)
        for c in ctl:
            w.writerow([c["id"], c["domain"], c["name"], c["description"], c["status"], c["owner"], c["owner_name"], c["source"],
                        "; ".join(c["requirements"]), "; ".join(c["evidence"]), c["test"], c["frequency"]] + ["; ".join(c[k]) for k in FW_KEYS])
    import p4_data
    with open(DATA / "evidence.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["evidence_id", "name", "system", "owner_role"])
        w.writerows(p4_data.EVIDENCE)
    with open(DATA / "frameworks.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["framework", "short_name", "full_name", "unit", "verification"])
        w.writerows(FRAMEWORKS)
    return ctl, cat


def validate(ctl, cat):
    ids = {(f, i) for f, i, *_ in cat}
    scope = {(f, i): s for f, i, _, _, s, _ in cat}
    problems = []
    seen = set()
    for c in ctl:
        if c["id"] in seen:
            problems.append(f"duplicate {c['id']}")
        seen.add(c["id"])
        for k in FW_KEYS:
            for ref in c[k]:
                if (k, ref) not in ids:
                    problems.append(f"{c['id']}: unknown {k} {ref}")
                elif scope[(k, ref)] in ("Not applicable", "Processor"):
                    problems.append(f"{c['id']}: maps to out-of-scope {k} {ref}")
        if not any(c[k] for k in FW_KEYS):
            problems.append(f"{c['id']}: no mapping")
    mapped_iso = {r for c in ctl for r in c["ISO"]}
    for f, i, _, _, s, _ in cat:
        if f == "ISO" and s == "In scope" and i not in mapped_iso:
            problems.append(f"Annex A {i} has no common control")
    return problems


if __name__ == "__main__":
    ctl, cat = export()
    problems = validate(ctl, cat)
    print(f"{len(ctl)} controls, {len(cat)} catalog rows, problems: {problems or 'none'}")
    from collections import Counter
    print(Counter(c["status"] for c in ctl))


# Actions for requirements with a gap or an open scope decision: (action, owner role, due date).
# For Annex A controls the due date is the target already set in the Statement of Applicability.
ACTIONS = {
    ("ISO", "A.5.22"): ("Complete the yearly reviews of the critical suppliers and write their exit plans", "R-HCOMP", None),
    ("ISO", "A.5.29"): ("Approve the continuity plan, including how security is kept up during a disruption", "R-COO", None),
    ("ISO", "A.5.35"): ("Hold the first internal audit of the ISMS", "R-HCOMP", None),
    ("ISO", "A.8.12"): ("Roll out data leakage prevention for email, cloud storage and removable media", "R-CISO", None),
    ("SOC2", "CC3.3"): ("Add fraud scenarios to the risk method and assess them at the next risk review", "R-RISK", "30 Sep 2027"),
    ("DORA", "Art. 29"): ("Write the concentration risk assessment for the bank and the card processor", "R-HCOMP", "30 Sep 2027"),
    ("PCI", "12.5"): ("Write the card data scope and agree the responsibility matrix with the processor", "R-CISO", "31 Aug 2027"),
    ("DORA", "Art. 16"): ("Confirm in writing that the simplified framework does not apply", "R-GC", "30 Jun 2027"),
    ("DORA", "Art. 23"): ("Confirm how payment-related incidents are treated and update the notification matrix", "R-GC", "30 Jun 2027"),
    ("DORA", "Art. 26"): ("Confirm with the authority whether threat-led testing applies", "R-HCOMP", "30 Sep 2027"),
    ("DORA", "Art. 27"): ("Follows the decision on Art. 26", "R-HCOMP", "30 Sep 2027"),
    ("PCI", "2.3"): ("Confirm with the assessor that office wireless is outside the card environment", "R-CISO", "31 Aug 2027"),
    ("PCI", "11.2"): ("Follows the decision on section 2.3", "R-CISO", "31 Aug 2027"),
    ("PCI", "11.6"): ("Confirm whether any Orvanta page takes card data", "R-HCARD", "31 Aug 2027"),
}


def soa_target(control_id):
    soa = {c["id"]: c for c in json.loads(SOA_FILE.read_text(encoding="utf-8"))["controls"]}
    return soa[control_id]["target"]
