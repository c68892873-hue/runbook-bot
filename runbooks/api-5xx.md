# API returning 5xx after a deploy

## Symptoms
Error rate above 2% for 5 minutes, usually within 15 minutes of a deploy.

## Steps
1. Check the last deploy for the service and its commit.
2. If the spike started with the deploy, roll back first and debug after.
3. Watch the error rate for 10 minutes before closing the incident.

## Escalation
Page the service owner if the rollback does not bring the error rate down.
