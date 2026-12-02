# Temporary CI trigger — Windows release acceptance

This documentation-only commit exists solely to open a pull request targeting `release/chef-integration-candidate`, which activates the repository's Windows isolated release-acceptance workflow against the exact candidate code parent.

Candidate code parent: `6d589ae6452ea79c36fdff2d6c467193ce50c446` (product code corresponding to MUSE's 6e816f2 acceptance SHA; subsequent commits in the candidate branch are CI workflow/documentation only).

Do not merge this PR. Close it after the hosted acceptance run and record its run ID in Issue #100.
