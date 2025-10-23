#!/usr/bin/env bash
set -euo pipefail

echo "Running setup job..."
gitlab-ci-local  setup
echo "Running quality-check job..."
gitlab-ci-local  quality-check
echo "Running test-data-processor job..."
gitlab-ci-local  test-data-processor
echo "Running test-model-service job..."
gitlab-ci-local  test-model-service
echo "Running tests-all job..."
gitlab-ci-local  tests-all
echo "Running deploy-staging job..."
gitlab-ci-local  deploy-staging

