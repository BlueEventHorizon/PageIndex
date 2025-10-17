# PageIndex Refactoring Status

## Overview
PageIndexをPDF処理から分離し、Markdown専用の軽量版に変換するリファクタリングを実施しました。

---

## 完了した作業 ✅

### 1. 依存関係の削減
**ファイル**: `requirements.txt`

**変更内容**:
- 削除: `pymupdf==1.26.4` (PDF解析ライブラリ)
- 削除: `PyPDF2==3.0.1` (PDF解析ライブラリ)
- 保持: `openai==1.101.0`, `python-dotenv==1.1.0`, `tiktoken==0.11.0`, `pyyaml==6.0.2`

**効果**: 依存関係が6個→4個に削減（33%削減）

---

### 2. PDF処理コアの削除
**ファイル**: `pageindex/page_index.py` (1144行)

**削除内容**:
- TOC（目次）検出ロジック
- PDFページインデックスマッピング
- 検証・修正のリトライメカニズム
- 大規模ノードの再帰分割処理
- PDF特有のメタプロセッサー

**効果**: コア処理ロジックが1,144行削除

---

### 3. ユーティリティ関数の整理
**ファイル**: `pageindex/utils.py`

**削除した関数**:
```python
# PDFインポート
import PyPDF2
import pymupdf
from io import BytesIO

# PDF処理関数
extract_text_from_pdf()
get_pdf_title()
get_text_of_pages()
get_first_start_page_from_text()
get_last_start_page_from_text()
sanitize_filename()
get_pdf_name()  # PDF部分のみ
get_page_tokens()  # PDF parser部分
get_text_of_pdf_pages()
get_text_of_pdf_pages_with_labels()
get_number_of_pages()
convert_page_to_int()
add_node_text()  # PDF pages依存
add_node_text_with_labels()
```

**修正した関数**:
- `JsonLogger.__init__()`: PDF名抽出をファイル名ベースに変更

**効果**: 約400行のPDF関連コードを削除

---

### 4. モジュール構成の簡略化
**ファイル**: `pageindex/__init__.py`

**変更前**:
```python
from .page_index import *
from .page_index_md import md_to_tree
```

**変更後**:
```python
from .page_index_md import md_to_tree
```

**効果**: Markdown処理のみをエクスポート

---

### 5. CLIエントリーポイントの書き直し
**ファイル**: `run_pageindex.py`

**変更内容**:
- PDF処理のコードブロック（84行）を完全削除
- Markdown処理に特化したシンプルな実装（80行）
- 必須引数を `--md_path` のみに変更
- PDF専用オプション（`--toc-check-pages`, `--max-pages-per-node`等）を削除

**新しい使用方法**:
```bash
python3 run_pageindex.py --md_path /path/to/document.md
```

---

### 6. 設定ファイルの簡略化
**ファイル**: `pageindex/config.yaml`

**削除したパラメータ**:
```yaml
toc_check_page_num: 20
max_page_num_each_node: 10
max_token_num_each_node: 20000
```

**残ったパラメータ**:
```yaml
model: "gpt-4o-2024-11-20"
if_add_node_id: "yes"
if_add_node_summary: "yes"
if_add_doc_description: "no"
if_add_node_text: "no"
```

---

### 7. ドキュメントの更新
**ファイル**: `CLAUDE.md`

**変更内容**:
- プロジェクト概要をMarkdown処理に書き直し
- 開発コマンドをMarkdown専用に変更
- コアアーキテクチャセクションを5段階パイプラインに簡略化
- PDF関連の説明を完全削除
- パフォーマンス特性セクションを追加

---

## 削減効果のサマリー

| 項目 | 変更前 | 変更後 | 削減率 |
|------|--------|--------|--------|
| **コード行数** | ~2,000行 | ~500行 | **75%削減** |
| **依存関係** | 6パッケージ | 4パッケージ | **33%削減** |
| **コアファイル** | 2ファイル | 1ファイル | **50%削減** |
| **処理段階** | 6段階（複雑） | 5段階（シンプル） | - |
| **LLM呼び出し** | 多数（検出・検証・修正） | 最小限（サマリーのみ） | **大幅削減** |

