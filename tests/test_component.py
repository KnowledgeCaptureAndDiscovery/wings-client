import os
import tempfile
import unittest
from unittest.mock import Mock

from wings.component import Component


class TestComponentDownload(unittest.TestCase):
    def setUp(self):
        self.client = Mock(
            libns="http://localhost:8080/export/users/mint/api-test/"
            "components/library.owl#"
        )
        self.client.get_request_url.return_value = "https://example.org/"
        self.client.session.get.return_value.content = b"component data"
        self.component = Component(self.client)
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.directory = os.path.join(tmp.name, "components")

    def test_short_and_full_ids_use_the_same_filename(self):
        full_id = self.client.libns + "HAND-1"
        for cid in ("HAND-1", full_id, full_id.replace("http:", "https:")):
            with self.subTest(cid=cid):
                path = self.component.download_component(cid, self.directory)
                expected = os.path.join(self.directory, "HAND-1.zip")
                self.assertEqual(path, expected)
                with open(path, "rb") as f:
                    self.assertEqual(f.read(), b"component data")
                self.client.session.get.assert_called_with(
                    "https://example.org/components/fetch",
                    params={"cid": full_id if cid == "HAND-1" else cid},
                )

    def test_invalid_component_names_are_rejected_before_downloading(self):
        for name in ("", "dir/name", "dir\\name"):
            with self.subTest(name=name), self.assertRaises(ValueError):
                cid = self.client.libns + name
                self.component.download_component(cid, self.directory)
        self.client.session.get.assert_not_called()
