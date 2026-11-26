# Documentation guidance and scenarios

## Decide what to keep

When the reader asks which documents to keep, distinguish durable requirements, interface contracts, actual incident/verification records, and operational or rollback knowledge from descriptions that can be regenerated from a snapshot. Recommend a short decision record for meaningful trade-offs that would surprise a future maintainer or be costly to reverse. Capture options, chosen approach, evidence, consequences and conditions for reconsidering. If the rationale is missing, propose a question rather than filling in a historical account. Treat generated release snapshots as descriptions of that release, separate from approved specifications. Do not remove or merge existing files as part of explanation.

## Acceptance scenarios

The following are fictional prompts, not claims of actual test results.

1. **Web backend, newcomer**: Explain the path from a registered route to its response. Find the real application entry and active route registration. Do not treat an unused handler as production. A useful answer gives a followable read order and one relevant check.
2. **Multi-target application, main path**: An adapter has two implementations; the target profile was not supplied. Show which configuration selects each, and keep the branches separate. If files are missing, say what could not be verified.
3. **Embedded protection, maintenance**: Pickup has started and the next measurement is invalid or missing. Does that interval count toward the action delay? Separate clock progression, delay accumulation, and permission to issue an action. Distinguish action request, execution and feedback. If the specification is a draft or the target build is unavailable, mark the corresponding claim unresolved instead of choosing a policy. Do not give a field validation result from a host-side unit test.
4. **Library, concise**: An accepted requirement conflicts with the retry cutoff in code. A test file exists, but no execution record is available. Report both sources and the affected boundary, not a verdict or a passing test.

To evaluate a Skill on a new host, run the same applicable case there and check citations, side effects, impact analysis and evidence labeling. Success on one host doesn't show that discovery or behavior was validated on another.
