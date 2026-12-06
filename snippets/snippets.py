# コピペ用のスニペット集。必要な部分だけ解答にコピーして使う。
# このファイルは実行しない。


# ---- 再帰の深さの上限を変える ----
import sys
sys.setrecursionlimit(10**6)


# ---- PyPy: 再帰関数の最適化 ----
import pypyjit

# 再帰関数のインライン化を止める
pypyjit.set_param(inlining=0)

# 設定を初期値に戻す
# pypyjit.set_param("default")


# ---- 入力を速く読む ----
import sys
input = sys.stdin.readline
