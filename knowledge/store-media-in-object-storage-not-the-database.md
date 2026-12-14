---
title: Store media in object storage, not the database
tags: [architecture, data]
source: "Lecture 16"
---

# Store media in object storage, not the database

Netflix was the class example. Video, images and other large files could be saved as **blobs** (binary large objects) inside a relational database such as MySQL, but that bloats the database and slows every query that scans those rows.

The usual split:

- **Object storage** (for example Amazon S3) holds the file. It is flat storage: each object is fetched directly by its key, with no rows to scan and no transaction cost.
- **The database** holds only the metadata and a link (the key or URL) to the object.

So the database stays small and fast for structured queries, and the heavy bytes are served from storage built for them (often behind a CDN).

## Use it in the capstone

Twɛn stores no media, which is one reason a single PostgreSQL database is enough. If we ever add photos (for example, a scanned referral), they go in object storage with only a key in PostgreSQL.

## Related

- [CDN for media and static assets](cdn-for-media-and-static-assets.md)
- [NoSQL for live traffic, SQL for the record](nosql-for-live-traffic-sql-for-the-record.md)
