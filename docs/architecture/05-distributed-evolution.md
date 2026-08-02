# Phase 6: distributed evolution notes
#
# Extract candidates (in order):
# 1. notifications — independent scale, failure isolation from order path
# 2. dispatch — hot location writes; geo queries
#
# Keep ordering + payments co-located longer (consistency boundary).
#
# Extraction pattern:
# - Replace in-process service call with HTTP/gRPC client
# - Outbox already publishes events — consumers move with the service
# - Own database schema per extracted service (no shared tables)
