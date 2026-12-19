#!/usr/bin/env bash
# Share the local browser chat through a public Cloudflare link. Start the GUI first.
cloudflared tunnel --url http://localhost:8765
