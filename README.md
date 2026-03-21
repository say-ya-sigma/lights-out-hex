# Hexagonal Lights Out

各辺の長さが4（または任意）の六角形のライツアウトパズルのシミュレータと自動解法プログラム。

## 概要

ライツアウトは、ライトをオン/オフして全てのライトを消すことを目指すパズルゲームです。六角形版では、各マスは最大6つの隣接マスを持ちます。

## 機能

- **シミュレータ**: インタラクティブなCLIでゲームをプレイ
- **自動解法**: GF(2)上のガウス消去法を使用して最適解を計算
- **六角形グリッド**: Axial coordinatesを使用した効率的な六角形表現

## インストール

uvを使用してインストール:

```bash
uv pip install -e .
```

## 使用方法

### インタラクティブモード

```bash
python -m lights_out_hex
```

または:

```bash
lights-out-hex
```

### デモモード

```bash
lights-out-hex --demo
```

### コマンド一覧（インタラクティブモード）

- `<index>` - 指定したインデックスのマスを押す
- `r` - ボードをランダム化
- `s` - 解法を表示
- `a` - 自動で解法を適用
- `m` - 最小手数の解法を表示
- `i` - インデックス表示の切り替え
- `reset` - ボードをリセット
- `q` - 終了

## プログラム的な使用

```python
from lights_out_hex import LightsOutHex, LightsOutSolver

# ゲーム作成（各辺の長さ4）
game = LightsOutHex(side_length=4)

# ランダムな初期状態
game.randomize()

# 解法を計算
solver = LightsOutSolver(game)
solution = solver.get_min_solution()

# 解法を適用
for idx in solution:
    game.press(idx)

# クリアチェック
print(game.is_solved())  # True
```

## 技術的詳細

### 六角形グリッド

Axial coordinates (q, r) を使用。各辺の長さが `n` の場合、総マス数は:

```
1 + 6 + 12 + ... + 6(n-1) = 3n(n-1) + 1
```

例: n=4 の場合、37マス

### 解法アルゴリズム

GF(2)（ガロア体、2元体）上での線形代数を使用:

1. 状態遷移行列を構築
2. ガウス消去法で方程式 Ax = b を解く
3. 零空間を計算して全ての解法を列挙
4. 最小手数の解法を選択

## ライセンス

MIT
