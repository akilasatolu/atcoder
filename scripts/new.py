"""問題のフォルダを作り、サンプルケースを取得する。

使い方: python3 scripts/new.py abc107 b   # 1問
        python3 scripts/new.py abc107     # 全問題

contests/<コンテスト>/<問題>/ に main.py と tests/ を作る。
既にある main.py は上書きしない。
ログインはしないので、開催中のコンテストのサンプルは取得できない。
"""
import argparse
import re
import shutil
import sys
import time
import urllib.error
import urllib.request
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HEADING = re.compile(r"^(入力例|出力例)\s*(\d+)$")


class SampleParser(HTMLParser):
    """「入力例 N」「出力例 N」の見出しの直後にある pre を集める。"""

    def __init__(self):
        super().__init__()
        self.samples = {}  # {(番号, "in" か "out"): 本文}
        self._heading = None  # 読み取り中の h3
        self._key = None  # 次の pre が対応するサンプル
        self._pre = None  # 読み取り中の pre

    def handle_starttag(self, tag, attrs):
        if tag == "h3":
            self._heading = []
        elif tag == "pre" and self._key is not None:
            self._pre = []

    def handle_endtag(self, tag):
        if tag == "h3" and self._heading is not None:
            match = HEADING.match("".join(self._heading).strip())
            self._key = None
            if match:
                kind = "in" if match.group(1) == "入力例" else "out"
                self._key = (int(match.group(2)), kind)
            self._heading = None
        elif tag == "pre" and self._pre is not None:
            text = "".join(self._pre).replace("\r\n", "\n").strip("\n")
            self.samples[self._key] = text + "\n"
            self._pre = None
            self._key = None

    def handle_data(self, data):
        if self._heading is not None:
            self._heading.append(data)
        elif self._pre is not None:
            self._pre.append(data)


class TaskListParser(HTMLParser):
    """問題一覧ページから、問題の記号とパスを集める。"""

    def __init__(self, contest):
        super().__init__()
        self.tasks = {}  # {パス: 記号}
        self._prefix = f"/contests/{contest}/tasks/"
        self._path = None  # 読み取り中のリンク先
        self._text = []

    def handle_starttag(self, tag, attrs):
        href = dict(attrs).get("href") or ""
        if tag == "a" and href.startswith(self._prefix):
            self._path = href
            self._text = []

    def handle_endtag(self, tag):
        if tag == "a" and self._path is not None:
            # 同じ問題へのリンクは記号と問題名の2つあり、先に出るのが記号
            self.tasks.setdefault(self._path, "".join(self._text).strip())
            self._path = None

    def handle_data(self, data):
        if self._path is not None:
            self._text.append(data)


def parse_tasks(html, contest):
    """[(問題名, URL), ...] を返す。問題名は記号を小文字にしたもの。"""
    parser = TaskListParser(contest)
    parser.feed(html)
    parser.close()
    return [
        (label.lower(), f"https://atcoder.jp{path}")
        for path, label in parser.tasks.items()
        if re.fullmatch(r"[A-Za-z0-9]+", label)
    ]


def parse_samples(html):
    """[(番号, 入力, 出力), ...] を返す。"""
    parser = SampleParser()
    parser.feed(html)
    parser.close()
    found = parser.samples
    numbers = sorted({number for number, _ in found})
    return [
        (n, found[(n, "in")], found[(n, "out")])
        for n in numbers
        if (n, "in") in found and (n, "out") in found
    ]


def fetch(url):
    request = urllib.request.Request(url, headers={"User-Agent": "atcoder-sample-fetcher"})
    with urllib.request.urlopen(request, timeout=10) as response:
        return response.read().decode("utf-8")


def create_problem(contest, problem, url):
    """1問分のフォルダを作ってサンプルを保存する。成功したら True を返す。"""
    problem_dir = ROOT / "contests" / contest / problem
    problem_dir.mkdir(parents=True, exist_ok=True)

    source = problem_dir / "main.py"
    if source.exists():
        print(f"そのまま残します: {source.relative_to(ROOT)}")
    else:
        shutil.copyfile(ROOT / "templates" / "main.py", source)
        print(f"作成しました: {source.relative_to(ROOT)}")

    try:
        samples = parse_samples(fetch(url))
    except (urllib.error.URLError, TimeoutError, ValueError) as error:
        print(f"サンプルを取得できませんでした: {url}\n{error}", file=sys.stderr)
        return False
    if not samples:
        print(f"サンプルが見つかりませんでした: {url}", file=sys.stderr)
        return False

    tests_dir = problem_dir / "tests"
    tests_dir.mkdir(exist_ok=True)
    for number, input_text, output_text in samples:
        (tests_dir / f"sample-{number}.in").write_text(input_text, encoding="utf-8")
        (tests_dir / f"sample-{number}.out").write_text(output_text, encoding="utf-8")
    print(f"サンプルを {len(samples)} 件保存しました: {tests_dir.relative_to(ROOT)}")
    return True


def create_contest(contest):
    """全問題を作る。すべて成功したら True を返す。"""
    url = f"https://atcoder.jp/contests/{contest}/tasks"
    try:
        tasks = parse_tasks(fetch(url), contest)
    except (urllib.error.URLError, TimeoutError, ValueError) as error:
        sys.exit(f"問題一覧を取得できませんでした: {url}\n{error}")
    if not tasks:
        sys.exit(f"問題が見つかりませんでした: {url}")

    failed = []
    for problem, task_url in tasks:
        time.sleep(1)  # サーバーに負荷をかけないように間隔を空ける
        if not create_problem(contest, problem, task_url):
            failed.append(problem)

    print(f"\n{len(tasks) - len(failed)}/{len(tasks)} 問を取得しました")
    if failed:
        print(f"取得できなかった問題: {', '.join(failed)}")
    return not failed


def main():
    parser = argparse.ArgumentParser(description="問題のフォルダを作り、サンプルを取得する")
    parser.add_argument("contest", help="例: abc107")
    parser.add_argument("problem", nargs="?", help="例: b(省略すると全問題)")
    parser.add_argument("--url", help="問題ページの URL が規則と違う場合に指定する")
    args = parser.parse_args()

    for value in (args.contest, args.problem):
        if value is not None and not re.fullmatch(r"[A-Za-z0-9_-]+", value):
            sys.exit(f"名前に使えない文字があります: {value}")

    if args.problem is None:
        if args.url:
            parser.error("--url は問題を指定したときだけ使えます")
        ok = create_contest(args.contest)
    else:
        url = args.url or (
            f"https://atcoder.jp/contests/{args.contest}/tasks/{args.contest}_{args.problem}"
        )
        ok = create_problem(args.contest, args.problem, url)
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
