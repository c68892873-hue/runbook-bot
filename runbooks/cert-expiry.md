# Certificate about to expire

## Symptoms
Monitoring warns that a TLS certificate expires in under 14 days.

## Steps
1. Check whether the certificate is managed (ACME) or uploaded by hand.
2. Managed: look at the renewal job logs; a failed DNS or HTTP challenge is the usual cause.
3. Uploaded: request a new one from the platform team and schedule the swap.