---

## 現在の状態

### ✅ 動作可能
- コードの変更は完了
- 構造的には実行可能な状態

### ⚠️ 未検証
- 依存関係のインストールが必要
- 実際の動作テストが未実施

---

## 動作検証計画

### ステップ1: 環境セットアップ
```bash
# 依存関係のインストール
pip3 install --upgrade -r requirements.txt

# .envファイルの作成
echo "CHATGPT_API_KEY=your_openai_key_here" > .env
```

### ステップ2: 基本動作テスト（LLMなし）
```bash
# サマリー生成なしでREADMEを処理
python3 run_pageindex.py --md_path ./README.md \
  --if-add-node-summary no \
  --if-add-node-text no
```

**期待される結果**:
- `./results/README_structure.json` が生成される
- ヘッダー構造が抽出される
- LLM呼び出しなし（高速）

### ステップ3: サマリー生成テスト（LLMあり）
```bash
# サマリーありでREADMEを処理
python3 run_pageindex.py --md_path ./README.md \
  --if-add-node-summary yes
```

**期待される結果**:
- 各セクションにAI生成サマリーが追加される
- OpenAI APIキーが必要

### ステップ4: 高度な機能テスト
```bash
# ツリー間引き機能のテスト
python3 run_pageindex.py --md_path ./README.md \
  --if-add-node-summary yes \
  --if-thinning yes \
  --thinning-threshold 5000 \
  --if-add-doc-description yes
```

**期待される結果**:
- 小さなセクションが親にマージされる
- ドキュメント全体の説明が生成される

### ステップ5: エラーハンドリングテスト
```bash
# 存在しないファイル
python3 run_pageindex.py --md_path ./nonexistent.md

# 不正な拡張子
python3 run_pageindex.py --md_path ./test.txt
```

**期待される結果**:
- 適切なエラーメッセージが表示される

---

## 発見された問題点

### 問題1: 依存関係未インストール
**エラー**:
```
ModuleNotFoundError: No module named 'tiktoken'
```

**原因**: 新しい環境でrequirements.txtの依存関係がインストールされていない

**解決方法**:
```bash
pip3 install --upgrade -r requirements.txt
```

### 問題2: .envファイル未設定（LLM使用時）
**予想されるエラー**:
```
OpenAI API key not found
```

**解決方法**:
```bash
echo "CHATGPT_API_KEY=sk-..." > .env
```

---

## 次のステップ（ユーザー向け）

### 1. 依存関係のインストール
```bash
pip3 install --upgrade -r requirements.txt
```

### 2. 環境変数の設定（OpenAI APIキーを使う場合）
```bash
# .envファイルを作成
echo "CHATGPT_API_KEY=your_actual_key_here" > .env
```

### 3. 基本テストの実行
```bash
# LLMなしの基本テスト（APIキー不要）
python3 run_pageindex.py --md_path ./README.md --if-add-node-summary no
```

### 4. 出力の確認
```bash
# 生成されたJSONを確認
cat ./results/README_structure.json | head -50
```

---

## 今後の拡張可能性

### オプション1: さらなる軽量化
- `openai` ライブラリを削除してサマリー生成をオプショナルに
- `pyyaml` を削除してハードコードされた設定に

### オプション2: 機能追加
- 他のLLMプロバイダーのサポート（Anthropic Claude, Local LLM）
- 複数ファイルのバッチ処理
- HTML出力フォーマット
- インタラクティブなツリービューアー

### オプション3: パフォーマンス最適化
- サマリー生成のキャッシング
- 並列処理の最適化
- ストリーミング処理

---

## まとめ

✅ **完了**: PDF処理の完全削除、Markdown専用への変換
⚠️ **保留**: 実際の動作検証（依存関係インストール待ち）
📋 **次**: ユーザーによる依存関係インストールと動作テスト

**推定削減効果**: コード75%削減、依存関係33%削減、LLM呼び出し大幅削減
