# Home server

A sample note, invented for this demo.

## Backups
Photos are copied to the external drive every Sunday at 02:00. The drive holds the last four copies.
Restoring was tested once, in March, and took 40 minutes.

## Restart after a power cut
The storage service has to start before the photo service, otherwise the photo library looks empty.

```bash
# start storage first
sudo systemctl start storage
# wait until the disk is mounted
sudo systemctl start photos
```

If the library still looks empty, check that the disk is mounted before touching anything else.
