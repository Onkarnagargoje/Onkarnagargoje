# SOC Lab 01 — Authentication Log Triage

A small defensive detection exercise for SOC L1 practice. All events in the included CSV are synthetic and use documentation-only IP addresses. No real systems are scanned.

## Objective

Identify repeated login failures for the same source IP and username and produce structured alerts for triage. The default threshold is five failures within five minutes. This is a learning heuristic, not a production-ready detection.

## Run

Requires Python 3.9+; no third-party dependencies.

```bash
python detect.py auth_events.csv
python -m unittest -v
```

## Expected result

The sample raises one medium-severity alert for the simulated source `198.51.100.24` and account `operator` at 09:05 UTC. A subsequent successful login in the sample is not proof of compromise; it is a signal to review the account's session details.

## Analyst triage checklist

1. Validate event timestamps, source IP, account and authentication outcome.
2. Review successful sign-ins after the failure burst and contextualize with known user activity.
3. Check whether the source is a shared VPN, proxy or approved service.
4. Record evidence and uncertainty; escalate suspicious cases using organizational policy.

The rule is potentially related to MITRE ATT&CK T1110. False positives include configuration issues, mistyped passwords and shared authentication infrastructure. It may miss distributed attempts across sources or usernames.

## Limitations

This exercise analyzes a finite CSV and does not implement ingestion, alert persistence, cross-user password-spray detection, or response actions. Use only synthetic or authorized logs.

AI-assisted portfolio exercise; review and reproduce the output before presenting it as practical experience.
