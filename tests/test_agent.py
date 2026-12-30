import tempfile, unittest
from pathlib import Path
from agent import core, tools

def call(name, **args):
    return {"role": "assistant", "content": "", "tool_calls": [{"function": {"name": name, "arguments": args}}]}

def scripted(*msgs):
    it = iter(msgs)
    return lambda messages, schemas: next(it)

class AgentTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        tools.RUNS = Path(self.tmp.name)
    def tearDown(self):
        self.tmp.cleanup()

    def test_rejected_action_does_not_run(self):
        run = core.new_run("fix")
        core.run_agent(run, lambda n, a: False,
                       scripted(call("restart_service", service="payments"), {"role": "assistant", "content": "ok"}))
        self.assertEqual(tools.get_service_status("payments")["status"], "degraded")

    def test_resume_after_interrupt(self):
        run = core.new_run("fix")
        def interrupt(n, a):
            raise KeyboardInterrupt
        with self.assertRaises(KeyboardInterrupt):
            core.run_agent(run, interrupt, scripted(call("restart_service", service="payments")))
        out = core.run_agent(core.load(run["id"]), lambda n, a: True,
                             scripted({"role": "assistant", "content": "fixed"}))
        self.assertEqual(out, "fixed")
        self.assertEqual(tools.get_service_status("payments")["status"], "healthy")

    def test_same_key_applies_once(self):
        tools.restart_service("payments", "k")
        self.assertEqual(tools.restart_service("payments", "k")["result"], "already applied")

if __name__ == "__main__":
    unittest.main()
