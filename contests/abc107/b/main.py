def main():
    H, W = map(int, input().split())
    grid = [list(input()) for _ in range(H)]

    for i in range(H):
        for j in range(W):
            if grid[i][j] == '#':
                break
        else:
            grid[i] = [False for _ in range(W)]

    for j in range(W):
        for i in range(H):
            if grid[i][j] == '#':
                break
        else:
            for i in range(H):
                grid[i][j] = False

    for i in range(H):
        for j in range(W):
            if grid[i][j]:
                print(grid[i][j], end='')
        if any(grid[i]):
            print()


    # H, W = map(int, input().split())
    # grid = [input() for _ in range(H)]

    # rows = [row for row in grid if '#' in row]         # 行を絞る
    # cols = [col for col in zip(*rows) if '#' in col]   # 列を絞る

    # for row in zip(*cols):                             # 行の向きに戻す
    #     print(''.join(row))


if __name__ == "__main__":
    main()
