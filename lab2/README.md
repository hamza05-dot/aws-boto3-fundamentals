# Lab 2: S3 File Manager

A menu-driven S3 tool: buckets, objects, presigned URLs and a folder backup.

Instructions: [`02_Lab2_S3_File_Manager.md`](02_Lab2_S3_File_Manager.md)

## Menu (`main.py`)

| Option | Action | Script |
|---|---|---|
| 1 | Create bucket (handles `us-east-1`) | `create_bucket.py` |
| 2 | List buckets | `list_bucket.py` |
| 3 | Upload a file with a custom key | `upload_file.py` |
| 4 | List files (paginator) | `list_objects.py` |
| 5 | Download a file (handles 404) | `download_file.py` |
| 6 | Delete objects | `delete_objects.py` |
| 7 | Generate a presigned URL | `generate_presigned_url.py` |
| 8 | Delete bucket (handles `BucketNotEmpty`) | `delete_bucket.py` |
| 9 | Back up a local folder (challenge) | `backup_folder.py` |
| 0 | Exit | |

## Run

```bash
python main.py
```

## Cleanup

Use option 8 to delete the bucket you created. A bucket must be empty first (option 6).
