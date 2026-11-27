# Host disk full

## Symptoms
Alert `HostDiskUsageHigh` above 90%, writes failing with ENOSPC, services restarting.

## Steps
1. Find the biggest directories: `du -xh / --max-depth=2 | sort -h | tail`.
2. Old logs under `/var/log/<service>` rotate daily; anything older than 7 days can go.
3. Never delete under `/srv/<service>/current`.
4. If it is the data volume, page the owning team before touching anything.
