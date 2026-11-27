# Queue backlog growing

## Symptoms
Pending messages above 5k and rising; consumers healthy but slow.

## Steps
1. Check consumer lag per partition; one stuck partition points at a poison message.
2. Scale consumers up before anything else; retries are idempotent.
3. Dead-letter queue can be replayed once the downstream is healthy.
