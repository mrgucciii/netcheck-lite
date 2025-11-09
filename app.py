import streamlit as st
from datetime import datetime

st.set_page_config(page_title="NetCheck Lite", page_icon="🛡️", layout="centered")

st.title("🛡️ NetCheck Lite — Quick Network Health Check")
st.caption("Built by Qusai Mustafa — BTEC Level 3 IT")

st.write("Paste a short network summary or tick the checks below to get a score, issues, and a clean summary.")

with st.expander("📋 Example network description (optional)"):
    st.code("""Office: 1 router, 2 L3 switches, 5 APs.
VLANs: Staff 10, Guest 20; Inter-VLAN routing on SW-Core.
Firewall: Edge NGFW with basic rules.
Mgmt: SSH allowed only from IT subnet.
Services: DHCP on SW-Core, DNS internal.
Backups: Weekly configs; Firmware: mixed/old.
Monitoring: PRTG basic; No UPS on access switches.""")

desc = st.text_area("Network description (optional)", height=160, placeholder="Describe your network briefly...")

st.subheader("✅ Checks")
col1, col2 = st.columns(2)

with col1:
    vlan_sep = st.checkbox("Guest/Staff segregation (VLANs/SSIDs)")
    fw_edge = st.checkbox("Edge Firewall exists")
    acls = st.checkbox("Granular ACLs / least privilege")
    mgmt_isolated = st.checkbox("Isolated management VLAN / Jump host")
    updates = st.checkbox("Devices updated / recent firmware")
    backups = st.checkbox("Config backups exist")

with col2:
    monitoring = st.checkbox("Monitoring / logging / Netflow enabled")
    ups = st.checkbox("UPS / power redundancy")
    link_redund = st.checkbox("Link/device redundancy (HA)")
    no_default = st.checkbox("No default passwords / MFA enabled")
    no_wan_mgmt = st.checkbox("No management exposed to WAN")
    qos = st.checkbox("QoS for voice/video")

weights = {
    "vlan_sep": 12, "fw_edge": 12, "acls": 8, "mgmt_isolated": 8, "updates": 8, "backups": 8,
    "monitoring": 8, "ups": 6, "link_redund": 8, "no_default": 8, "no_wan_mgmt": 8, "qos": 6
}

score = 40  # base score
score += vlan_sep * weights["vlan_sep"]
score += fw_edge * weights["fw_edge"]
score += acls * weights["acls"]
score += mgmt_isolated * weights["mgmt_isolated"]
score += updates * weights["updates"]
score += backups * weights["backups"]
score += monitoring * weights["monitoring"]
score += ups * weights["ups"]
score += link_redund * weights["link_redund"]
score += no_default * weights["no_default"]
score += no_wan_mgmt * weights["no_wan_mgmt"]
score += qos * weights["qos"]
score = max(0, min(100, score))

issues = []

def add_issue(cond, title, fix, sev):
    if cond:
        issues.append({"title": title, "fix": fix, "sev": sev})

add_issue(not vlan_sep, "No proper guest/staff segregation",
          "Create separate VLANs/SSIDs and block inter-VLAN by default.", "High")
add_issue(not fw_edge, "No edge firewall",
          "Deploy an NGFW with deny-by-default and explicit allow rules.", "High")
add_issue(not acls, "Flat access policies",
          "Apply ACLs per VLAN/role to restrict lateral movement.", "High")
add_issue(not mgmt_isolated, "Management plane not isolated",
          "Move device management to a dedicated VLAN or jump host.", "High")
add_issue(not no_wan_mgmt, "Management reachable from WAN",
          "Block access to mgmt interfaces from WAN; require VPN.", "Critical")
add_issue(not no_default, "Default credentials / no MFA",
          "Rotate strong passwords and enable MFA for admins.", "High")
add_issue(not updates, "Outdated firmware/software",
          "Standardize versions and schedule routine upgrades.", "Medium")
add_issue(not backups, "No configuration backups",
          "Automate daily backups and test restore monthly.", "Medium")
add_issue(not monitoring, "No monitoring",
          "Enable syslog/Netflow and alerting for critical events.", "Medium")
add_issue(not link_redund, "Single point of failure",
          "Add redundant uplinks or devices where possible.", "Medium")
add_issue(not ups, "No UPS or backup power",
          "Install UPS for core/distribution switches.", "Low")
add_issue(not qos, "No QoS for real-time traffic",
          "Apply basic QoS classification for voice/video.", "Low")

sev_order = {"Critical": 3, "High": 2, "Medium": 1, "Low": 0}
issues = sorted(issues, key=lambda x: sev_order[x["sev"]], reverse=True)

st.subheader("📊 Network Score")
st.metric("Health Score", f"{score}/100")

if issues:
    st.subheader("🚩 Issues & Fixes")
    for i, it in enumerate(issues[:8], 1):
        st.markdown(f"**{i}. [{it['sev']}] {it['title']}**")
        st.write(f"→ Fix: {it['fix']}")

st.subheader("📝 Network Summary")
summary_lines = []
summary_lines.append(f"Score: {score}/100")
summary_lines.append(f"Issues detected: {len(issues)}")
if desc.strip():
    summary_lines.append("Context: " + desc.strip().replace("\n", " ")[:240] + ("..." if len(desc) > 240 else ""))

auto_summary = "\n".join(summary_lines)
st.code(auto_summary)

st.subheader("📄 Download Report")
report_md = f"""# NetCheck Lite Report
Date: {datetime.now().strftime('%Y-%m-%d %H:%M')}
Score: {score}/100

## Summary
{auto_summary}

## Issues & Fixes
""" + "\n".join([f"- **[{it['sev']}] {it['title']}**\n  - Fix: {it['fix']}" for it in issues]) + "\n"

st.download_button("Download Markdown", report_md.encode("utf-8"), file_name="netcheck_report.md")

st.write("---")
st.write("© " + str(datetime.now().year) + " Qusai Mustafa")
