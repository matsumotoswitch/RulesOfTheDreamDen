# RulesOfTheDreamDen

《夢の巣のルール》―― Magic: The Gathering の総合ルール（Comprehensive
Rules）が、版を重ねてどう変わってきたかをたどるためのプロジェクトです。

名前は《夢の巣のルールス》（Lurrus of the Dream-Den）のかけ言葉で、
ルールスの席に「ルール」が座っています。

## 何をするものか

- 総合ルールの各版について、施行日・版の系譜・変更点の要約を整理する
- 転換点（第6版の大改訂、マナ・バーン廃止、ロンドン・マリガン等）を
  日本語で読める年表にする
- 項番ごとの変遷（付け替えを含む）を追えるようにする

設計の詳細は [docs/design-memo.md](docs/design-memo.md) を参照。

## このリポジトリに入っているもの／いないもの

入っているもの:

- `docs/` ― 設計メモ、棚卸し・検証レポート
- `tools/` ― 原文の取得スクリプト、混入チェック
- `data/manifests/` ― 版の目録（施行日・sha256・取得元のみ）

入っていないもの:

- **総合ルールの原文と日本語訳そのもの。** 正文の著作権は
  Wizards of the Coast に、日本語訳の権利は翻訳者（mjmj.info さん等）に
  あります。本リポジトリは要約・解説・メタデータのみを公開し、
  原文は各利用者が自分の手元に取得する形を取ります。
  取得は `tools/` のスクリプトで再現でき、目録の sha256 で
  同じ版を手に入れたことを検証できます。
- 原文の置き場所は `data-private/`（.gitignore 済み）です。
  誤ってコミットしないよう、pre-commit フックと CI
  （`tools/check_no_originals.py`）で二重に検査しています。
  クローンしたら一度だけ次を実行してください。

  ```
  git config core.hooksPath .githooks
  ```

## 現在の状態

- 設計メモと棚卸し（フェーズ0）が完了し、取り込み・類似度
  マッチングの試作で技術的な見通しが立った段階です
- 原文ミラーは手元に確保済み（英語137版・1997〜2026、
  日本語訳663ファイル・1999〜2023）。詳細は
  [docs/collect-report.md](docs/collect-report.md)

## 著作権・出典について

本プロジェクトは非公式のファンプロジェクトであり、
Wizards of the Coast とは関係ありません。
Magic: The Gathering および総合ルールの正文は
Wizards of the Coast の著作物です。
日本語訳の保管庫として mjmj.info さん、英語版アーカイブとして
Academy Ruins および Petr Hudeček さんの Old Magic Rules を
参照しています。各版の出典は目録に記録しています。
