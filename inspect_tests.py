with open("test_scheduler_comprehensive.py", "r", encoding="utf-8") as f:
    text = f.read()

for line in text.splitlines():
    if line.startswith("    def test_"):
        print(line)
