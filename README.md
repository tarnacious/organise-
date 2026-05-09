# Organise

A toolkit for deduplicating and organising a large backup drive containing mixed phone and computer backups.

## The Problem

A backup SSD accumulated over time contains:
- Multiple phone backup snapshots (iOS/Android) at different points in time
- Multiple computer backups
- Thousands of duplicate files across snapshots — same photos, documents, and
  media appearing in many locations
- Deeply nested directory structures where meaningful folder names (`Camera`,
  `WhatsApp Images`, `DCIM`, `2023-07`) are repeated across different backup
  roots

The drive is reasonably large (1000GB+) and slow, so rescanning repeatedly is
impractical. The goal is to scan once, build a queryable inventory, then make
deletion decisions from the database rather than the filesystem.

## Approach

1. **Inventory** — walk the filesystem once, recording per-file metadata (path,
   filename, parent directory, depth, size, mtime) into a SQLite database
2. ???
5. **Profit**

## Key Principles

- Scan once, query many times
- No actions without a reviewed manifest
