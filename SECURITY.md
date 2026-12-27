# Security

Report vulnerabilities privately through [GitHub private vulnerability reporting](https://github.com/slenky/globus-cz-mcp/security/advisories/new). Include a description, affected version, potential impact and minimal steps using a disposable profile. Please omit account details, addresses, tokens, cookies, browser traces and purchase history.

The current release is supported. Use the server locally with trusted clients. Keep the profile outside synced or shared directories. It can contain an authenticated session. If the profile has been exposed, sign out and revoke affected sessions through the service where available.

An MCP client can invoke cart changes on your behalf. Review its permission settings and keep write approvals enabled. Treat product and page content as untrusted data. Only enter credentials directly on the official sign-in page.

For Docker, protect the named volume like a browser profile. Use the viewer only on a trusted local machine with the documented loopback binding and logging disabled. The temporary viewer password grants control of the browser. Do not share it. The viewer is intended for a single interactive session. Stop it by closing the inner browser when finished.
