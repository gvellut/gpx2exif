from datetime import timedelta
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from click.testing import CliRunner

from gpx2exif.gpx2exif import gpx2exif


class ImageTimezoneTest(unittest.TestCase):
    @patch("gpx2exif.gpx2exif.synch_gps_exif", return_value=[])
    def test_track_crossing_dst_uses_offset_at_start_and_warns(self, sync):
        runner = CliRunner()
        with TemporaryDirectory() as directory:
            track = Path(directory) / "track.gpx"
            track.write_text(
                '<gpx version="1.1" creator="test"><trk><trkseg>'
                '<trkpt lat="40" lon="-74"><time>2024-03-10T06:30:00Z</time></trkpt>'
                '<trkpt lat="41" lon="-74"><time>2024-03-10T07:30:00Z</time></trkpt>'
                "</trkseg></trk></gpx>"
            )
            with self.assertLogs("gpx2exif", level="WARNING") as logs:
                result = runner.invoke(
                    gpx2exif,
                    [str(track), directory, "--tz", "America/New_York", "-n"],
                    obj={"DEBUG": True},
                )

        self.assertEqual(result.exit_code, 0, result.output)
        self.assertEqual(sync.call_args.args[3], timedelta(hours=5))
        self.assertTrue(any("Timezone offset is different" in m for m in logs.output))
