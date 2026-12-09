import tempfile, unittest
from pathlib import Path
from main import TaskStore, analyze_tasks

class TaskTrackerTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.store = TaskStore(Path(self.tmp.name)/"tasks.json")
    def tearDown(self): self.tmp.cleanup()
    def test_add_and_persist(self):
        t=self.store.add("Read chapter","Study","High","2026-12-20")
        self.assertEqual(t["id"],1)
        self.assertEqual(TaskStore(self.store.path).tasks[0]["title"],"Read chapter")
    def test_update(self):
        t=self.store.add("Draft report","Work","Medium","2026-12-20")
        self.store.update(t["id"],priority="High")
        self.assertEqual(self.store.tasks[0]["priority"],"High")
    def test_delete(self):
        t=self.store.add("Clean desk","Personal","Low","2026-12-20")
        self.store.delete(t["id"]); self.assertEqual(self.store.tasks,[])
    def test_search_case_insensitive(self):
        self.store.add("Python revision","Study","High","2026-12-20")
        self.assertEqual(len(self.store.search("PYTHON")),1)
    def test_complete(self):
        t=self.store.add("Submit lab","Study","High","2026-12-20")
        self.store.complete(t["id"]); self.assertEqual(self.store.tasks[0]["status"],"Completed")
    def test_invalid_title(self):
        with self.assertRaises(ValueError):
            self.store.add(" ","Study","Low","2026-12-20")
    def test_invalid_category(self):
        with self.assertRaises(ValueError):
            self.store.add("Task","Invalid","Low","2026-12-20")
    def test_invalid_date(self):
        with self.assertRaises(ValueError):
            self.store.add("Task","Study","Low","20-12-2026")
    def test_missing_id(self):
        with self.assertRaises(KeyError): self.store.delete(999)
    def test_empty_analysis(self):
        self.assertEqual(analyze_tasks([],Path(self.tmp.name)/"charts")["total_tasks"],0)

if __name__ == "__main__": unittest.main()
