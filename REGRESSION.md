# anomalens regression checks

See [README.md](./README.md) for project context. Use a local test environment and disposable data. These manual scenarios describe expected behavior. Record any mismatch with the revision and the smallest input that reproduces it.

## Seasonal warmup

Use period 12 and two warmup cycles. Feed two copies of the same twelve readings and check that the initial cycle produces no alerts.

## Phase alignment

Repeat a daily peak at index 3 for six cycles. Compare with a peak moved to index 8 on the last cycle. Inspect the residual at index 8 against its own history.

## Sustained mean shift

Feed Page-Hinkley thirty ones followed by thirty tens with threshold 5 and delta 0.1. Expect the first alert in the second segment.

## Median robustness

Fill the MAD window with repetitions of 9, 10 and 11. Insert a single 100 and check that the median stays near 10 while the spike is flagged.

## Alert deduplication

Submit the same alert twice within the suppression interval. Expect one notification. Repeat after the interval and check that delivery resumes.
