---
name: Flask artifact routing
description: Environment-specific routing and launch details for root-level Flask apps in this workspace.
---

The managed service for a root-level Flask app launches from its artifact directory, so its command must reference the app with a relative path such as `python ../../app.py`. A service already occupying the assigned port must be stopped before restarting the managed workflow.

**Why:** The workspace routes the preview through the artifact service and supplies the service working directory; a command that works from the repository root can fail under the managed workflow.

**How to apply:** When repurposing the starter API service for a root-level Flask app, keep its assigned port and update the managed service command plus preview path through validated artifact metadata.