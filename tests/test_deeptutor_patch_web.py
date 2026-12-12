import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import deeptutor_patch_web as p

FAKE = "x;" + p.EDITS[0][0] + ";y" + p.EDITS[1][0] + ";z"


class PatchWebTest(unittest.TestCase):
    def test_renders_many_visualizations_with_single_fallback(self):
        out = p.patch(FAKE)
        self.assertIn("visualizations.map(", out)
        self.assertIn("(0,et.Pz)(v)", out)
        self.assertIn("[(0,r.jsx)(eQ,{result:N},\"v0\")]", out)  # fallback giữ hình đơn cũ

    def test_live_message_without_capability_still_renders(self):
        # Tin nhắn đang stream có capability "" (activeCapability rỗng): vẫn phải vẽ hình, không chờ tải lại trang.
        self.assertIn('(!e.capability||"visualize"===e.capability||"chat"===e.capability)', p.patch(FAKE))

    def test_second_patch_exits(self):
        with self.assertRaises(SystemExit):
            p.patch(p.patch(FAKE))


if __name__ == "__main__":
    unittest.main()
