"""Check the exact published patch, demonstrated order outcomes and commit locations."""

import ast
import json
import os
from pathlib import Path
import re
import runpy
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import unittest


SKILL = Path(__file__).resolve().parents[1] / "task-code-review"
GUIDE = SKILL / "references/examples/order-review.md"
ORDERS = SKILL / "references/examples/orders.py"
LOCATOR = SKILL / "scripts/locate_code.py"


class IsolatedTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix="review case ")
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.env = dict(os.environ, GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")
        for name in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE"):
            self.env.pop(name, None)

    def git(self, *args):
        return subprocess.check_output(
            ["git", "-c", "user.name=Fixture", "-c", "user.email=test@example.invalid", *args],
            cwd=self.root, env=self.env, text=True,
        ).strip()


class InterleavedWrite:
    """Let a separate price change commit just before the worker starts writing."""

    def __init__(self, db, change):
        self.db, self.change = db, change
        self.execute = db.execute

    def __enter__(self):
        self.change()
        return self.db.__enter__()

    def __exit__(self, *args):
        return self.db.__exit__(*args)


class ReviewExampleTests(IsolatedTest):
    def setUp(self):
        super().setUp()
        self.git("init", "-q")
        target = self.root / "orders.py"
        shutil.copyfile(ORDERS, target)
        self.before = runpy.run_path(str(target))
        patch, = re.findall(r"```diff\n(.*?)```", GUIDE.read_text(encoding="utf-8"), re.S)
        (self.root / "proposal.patch").write_text(patch, encoding="utf-8")
        self.git("apply", "--check", "proposal.patch")
        self.git("apply", "proposal.patch")
        self.after = runpy.run_path(str(target))

    def play(self, code, overlap=True, trace=None):
        path = self.root / "orders.db"
        worker = sqlite3.connect(path)
        editor = sqlite3.connect(path)
        try:
            with editor:
                editor.execute("DROP TABLE IF EXISTS orders")
                editor.execute(
                    "CREATE TABLE orders (id INTEGER PRIMARY KEY, units INTEGER, unit_price INTEGER, total INTEGER)"
                )
                # The unrelated order also awaits recalculation. Its total must stay 25.
                editor.executemany("INSERT INTO orders VALUES (?, ?, ?, ?)", [(7, 2, 40, 80), (8, 3, 10, 25)])

            def change():
                code["change_price"](editor, 7, 45)
                self.assertEqual(code["read_order"](editor, 7), (45, 90))

            if trace is not None:
                worker.set_trace_callback(lambda sql: trace.append(("refresh_total", sql.split()[0])))
                editor.set_trace_callback(lambda sql: trace.append(("change_price", sql.split()[0])))
            if overlap:
                code["refresh_total"](InterleavedWrite(worker, change), 7)
            else:
                code["refresh_total"](worker, 7)
                self.assertEqual(code["read_order"](editor, 7), (40, 80))
                change()
            worker.set_trace_callback(None)
            editor.set_trace_callback(None)
            first = code["read_order"](editor, 7)
            self.assertEqual(code["read_order"](editor, 8), (10, 25))
            code["refresh_total"](worker, 7)
            self.assertEqual(code["read_order"](editor, 8), (10, 25))
            return first, code["read_order"](editor, 7)
        finally:
            worker.close()
            editor.close()

    def test_same_interleaving_before_and_after_exact_patch(self):
        self.assertEqual(self.play(self.before), ((45, 80), (45, 90)))
        self.assertEqual(self.play(self.after), ((45, 90), (45, 90)))

    def test_reverse_order_and_retry(self):
        for code in (self.before, self.after):
            self.assertEqual(self.play(code, overlap=False), ((45, 90), (45, 90)))

    def test_diagram_writes_and_final_values_match_sqlite(self):
        figures = re.findall(r"```mermaid\n(.*?)```", GUIDE.read_text(encoding="utf-8"), re.S)
        self.assertEqual(len(figures), 2)
        for code, diagram in zip((self.before, self.after), figures):
            trace = []
            (_, total), _ = self.play(code, trace=trace)
            roles = dict(re.findall(r"participant (\w+) as (\w+)", diagram))
            steps = [(roles[src], roles[dst]) for src, dst in re.findall(r"(\w+)->>(\w+):", diagram)]
            self.assertEqual(len(steps), 3)
            # A self-step takes the order ID without issuing an early SELECT.
            first = steps[0]
            expected = [] if first[0] == first[1] else [(first[0], "SELECT")]
            for writer, table in steps[1:]:
                self.assertEqual(table, "orders")
                expected.extend((writer, command) for command in ("BEGIN", "UPDATE", "COMMIT"))
            # Exclude the test harness's own read-back after the price change.
            self.assertEqual([entry for entry in trace if entry != ("change_price", "SELECT")], expected)
            self.assertEqual(re.findall(r"Note over \w+: .*?(\d+) บาท", diagram), [str(total)])

    def test_guide_source_links_match_the_actual_functions(self):
        source = ORDERS.read_text(encoding="utf-8")
        functions = {f.name: f for f in ast.parse(source).body if isinstance(f, ast.FunctionDef)}
        links = re.findall(r"\[(\w+) บรรทัด [^\]]+\]\(orders.py#L(\d+)-L(\d+)\)", GUIDE.read_text(encoding="utf-8"))
        self.assertEqual({symbol for symbol, _, _ in links}, functions.keys())
        for symbol, start, end in links:
            func = functions[symbol]
            expected = func.body[0].lineno if symbol == "refresh_total" else func.lineno
            self.assertEqual((int(start), int(end)), (expected, func.end_lineno))


class LocationTests(IsolatedTest):
    old_file = "src/เดิม.py"
    new_file = "src/ราคา #1.py"

    def setUp(self):
        super().setUp()
        self.git("init", "-q")
        (self.root / "src").mkdir()
        old = self.root / self.old_file
        current = self.root / self.new_file
        old.write_bytes(b"# begin\r\nold = 4\r\nshared = 1\r\n# repeat\r\n# repeat\r\n# end\r\n")
        (self.root / "deleted.txt").write_text("old line\n")
        self.git("add", ".")
        self.git("commit", "-qm", "before")
        self.base = self.git("rev-parse", "HEAD")
        old.rename(current)
        current.write_bytes(current.read_bytes().replace(b"old = 4", b"new = 5\r\nextra = 6"))
        (self.root / "deleted.txt").unlink()
        (self.root / "added.txt").write_text("line one\nline two\n")
        (self.root / "binary").write_bytes(b"a\0b")
        self.git("add", "-A")
        self.git("commit", "-qm", "after")
        self.head = self.git("rev-parse", "HEAD")
        current.write_text("uncommitted changes\n")

    def locate(self, path, *args, stdin="", fail=False):
        call = subprocess.run([sys.executable, str(LOCATOR), self.head, path, *args],
                              cwd=self.root, env=self.env, capture_output=True, input=stdin, text=True)
        self.assertEqual(call.returncode, 2 if fail else 0, call.stderr)
        if fail:
            self.assertFalse(call.stdout)
            return call.stderr
        return json.loads(call.stdout)

    def test_verified_head_rename_multiline_and_encoded_link(self):
        result = self.locate(self.new_file, "--diff-base", self.base, "--inline", "--github", "example/demo",
                             stdin="new = 5\nextra = 6\n")
        self.assertEqual(result["changed_lines"], [2, 3])
        self.assertEqual((result["start"], result["end"]), (2, 3))
        self.assertEqual(result["url"], f"https://github.com/example/demo/blob/{self.head}/src/%E0%B8%A3%E0%B8%B2%E0%B8%84%E0%B8%B2%20%231.py#L2-L3")
        self.assertEqual((self.root / self.new_file).read_text(), "uncommitted changes\n")

    def test_left_side_and_deleted_or_added_files(self):
        left = ("--diff-base", self.base, "--inline", "--side", "LEFT")
        result = self.locate(self.old_file, *left, "--text", "old = 4")
        self.assertEqual((result["sha"], result["changed_lines"]), (self.base, [2]))
        self.assertEqual(self.locate("deleted.txt", *left, "--text", "old line")["changed_lines"], [1])
        self.assertEqual(self.locate("added.txt", "--diff-base", self.base, "--inline", "--text", "two")["changed_lines"], [2])

    def test_repeated_stale_and_unchanged_locations(self):
        self.assertIn("2 matches", self.locate(self.new_file, "--text", "# repeat", fail=True))
        self.assertEqual(self.locate(self.new_file, "--text", "# repeat", "--at", "6")["start"], 6)
        self.assertIn("0 matches", self.locate(self.new_file, "--at", "3", "--text", "shared", fail=True))
        self.assertIn("no changed line", self.locate(self.new_file, "--diff-base", self.base, "--inline",
                                                    "--text", "shared", fail=True))
        self.assertEqual(self.locate(self.new_file, "--text", "shared")["start"], 4)

    def test_rejects_bad_input_instead_of_guessing(self):
        for path, args in [
            ("../demo", ("--text", "old")),
            ("deleted.txt", ("--text", "old")),
            ("binary", ("--text", "a")),
            (self.new_file, ("--text", "new", "--side", "LEFT")),
            (self.new_file, ("--text", "new", "--github", "https://example.invalid")),
            (self.new_file, ("--text", "new", "--inline")),
            (self.new_file, ("--text", "uncommitted")),
            (self.new_file, ("--text", " ")),
        ]:
            with self.subTest(path=path, args=args):
                self.locate(path, *args, fail=True)
