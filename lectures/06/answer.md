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
MCPは、エージェントと外部ツール・外部データを標準化された形で接続する仕組みで、Web取得などのMCPツールを利用すれば、回答時点の外部情報を参照し、出典URLを提示できる。ただし、最新性・正確性・引用の保証はMCP自体ではなく、接続するツール、情報源、取得結果の検証に依存する。
MCPサーバーを利用する際は、提供元の信頼性だけでなく、アクセス可能なデータ、実行可能な操作、外部への情報送信、既定の動作を確認する必要がある。特に、最小権限、許可リスト、読み取りと書き込みの分離、人間による確認が重要である。

## 宿題

- 取り組んだレベル：基礎 / 実装 / 発展
実装
- やったこと：
make_quizのMCPサーバー追加と存在しない回に対するメッセージ回答
詳細はspecification.md参照
- 結果：
ツール一覧でmake_quizを使用可能なことを確認、クイズの出力を確認。
[glossary_make_quiz]
引数: {"lecture": {"title": "Lecture", "type": "integer"}}
--trace "第99回のクイズを作って"：
[tool call]   glossary_make_quiz({'lecture': 99})
[tool return] glossary_make_quiz -> 第99回は存在しない回です。指定できる回は第1回, 第2回, 第3回, 第4回, 第5回, 第6回です。
- 気づき・疑問：
ツールを不特定多数に公開する場合は、正常系だけでなく、範囲外・権限不足・不正な入力・外部サービスの失敗を想定して戻り値と制御フローを設計する必要がある。if 文による入力制限は重要だが、それだけでなく、権限管理、監査ログ、タイムアウト、テストを含む多層防御が必要である。