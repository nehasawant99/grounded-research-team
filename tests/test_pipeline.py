import unittest

from research_team import Budget, BudgetExceeded, Memory, canonical_url, check_report, parse_plan


class TestResearchTeam(unittest.TestCase):
    def test_canonical_url_and_memory(self):
        u1 = "HTTP://WWW.Example.com/a/b/?utm_source=x&b=2&a=1#top"
        u2 = "https://example.com/a/b?a=1&b=2"
        self.assertEqual(canonical_url(u1), "https://example.com/a/b?a=1&b=2")
        self.assertEqual(canonical_url(u2), "https://example.com/a/b?a=1&b=2")

        mem = Memory()
        n1 = mem.add({"task_id": "T1", "agent": "r1", "claim": "c1", "quote": "Alpha   Beta", "url": u1})
        dup = mem.add({"task_id": "T1", "agent": "r1", "claim": "c1", "quote": "alpha beta", "url": u2})
        n2 = mem.add({"task_id": "T2", "agent": "r2", "claim": "c2", "quote": "Gamma Delta", "url": u2})

        self.assertEqual(n1, "N1")
        self.assertIsNone(dup)
        self.assertEqual(n2, "N2")
        self.assertEqual(len(mem.source_list()), 1)
        self.assertEqual(len(mem.notes_for("T1")), 1)

    def test_check_report_and_budget(self):
        sources = {"S1": {"quotes": ["Alpha beta gamma delta"]}}
        res = check_report("Alpha beta gamma delta. [S1]", sources, min_overlap=0.3)
        self.assertTrue(res["ok"])
        self.assertEqual(res["counts"]["ok"], 1)

        empty_res = check_report("# Heading Only", sources)
        self.assertFalse(empty_res["ok"])

        b = Budget(total_tokens=100, per_role={"researcher": 60}, max_calls=2)
        b.check("researcher:T1")
        b.charge("researcher:T1", 60)
        with self.assertRaises(BudgetExceeded) as ctx:
            b.check("researcher:T1")
        self.assertEqual(ctx.exception.scope, "agent")


if __name__ == "__main__":
    unittest.main()