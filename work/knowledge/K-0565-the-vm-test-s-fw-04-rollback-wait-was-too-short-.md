---
id: K-0565
kind: debugging
title: The VM test's FW-04 rollback wait was too short on a slow runner
status: confirmed
by: claude
created: 2026-12-09T19:40:13+00:00
concerns: .github/workflows/mia-os-vm.yml
from: commit:3599958
---
Run 48331432219 failed FW-04: the broken-login version (v4) booted and was still the one running when the test's 20-minute wait ended, though nothing in MIA OS had changed. On a usual runner greenboot rolls it back in about 10 minutes (it boots the broken version a few times before rolling back); that run's runner was slow (4.5 hours to build the image). The wait is now 40 minutes and the job's limit GitHub's 360.
