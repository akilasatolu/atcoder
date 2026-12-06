"""サンプルケースで解答をテストする。

使い方: python3 scripts/test.py abc107 b
        python3 scripts/test.py sandbox   # sandbox/ の main.py と tests/

contests/<コンテスト>/<問題>/tests/ に置いた
sample-1.in と sample-1.out のような組を順に実行する。
"""
import argparse
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def normalize(text):
    """行末の空白と末尾の空行の違いは無視する。"""
    return "\n".join(line.rstrip() for line in text.splitlines()).rstrip("\n")


def run_case(source, in_file, timeout):
    """1ケースを実行して、成功したら True を返す。"""
    name = in_file.stem
    out_file = in_file.with_suffix(".out")
    if not out_file.is_file():
        print(f"[NG ] {name}: {out_file.name} がありません")
        return False

    try:
        result = subprocess.run(
            [sys.executable, str(source)],
            input=in_file.read_bytes(),
            capture_output=True,
            timeout=timeout,
        )
    except subprocess.TimeoutExpired:
        print(f"[TLE] {name}: {timeout}秒を超えました")
        return False

    actual = result.stdout.decode(errors="replace")
    if result.returncode != 0:
        print(f"[RE ] {name}")
        print(result.stderr.decode(errors="replace"))
        return False

    expected = out_file.read_text(encoding="utf-8")
    if normalize(actual) != normalize(expected):
        print(f"[WA ] {name}")
        print("--- 期待する出力 ---")
        print(normalize(expected))
        print("--- 実際の出力 ---")
        print(normalize(actual))
        return False

    print(f"[AC ] {name}")
    return True


def main():
    parser = argparse.ArgumentParser(description="サンプルケースで解答をテストする")
    parser.add_argument("contest", help="例: abc107、sandbox")
    parser.add_argument("problem", nargs="?", help="例: b(sandbox のときは不要)")
    parser.add_argument("--timeout", type=float, default=2.0, help="制限時間(秒)")
    args = parser.parse_args()

    if args.contest == "sandbox":
        if args.problem is not None:
            parser.error("sandbox では問題を指定しません")
        problem_dir = ROOT / "sandbox"
    elif args.problem is None:
        parser.error("問題を指定してください")
    else:
        problem_dir = ROOT / "contests" / args.contest / args.problem
    source = problem_dir / "main.py"
    if not source.is_file():
        sys.exit(f"解答がありません: {source}")

    cases = sorted((problem_dir / "tests").glob("*.in"))
    if not cases:
        sys.exit(f"テストケースがありません: {problem_dir / 'tests'}")

    results = [run_case(source, case, args.timeout) for case in cases]
    print(f"\n{sum(results)}/{len(results)} 件成功")
    sys.exit(0 if all(results) else 1)


if __name__ == "__main__":
    main()
