#!/usr/bin/env bash
# Share the local browser chat through a public Cloudflare link. Start the GUI first.
cloudflared tunnel --protocol http2 --url http://localhost:8765
