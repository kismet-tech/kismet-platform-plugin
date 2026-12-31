# Kismet for Operators 0.3.8 local TEST

Source identity and assets from b2eae793c8af282ad3cd8be3c3790053d96bd0c7. This isolated candidate leaves the remote service, the published package and the marketplace build unchanged. The sample runs in memory with no accounts or API credentials.

From this folder, use Node 20 or newer and install the declared dependencies. Use an empty output directory outside the checkout.

~~~sh
python3 build.py ../../.. /tmp/operators-038-candidate
python3 verify.py /tmp/operators-038-candidate
~~~

The test checks all three extracted packages, strict schemas, individual tool calls, negative controls, and installation visibility with MCP SDK clients. The desktop extension uses the same server and instructions as the ZIPs, with six additional skill files in the ZIPs only.

The packaged service binds to in-memory records only. Never mount that service remotely. For an isolated app integration use registerAppTools with SDK server and schemas, the service, getVerifiedContext and hasInstalledAccess. Return true only for fresh authorization per collection. The service must independently enforce authorization and reviewed skill digests. Limit pending receipts to the original requester.

Hosted OAuth, real API bindings, approved module access, the audience card, host-specific discovery and directory scans remain release work. Themes and campaign writes are outside this profile.
