# Test: Image Gallery

Upload a picture to **S3**, record its details in **DynamoDB**, and launch an **EC2** web server that displays both. Then clean everything up.

Statement: [`GalleryTest.md`](GalleryTest.md)

| File | Role |
|---|---|
| `gallery.py` | My solution (Parts 0 to 4) |
| `gallery_starter.py` | Starter file given with the test |
| `user_data.sh` | Boot script given with the test. It installs nginx and builds the page. Not edited |
| `photo.jpeg` | The image to upload |
| `GalleryTest.md` | The test statement |

## Names used

| Resource | Name |
|---|---|
| Bucket | `hamza-gallery-2026` |
| Table | `hamza_Images` (key `image_id`) |
| Image key | `images/photo.jpeg` |
| Security group | `hamza-gallery-sg` (port 80) |

## Run

Put `photo.jpeg` and `user_data.sh` in this folder, set `IMAGE_PATH` in `gallery.py` to your file name, then:

```bash
python gallery.py
```

The script creates everything, prints `http://<public-ip>`, and waits. Open the address, take the screenshot (`gallery.png`), then press Enter.

## Cleanup

Cleanup runs automatically when you press Enter, and also if an error happens or you press Ctrl+C: instance, security group, bucket, then table.
