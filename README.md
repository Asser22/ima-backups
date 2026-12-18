# Campaign CSV Backups
![Campaign operations illustration](media/cover.webp)

Create and restore a local snapshot of campaign tables, with a SHA-256 checksum per CSV. Useful when exporting records from a CRM or the [campaign planner](https://github.com/Asser22/influencer-marketing-agency).

## Try it
From the repository root, using Python 3.8 or later:
```sh
python3 backup.py create examples/campaigns snapshot
python3 backup.py verify snapshot
python3 backup.py restore snapshot restored
```

The input is a flat directory of CSV files. Create and restore take a new destination name. Verification detects changed, missing and additional CSV files. The manifest records checksums and provides no encryption or authentication. Store real snapshots in private storage. The included example is fictional.

## Tests

Run `python3 -m unittest -v` from the repository root. The tests use temporary files and fictional examples.
