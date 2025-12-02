#!/usr/bin/env bash
# Demo script: generate nginx deployment, approve, and apply (apply will be dry-run unless you disable dry_run in executor)
set -e
PROMPT="Create an nginx deployment with 2 replicas and a ClusterIP service on port 80"
RESP=$(curl -s -X POST "http://localhost:8000/infra/generate" -H "Content-Type: application/json" -d "{"user":"demo","prompt":"$PROMPT"}")
echo "Response: $RESP" | jq .
AUDIT_ID=$(echo "$RESP" | jq -r '.audit_id')
echo "Audit ID: $AUDIT_ID"
echo "Approving..."
curl -s -X POST "http://localhost:8000/audit/approve/$AUDIT_ID"
echo "Applying..."
curl -s -X POST "http://localhost:8000/infra/apply" -H "Content-Type: application/json" -d "{"audit_id":$AUDIT_ID}" | jq .
