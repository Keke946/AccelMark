"""Mock tests for the candidate cleanup revision (no GCU required)."""
import asyncio
import types
import unittest
from unittest.mock import patch
import test_runner_contract

class TestAsyncCleanup(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        test_runner_contract.TestRunnerContract.setUpClass()
        cls.runner_cls = test_runner_contract.TestRunnerContract.runner_cls

    def run_case(self, async_shutdown=False, fail=False):
        runner = self.runner_cls()
        loop = asyncio.new_event_loop()
        runner._loop = loop
        seen = []
        async def worker():
            try:
                await asyncio.Event().wait()
            finally:
                seen.append("cancelled")
        task = loop.create_task(worker())
        loop.run_until_complete(asyncio.sleep(0))
        def shutdown_sync():
            seen.append("shutdown")
            if fail:
                raise RuntimeError("mock shutdown error")
            task.cancel()
        async def shutdown_async():
            await asyncio.sleep(0)
            shutdown_sync()
        runner.engine=types.SimpleNamespace(shutdown=shutdown_async if async_shutdown else shutdown_sync)
        with patch.object(runner, "_gcu", side_effect=RuntimeError("mock no GCU")):
            if fail:
                with self.assertLogs(level="ERROR"):
                    runner.release_resources()
            else:
                runner.release_resources()
        self.assertTrue(loop.is_closed())
        self.assertTrue(task.done())
        self.assertEqual(seen,["shutdown","cancelled"])
        self.assertIsNone(runner._loop)
        self.assertIsNone(runner.engine)
    def test_sync_shutdown(self): self.run_case()
    def test_async_shutdown(self): self.run_case(async_shutdown=True)
    def test_shutdown_failure_still_drains(self): self.run_case(fail=True)

if __name__ == "__main__":
    unittest.main()
