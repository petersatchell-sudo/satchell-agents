# Example Category Matrix — SAMPLE DATA

> **This taxonomy is invented for demonstration purposes.** It exists so the
> categorisation logic in `categorisation-gem.md` has something concrete to
> match against in an example run. It is not any organisation's real category
> structure, and it is not a recommended taxonomy.
>
> **Replace this file entirely with your own live matrix before use.** The
> whole point of the design is that the agent reads your *live* matrix at
> runtime and never categorises from memory — a hardcoded matrix is an
> anti-pattern, and this file is a fixture, not a source of truth.

Structure: `Category > Subcategory > Definition > Keywords`

---

## Access & Identity

| Subcategory | Definition | Keywords |
|---|---|---|
| SSO / Login Failure | User cannot authenticate to a federated application | sso, saml, login loop, cannot sign in, idp error |
| MFA Enrolment | Issues enrolling or resetting a second factor | mfa, 2fa, authenticator, token, push notification |
| Account Lockout | Account locked or disabled, user unable to proceed | locked out, disabled account, too many attempts |
| Permission / Group Access | User lacks access to a resource they should have | permissions, access denied, group membership, shared drive |

## Collaboration Tools

| Subcategory | Definition | Keywords |
|---|---|---|
| Email Delivery | Messages not sending, receiving, or routing correctly | email, bounce, not received, quarantine, distribution list |
| Calendar & Scheduling | Calendar sync, invite, or room-reservation failures | calendar, invite, room reservation, sync, free/busy |
| Document Sharing | File sharing, sync, or permission problems in the suite | shared doc, sync error, sharing link, cannot open |
| Chat Platform | Team chat client issues — connectivity, notifications, channels | chat, huddle, notifications, channel, presence |

## Connectivity

| Subcategory | Definition | Keywords |
|---|---|---|
| Wireless | Wi-Fi association, roaming, or signal problems on site | wifi, wireless, ssid, dropping, weak signal |
| VPN / Remote Access | Remote-access client cannot connect or stay connected | vpn, remote access, tunnel, disconnect, split tunnel |
| Wired Network | Port, cable, or switch-side connectivity at a desk or room | ethernet, port, no link, patch, switch |
| Internet / DNS | Name resolution or general egress failures | dns, cannot resolve, no internet, proxy, certificate warning |

## End-User Hardware

| Subcategory | Definition | Keywords |
|---|---|---|
| Laptop Hardware Fault | Physical failure of a laptop component | won't power on, battery, keyboard, screen, fan noise |
| Peripherals | Docks, monitors, keyboards, mice, headsets | dock, monitor, no display, headset, usb |
| Mobile Device | Company phone or tablet hardware and enrolment issues | phone, tablet, ios, android, enrolment |
| Printing | Print queue, driver, or physical printer faults | printer, print queue, driver, spooler, scan |

## Operating System & Endpoint

| Subcategory | Definition | Keywords |
|---|---|---|
| OS Update / Patch | Update failures, forced restarts, patch compliance | update failed, patch, os upgrade, restart loop |
| Endpoint Management | MDM enrolment, policy, or compliance-state problems | mdm, profile, compliance, enrolment, policy not applied |
| Performance | Device slow, overheating, or resource-exhausted | slow, freezing, high cpu, memory, beachball |
| Disk & Encryption | Storage capacity, encryption state, recovery keys | disk full, filevault, bitlocker, recovery key |

## Business Applications

| Subcategory | Definition | Keywords |
|---|---|---|
| Application Error | A line-of-business app throws an error or won't launch | crash, error code, won't open, unresponsive |
| Application Access | User provisioned incorrectly or missing a licence | licence, seat, not provisioned, entitlement |
| Integration Failure | Data not flowing between two connected systems | sync failed, integration, api error, webhook |
| Reporting / Data | Reports missing, stale, or showing wrong figures | report, dashboard, stale data, wrong numbers |

## Telephony

| Subcategory | Definition | Keywords |
|---|---|---|
| Softphone | Desktop/mobile calling client issues | softphone, call drop, no audio, dialler |
| Conference Room AV | In-room audio/video and conferencing hardware | conference room, av, camera, projector, no sound |

## Out-of-Scope

| Subcategory | Definition | Keywords |
|---|---|---|
| Owned by Engineering | Product or infrastructure issue outside IT support scope | production incident, deploy, service outage, backend |
| Owned by Security | Security incident, phishing, or suspected compromise | phishing, compromise, malware, suspicious, breach |
| Owned by People Ops | Employment, payroll, or benefits matters | payroll, benefits, onboarding paperwork, hr |
| Owned by Facilities | Building, badge, or physical-plant matters | badge, door, hvac, desk move, building |

## Other

| Subcategory | Definition | Keywords |
|---|---|---|
| Service Request Raised as Incident | A request for new access/software/equipment filed as a break/fix | please provide, request access, new laptop, install software |
| Other | Genuinely does not match any subcategory above | — |

---

**On the "Other" subcategory:** it exists as an honesty valve, not a
convenience. Overuse blinds trend analysis, which is why the agent is
instructed to name the missing category and raise a continual-improvement
note whenever it lands here.
