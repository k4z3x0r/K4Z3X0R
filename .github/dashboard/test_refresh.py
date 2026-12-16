import unittest
from datetime import datetime
from unittest.mock import patch

import refresh as d


class DashboardTest(unittest.TestCase):
    def test_versions(self):
        def release(name, date, preview=False, draft=False):
            return dict(tag_name=name, published_at=date, prerelease=preview,
                        draft=draft, assets=[{"download_count": 2}])
        self.assertEqual(d.releases([release("old", "01"), release("new", "03"),
                                     release("preview", "04", True), release("draft", "05", False, True)]),
                         ("new", "preview", 6))
        self.assertEqual(d.releases([release("old", "01", True), release("new", "02")]),
                         ("new", None, 4))
        self.assertEqual(d.releases([]), (None, None, 0))

    def test_history(self):
        history = {"2026-12-14": {"K4Z3X0R": [1, 15]}}
        now = datetime(2026, 12, 15, tzinfo=d.TZ)
        row = dict(name="K4Z3X0R", url="u", ci="c", date="2026-12-14T20:00:00Z", stars=3,
                   downloads=14, stable=None, preview=None, issues=0, pulls=1, status="success", alerts=[])
        block = d.section([row], history, now)
        self.assertEqual(block, d.section([row], history, now))
        self.assertIn("3 (+2) | 14 (-1) | 15/12", block)
        self.assertEqual(d.replace_block("a" + block + "b", "new"), "anewb")
        for text in ("", d.START, d.END + d.START, block * 2):
            with self.assertRaises(ValueError):
                d.replace_block(text, "new")

    def test_trends_do_not_invent_samples(self):
        row = {"name": "K4Z3X0R"}
        history = {"2026-12-01": {"K4Z3X0R": [3, 12]}, "2026-12-02": {}}
        self.assertEqual(d.trends([row], history, "2026-12-02"), [])
        history["2026-12-03"] = {"K4Z3X0R": [4, 10, 2, 1, 0, 0]}
        lines = d.trends([row], history, "2026-12-03")
        self.assertIn("▁█", lines[-2])
        self.assertIn("12 → 10 (-2)", lines[-1])
        self.assertEqual(d.sparkline([5, 5, 5]), "▄▄▄")

    def test_release_time_and_open_bugs(self):
        row = dict(name="K4Z3X0R", url="u", ci="c", date="2026-12-14T20:00:00Z", stars=3,
                   downloads=14, stable=None, preview=None, issues=2, pulls=1, status="success", alerts=[],
                   bugs=1, failures=2, latest=[("2026-12-14T20:00:00Z", "v1/dev", True)])
        block = d.section([row], {}, datetime(2026, 12, 15, tzinfo=d.TZ))
        self.assertIn("1 vấn đề đang mở có nhãn", block)
        self.assertIn("15/12/2026 · Hồ sơ", block)
        self.assertIn("/tag/v1%2Fdev", block)
        self.assertIn("2 lượt kiểm tra thất bại", block)

    def test_latest_conclusive_run(self):
        jobs = [dict(workflow_id=i, conclusion=c) for i, c in
                [(1, "success"), (1, "failure"), (2, None), (2, "failure"), (3, "cancelled")]]
        self.assertEqual(list(d.failed_jobs(jobs)), [jobs[3]])

    def test_provenance(self):
        dep = {"uri": "git+https://github.com/k4z3x0r/kazexor-patches@refs/heads/dev",
               "digest": {"gitCommit": "source"}}
        proof = {"verificationResult": {"statement": {
            "subject": [{"digest": {"sha256": "expected"}}],
            "predicate": {"buildDefinition": {"resolvedDependencies": [dep]}}}}}
        self.assertTrue(d.android.matches([proof], "dev", "expected", "source"))
        for args in (("main", "expected", "source"), ("dev", "wrong", "source"),
                     ("dev", "expected", "other")):
            self.assertFalse(d.android.matches([proof], *args))

    def test_pr_checks_use_current_sha_and_trusted_check(self):
        sha = "a" * 40
        check = dict(id=8, name="CodeQL", conclusion="failure", output={"annotations_count": 5},
                     app={"slug": "github-advanced-security"})
        other = dict(check, id=9, conclusion="success", app={"slug": "other"})
        for state, label in (("failure", "5 cảnh báo"), ("success", None), ("neutral", "chưa có kết luận"),
                             ("cancelled", "chưa hoàn tất"), (None, "chưa có kết luận")):
            runs = [check, other, dict(check, id=10, conclusion=state)]
            with patch.object(d, "api", side_effect=[{"head": {"sha": sha}}, {"check_runs": runs}]) as api:
                alert = d.pr_codeql("base", "kazexor-patches", 237)
                self.assertIn(f"/commits/{sha}/", api.call_args.args[0])
                if label:
                    self.assertIn(label, alert)
                    self.assertIn("/runs/10", alert)
                else:
                    self.assertIsNone(alert)

    def test_pr_without_applicable_check(self):
        sha = "c" * 40
        other = dict(name="CodeQL", id=33, app={"slug": "github-advanced-security"},
                     pull_requests=[{"number": 238}], conclusion="success")
        for checks in ([], [other], [dict(other, pull_requests=[], conclusion="skipped")]):
            with patch.object(d, "api", side_effect=[{"head": {"sha": sha}}, {"check_runs": checks}]):
                alert = d.pr_codeql("base", "kazexor-patches", 237)
                self.assertIn("chưa có kết quả", alert)
                self.assertIn("cccccccc", alert)
                self.assertIn("/pull/237/checks", alert)
        with patch.object(d, "api", side_effect=[{"head": {"sha": sha}}, {"check_runs": []}]):
            self.assertIsNone(d.pr_codeql("base", "K4Z3X0R", 88))

    def test_pr_result_takes_precedence_over_another_pr_on_same_sha(self):
        sha = "d" * 40
        check = dict(name="CodeQL", id=33, app={"slug": "github-advanced-security"},
                     pull_requests=[{"number": 237}], conclusion="failure", output={"annotations_count": 2})
        checks = [check, dict(check, id=34, pull_requests=[{"number": 238}], conclusion="success")]
        with patch.object(d, "api", side_effect=[{"head": {"sha": sha}}, {"check_runs": checks}]):
            self.assertIn("2 cảnh báo", d.pr_codeql("base", "kazexor-patches", 237))

    def sample_rows(self):
        return [dict(name=name, url="https://github.com/k4z3x0r/" + name, ci="c",
                     date="2026-12-14T20:00:00Z", stars=4, downloads=17, stable="v1.0.0",
                     preview=None, issues=0, pulls=0, status="success", alerts=[])
                for name in d.REPOS]

    def test_short_profile_and_separate_report(self):
        rows = self.sample_rows()
        rows[0]["preview"] = "v1.1.0-dev.2"
        now = datetime(2026, 12, 17, 3, 41, tzinfo=d.TZ)
        original = "Hồ sơ<details>" + d.SUMMARY_START + "cũ" + d.SUMMARY_END + "</details>"
        report = "Thống kê" + d.START + d.END + "Ảnh"
        state = {}
        first, detail = d.update_documents(original, report, rows, state, now)
        self.assertIn("24 sao", detail)
        self.assertIn("102 lượt tải", detail)
        self.assertNotIn("lượt tải", first)
        self.assertIn("03:41 · 17/12/2026", first)
        self.assertIn("/tag/v1.1.0-dev.2", first)
        self.assertIn("NguyenNgocAnhTu/releases/tag/v1.0.0", first)
        self.assertEqual((first, detail), d.update_documents(first, detail, rows, state, now))
        self.assertEqual(len(state), 1)
        rows[0].update(stable="v1.1.0", preview=None)
        updated, table = d.update_documents(first, detail, rows, state, now)
        self.assertNotIn("dev.2", updated + table)
        self.assertTrue(updated.startswith("Hồ sơ<details>"))
        self.assertTrue(updated.endswith("</details>"))
        self.assertTrue(table.startswith("Thống kê"))
        self.assertTrue(table.endswith("Ảnh"))

    def test_reject_incomplete_snapshot_and_bad_boundaries(self):
        rows = self.sample_rows()
        now = datetime(2026, 12, 17, tzinfo=d.TZ)
        with self.assertRaises(ValueError):
            d.featured(rows[:-1], now)
        with self.assertRaises(ValueError):
            d.featured(rows + [rows[0]], now)
        for raw in (d.START + d.END, d.SUMMARY_START + d.START + d.SUMMARY_END + d.END,
                    d.SUMMARY_START * 2 + d.SUMMARY_END + d.START + d.END):
            hist = {}
            with self.assertRaises(ValueError):
                d.update_documents(raw, d.START + d.END, rows, hist, now)
            self.assertEqual(hist, {})

        for bad in ("", d.END + d.START, d.START * 2 + d.END, d.SUMMARY_START + d.START + d.END):
            with self.assertRaises(ValueError):
                d.update_documents(d.SUMMARY_START + d.SUMMARY_END, bad, rows, {}, now)

    def test_safe_release_label(self):
        rows = self.sample_rows()
        rows[0]["stable"] = "v7](bad)/tag"
        output = d.featured(rows, datetime(2026, 12, 17, tzinfo=d.TZ))
        self.assertNotIn("](bad)", output)
        self.assertIn("v7%5D%28bad%29%2Ftag", output)

    def test_schedule_skips_clock_only_edits(self):
        before = "Đồng bộ lúc **03:11 · 17/12**\nCập nhật lúc 03:11 ngày 17/12\n123 sao"
        after = before.replace("03:11", "03:41")
        self.assertTrue(d.same_snapshot(before, after))
        self.assertFalse(d.same_snapshot(before, after.replace("123 sao", "124 sao")))
        self.assertFalse(d.same_snapshot(before, after.replace("17/12", "18/12")))

    def test_pagination(self):
        with patch.object(d, "api", side_effect=[list(range(100)), [100]]):
            self.assertEqual(list(d.pages("releases")), list(range(101)))


if __name__ == "__main__":
    unittest.main()
