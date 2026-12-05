"""Check the page generation recorded after ordinary recycling."""

from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from bufferpool import BufferPool, EventType, Maintainer, SimDevice


class RecycleCheck(unittest.TestCase):
    def test_recycle_records_next_generation(self):
        pool = BufferPool(SimDevice(1))
        pool.mark_clean_for_setup(0)
        tenant = pool.new_tenant("original")
        page = tenant.borrow(1).pids[0]
        old_generation = pool.pages[page].gen
        tenant.return_lease(tenant.lease_ids[0])

        before_recycle = len(pool.events)
        Maintainer(pool).recycle([page])

        sanitized_generations = [
            info["gen"] for event, info in pool.events[before_recycle:]
            if event is EventType.SANITIZED and info["pid"] == page
        ]
        self.assertEqual(sanitized_generations, [old_generation + 1])
        self.assertEqual(pool.pages[page].gen, old_generation + 1)


if __name__ == "__main__":
    unittest.main(verbosity=2)
