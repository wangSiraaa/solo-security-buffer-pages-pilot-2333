"""Check the old tenant's read authority on an ordinary handback."""

from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from bufferpool import BufferPool, SimDevice


class HandbackCheck(unittest.TestCase):
    def test_handback_revokes_old_mapping(self):
        pool = BufferPool(SimDevice(1))
        pool.mark_clean_for_setup(0)
        tenant = pool.new_tenant("original")
        page = tenant.borrow(1).pids[0]
        self.assertEqual(page, 0)
        tenant.read_page(page)

        tenant.return_lease(tenant.lease_ids[0])

        with self.assertRaises(PermissionError):
            tenant.read_page(page)


if __name__ == "__main__":
    unittest.main(verbosity=2)
