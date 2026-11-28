# 第6回 解答

## 演習

- STEP 1 のツールの名前：
glossary_search_glossary
- STEP 2 の [tool call]：
[tool call]   glossary_search_glossary({'query': '3レベル'})
[tool return] glossary_search_glossary -> [{"term": "宿題の3レベル", "lecture": 1, "definition": "AIE2026の宿題の構成。「基礎（講義内容の確認）」「実装（自分でコードを書く）」「発展（調査や試行）」の3段階があり、どれか1つに取り組…
[usage] 入力 715 tokens / 出力 165 tokens / モデル応答 2 回
- STEP 3 の [tool call]：
[tool call]   fetch_fetch({'url': 'https://modelcontextprotocol.io/'})
[tool return] fetch_fetch -> Contents of https://modelcontextprotocol.io/:
> ## Documentation Index
> Fetch the complete documentation index at: http…
[usage] 入力 2,230 tokens / 出力 105 tokens / モデル応答 2 回
- STEP 4 の [tool call]：
[tool call]   aws_aws___search_documentation({'topics': ['general'], 'search_phrase': 'Amazon S3 バージョニング 概要'})
[tool return] aws_aws___search_documentation -> {'content': {'result': [{'rank_order': 1, 'title': 'querying-aws-s3', 'skill_description': 'Queries S3 object metadata, …
[tool call]   aws_aws___search_documentation({'topics': ['general'], 'search_phrase': 'Using versioning in S3 buckets'})
[tool return] aws_aws___search_documentation -> {'content': {'result': [{'rank_order': 1, 'title': 'What is Amazon S3?', 'context': '### S3 Versioning\n\nYou can use S3…
[usage] 入力 11,153 tokens / 出力 141 tokens / モデル応答 3 回
- 気づき・疑問：
MCPを使用することで、URLの最新情報を引用して回答を出力できる。
情報のアップデートが頻繁なURLを参照すると、手間をかけずに常に新鮮な可能になると感じた。
MCPサーバーは悪用された場合に気づきにくい構造から、信頼できるものに限って利用する必要がある。

## 宿題

<!-- 基礎・実装・発展のどれか1つに取り組めば完了です。 -->

- 取り組んだレベル：基礎 / 実装 / 発展
実装
- やったこと：
実装
1. make_quizのMCPサーバー実装
2. 存在しない回に対するメッセージ回答
検証
1. 単体テスト
2. MCP公開確認
3. 実際の `--trace` 確認
- 結果：
ツール一覧：
[glossary_make_quiz]
引数: {"lecture": {"title": "Lecture", "type": "integer"}}
--trace "第99回のクイズを作って"：
[tool call]   glossary_make_quiz({'lecture': 99})
[tool return] glossary_make_quiz -> 第99回は存在しない回です。指定できる回は第1回, 第2回, 第3回, 第4回, 第5回, 第6回です。
- 気づき・疑問：
