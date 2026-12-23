# Gacha Wishing Simulator

A monte carlo simulator for gacha games w/ a pity system. The project will be built in python in cohort with AWS.

## Goals:
- Build a wishing and pity engine that includes Soft/Hard pity, 50/50's, Capturing Radiance, and loot pools.
- Simulate millions of pulls in parallel with AWS Lambda using Amazon SQS.
- Obtain results in S3 and benchmark single threaded execution against parallel AWS workers.
- Keep costs to $0.