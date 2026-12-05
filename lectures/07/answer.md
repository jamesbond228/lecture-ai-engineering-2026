# 第7回 解答

## 演習

<!-- アカウント ID・メールアドレス・トークン・パスワード・画面の URL は書かないでください。`aws sts get-caller-identity` の `Arn` にはメールアドレスが含まれるので貼りません。plan は、problem.md の STEP 3 の手順 5 のコマンド（`terraform show -no-color day7.tfplan | sed ...`）の結果から貼ります。終わらなかった STEP は、空欄のままでかまいません。 -->

- STEP 3 の plan の最後の行：
Plan: 36 to add, 0 to change, 0 to destroy.
- STEP 3 の plan のうち、`aws_lambda_function.chat` のブロック（`# aws_lambda_function.chat will be created` の行から、対応する `}` まで）：

```text
 # aws_lambda_function.chat will be created
  + resource "aws_lambda_function" "chat" {
      + architectures                  = (known after apply)
      + arn                            = (known after apply)
      + code_sha256                    = (known after apply)
      + filename                       = "./.build/chat_lambda.zip"
      + function_name                  = "simplechat-chat"
      + handler                        = "index.lambda_handler"
      + id                             = (known after apply)
      + invoke_arn                     = (known after apply)
      + last_modified                  = (known after apply)
      + memory_size                    = 128
      + package_type                   = "Zip"
      + publish                        = false
      + qualified_arn                  = (known after apply)
      + qualified_invoke_arn           = (known after apply)
      + region                         = "us-east-1"
      + reserved_concurrent_executions = -1
      + response_streaming_invoke_arn  = (known after apply)
      + role                           = (known after apply)
      + runtime                        = "python3.14"
      + signing_job_arn                = (known after apply)
      + signing_profile_version_arn    = (known after apply)
      + skip_destroy                   = false
      + source_code_hash               = "brxEawySDbKyPxuBaYHMWxOTTst568fAsfmeVyulcu0="
      + source_code_size               = (known after apply)
      + tags_all                       = {
          + "Environment" = "Dev"
          + "ManagedBy"   = "Terraform"
          + "Project"     = "simplechat"
        }
      + timeout                        = 30
      + version                        = (known after apply)

      + environment {
          + variables = {
              + "MODEL_ID"                = "us.amazon.nova-lite-v1:0"
              + "SHARED_BEDROCK_ROLE_ARN" = "arn:aws:iam::801829805030:role/simplechat-shared-bedrock"
            }
        }

      + ephemeral_storage (known after apply)

      + logging_config (known after apply)

      + tracing_config (known after apply)
    }
```
- STEP 4 の apply の最後の行：
Apply complete! Resources: 36 added, 0 changed, 0 destroyed.
- STEP 4 の `cloudfront_distribution_id`：
E2SFJV0PNVV8Q0
- STEP 5 のログイン前の API の結果（`curl` の 1 行目）：
HTTP/2 401 
- STEP 5 の Lambda のログ（STEP 5 の手順 7 のコマンドで表示された行）：
```text
amazon.nova-lite-v1:0
2026-12-05T02:56:10.452000+00:00 2026/12/05/[$LATEST]21a7e3dc48334ef1a990ab80a06fe546 Bedrock response: {"output": {"message": {"content": [{"text": "こんにちは！今日はどのようなお手伝いが必要ですか？何か質問や話したいことがあれば、いつでもどうぞ。😊"}], "role": "assistant"}}, "stopReason": "end_turn", "usage": {"inputTokens": 2, "outputTokens": 29, "totalTokens": 31, "cacheReadInputTokenCount": 0, "cacheWriteInputTokenCount": 0}}
2026-12-05T02:56:10.463000+00:00 2026/12/05/[$LATEST]21a7e3dc48334ef1a990ab80a06fe546 REPORT RequestId: fe77b228-7652-40be-9988-3a5e9521fa3a  Duration: 2619.67 ms    Billed Duration: 2897 ms        Memory Size: 128 MB   Max Memory Used: 90 MB  Init Duration: 276.71 ms
```
- 気づき・疑問：
codespaceで、AWSを開発・実装する手法を学んだ。認証・ログによってセキュリティや監視機能を簡便に付与できることを学んだ。小さく開発して、多数のコンテナを作ることで、将来の機能追加や保守がしやすくなる概念を学んだが、具体的な大きさをどのように設定すればよいか。開発を始める段階で、どのように仕様を設計するか気になった。Quriから、最初は責務のまとまりを保った小さな構成で始め、独立したデプロイ・スケール・障害隔離が必要になった境界から分割する、という概念を学んだ。

## 宿題

- どこまで進んだか：基礎 / 実装 / 発展1 / 発展2
発展1
- やったこと：
基礎の記録、月額試算を数パターンの前提で検証し、「こんにちは」を最初に入力した際に、フロンティアモデルが回答すると、どの程度コストが乗るか検証した。
lambda/index.pyの応答指示を追加前後で出力を検証した。
Gemini APIへつなぎ変えて出力の違いを検証した。
- 基礎の記録（動作・公開範囲・構成・月額試算。実装・発展1・発展2 は下の欄に書きます）：
| 記録すること | 書く内容 |
|---|---|
| 動作 | 2026-12-05 02:56:10 UTC に `amazon.nova-lite-v1:0` を使用。入力 2・出力 29・合計 31 トークン。実行時間 2,619.67 ms（課金対象 2,897 ms、初期化 276.71 ms）。 |
| 公開範囲 | 画面: `https://d3tszkfeuw7c19.cloudfront.net`（URL を知る人はログイン画面を開ける）。API: `POST https://ob4hdp6x11.execute-api.us-east-1.amazonaws.com/prod/chat`（Cognito 認証必須。ログインせずに呼ぶと 401）。画面からのサインアップは不可。`allowed_emails` に登録されたメールアドレスだけがログインでき、チャットを利用できる。 |
| 構成 | 演習で作成したアプリは、次のAWSリソースで構成される |
| アプリの役割 | AWSサービス | Terraform state上の主なリソース |
|---|---|---|
| 画面の配信 | Amazon CloudFront | `aws_cloudfront_distribution.website` |
| APIの入口 | Amazon API Gateway | `aws_api_gateway_rest_api.chatbot`、`aws_api_gateway_stage.prod` |
| APIの認証 | Amazon API Gateway Authorizer | `aws_api_gateway_authorizer.cognito` |
| 利用者の認証 | Amazon Cognito | `aws_cognito_user_pool.chatbot`、`aws_cognito_user_pool_client.chatbot` |
| 登録済み利用者 | Amazon Cognito | `aws_cognito_user.allowed[0]` |
| チャット処理 | AWS Lambda（Python） | `aws_lambda_function.chat` |
| LLMの推論 | Amazon Bedrock | Lambdaから呼び出す。対応するBedrockのリソースはstateにはない |
| 静的ファイルの保存 | Amazon S3 | `aws_s3_bucket.website` |
| Webファイル | Amazon S3 | `aws_s3_object.index_html`、`aws_s3_object.frontend[...]`、`aws_s3_object.config_js` |
| ログ | Amazon CloudWatch Logs | `aws_cloudwatch_log_group.chat_lambda` |
`terraform state list` の確認結果：
```text
data.archive_file.chat_lambda
data.aws_caller_identity.current
data.aws_cloudfront_cache_policy.caching_optimized
data.aws_cloudfront_response_headers_policy.security_headers
data.aws_iam_policy_document.chat_lambda_bedrock
data.aws_iam_policy_document.lambda_assume_role
data.aws_iam_policy_document.website_bucket
data.aws_region.current
aws_api_gateway_authorizer.cognito
aws_api_gateway_deployment.chatbot
aws_api_gateway_gateway_response.cors["DEFAULT_4XX"]
aws_api_gateway_gateway_response.cors["DEFAULT_5XX"]
aws_api_gateway_integration.chat_post
aws_api_gateway_integration.options["chat"]
aws_api_gateway_integration.options["root"]
aws_api_gateway_integration_response.options["chat"]
aws_api_gateway_integration_response.options["root"]
aws_api_gateway_method.chat_post
aws_api_gateway_method.options["chat"]
aws_api_gateway_method.options["root"]
aws_api_gateway_method_response.options["chat"]
aws_api_gateway_method_response.options["root"]
aws_api_gateway_resource.chat
aws_api_gateway_rest_api.chatbot
aws_api_gateway_stage.prod
aws_cloudfront_distribution.website
aws_cloudfront_origin_access_control.website
aws_cloudwatch_log_group.chat_lambda
aws_cognito_user.allowed[0]
aws_cognito_user_pool.chatbot
aws_cognito_user_pool_client.chatbot
aws_iam_role.chat_lambda
aws_iam_role_policy.chat_lambda_bedrock
aws_iam_role_policy_attachment.chat_lambda_basic
aws_lambda_function.chat
aws_lambda_permission.api_gateway
aws_s3_bucket.website
aws_s3_bucket_cors_configuration.website
aws_s3_bucket_policy.website
aws_s3_bucket_public_access_block.website
aws_s3_object.config_js
aws_s3_object.frontend["assets/index-CcxwEGk7.css"]
aws_s3_object.frontend["assets/index-Y9S7VBKr.js"]
aws_s3_object.index_html
```
| 月額試算 | 前提：利用者 100 人 × 1 日 1 回 × 20 日 = 月 2,000 回。STEP 5 のログの 1 回分（入力 2・出力 29 トークン）が毎回同じと仮定（合計で入力 4,000・出力 58,000 トークン）。`us.amazon.nova-lite-v1:0` のオンデマンド単価（米国東部・バージニア北部）は入力 $0.06／100 万トークン、出力 $0.24／100 万トークン（[Amazon Bedrock 料金ページ](https://aws.amazon.com/bedrock/pricing/)）。計算：2,000 ×（2 × $0.06 ÷ 1,000,000 ＋ 29 × $0.24 ÷ 1,000,000）= **$0.01416／月（約 $0.014）**。入力分 $0.00024、出力分 $0.01392。Bedrock の推論料金のみで、会話履歴による入力増加、ほかの AWS リソースの料金、税・為替は含まない。 |
| 月額試算 | 前提：利用者 12 億人 × 1 日 1 回 × 20 日 = 月 24,000,000,000 回。STEP 5 のログの 1 回分（入力 2・出力 29 トークン）を毎回同じと仮定（合計で入力 48,000,000,000・出力 696,000,000,000 トークン）。GPT-6.2 Astra Standard・Global Cross-region Inference のオンデマンド単価は入力 $8・出力 $40／100 万トークン。計算：24,000,000,000 ×（2 × $8 ÷ 1,000,000 ＋ 29 × $40 ÷ 1,000,000）= **$28,224,000／月**（入力分 $384,000、出力分 $27,840,000）。推論料金のみで、会話履歴による入力増加、ほかの AWS リソースの料金、税・為替は含まない。 |

- AI ツールを使った箇所と、自分で確かめた範囲：
AIツールを使った箇所は、基礎の記録の壁打ちとanswer.mdのtable成型、月額試算の推算。自分で確かめた範囲は、AWSのページ、Amazon Bedrock 料金ページの単価、月額試算の前提条件設。

- 気づき・疑問：
今回の前提では、フロンティアモデルに挨拶をすることで、かかるコストを試算した。入力トークンは比較的安価でも、億単位の人が使用すると、無視できない金額になる。回答の難易度に応じてモデルを選択するモデルルーティングを導入すれば、無駄な出力トークンを回避可能と考える。一方で、ルーティング自体の推論コスト、誤判定、高性能モデルへの切り替え、品質や応答時間も評価する必要がある。窓口には一定の品質を満たすモデルを配置し、利用状況を測定しながらモデル構成を決めるのがよいが、レベル感が難しそうに感じた。

### 実装 の記録

- 変更したところと理由：
lambda/index.pyの応答指示を追加
"system": [{"text": "最初に結論を述べ、その後に理由を1文で説明してください。"}]
- plan の差分（最後の行と、変わるリソース）：
Plan: 0 to add, 1 to change, 0 to destroy.
aws_lambda_function.chat
- 変更の前後の結果（同じ質問での違い）：
質問
```
コンテナと仮想マシンの違いを、初心者向けに説明してください。
```
変更前
```
コンテナと仮想マシン（VM）は、アプリケーションを動作させるための技術ですが、それぞれ異なる仕組みと特徴を持っています。以下に、初心者向けにそれぞれの違いを説明します。

### 仮想マシン（VM）

**仕組み：**

- 仮想マシンは、物理的なコンピュータのハードウェア上で動作するソフトウェアのレイヤーを用いて、一つの物理マシン上に複数の仮想マシンを動作させることができます。

- 仮想マシンは、ハードウェアに近い仮想化レイヤー（ハイパーバイザー）によって管理され、それぞれが独立したオペレーティングシステム（OS）とその上で動くアプリケーションを動作させることができます。

**特徴：**

- **完全なOS**: 各仮想マシンは完全なオペレーティングシステムを持ち、独立したファイルシステムやユーザースペースを持っています。

- **リソースのオーバーヘッド**: ハイパーバイザーが追加されることで、リソース（CPU、メモリ、ストレージ）のオーバーヘッドが発生します。

- **使いやすさ**: 物理マシンとほぼ同じように扱えるため、開発者や運用者の習熟度が低くても使いやすい。

- **長寿命**: 長期的に運用するのに向いており、長期間のサポートが必要なアプリケーションに適しています。

### コンテナ

**仕組み：**

- コンテナは、オペレーティングシステムのレベルでアプリケーションとその依存関係をカプセル化します。

- 複数のコンテナは共有のオペレーティングシステム上で動作し、それぞれが独立したプロセスとして実行されます。

**特徴：**

- **軽量性**: コンテナはOSレベルの仮想化ではなく、プロセスレベルの仮想化を行うため、起動が速く、リソースオーバーヘッドが非常に小さいです。

- **効率性**: 同じOSカーネル上で複数のコンテナが実行されるため、リソース利用効率が高い。

- **一貫性**: 開発環境と運用環境の一貫性が取りやすく、異なる環境での動作不具合を減らすことができます。

- **短寿命**: コンテナは短期間で動作し、新しいバージョンに切り替えたり
```
変更後
```
コンテナと仮想マシンはどちらもアプリケーションを分離して実行する技術ですが、コンテナはアプリケーションと必要なライブラリを一つのパッケージにまとめて実行します。仮想マシンは、アプリケーションごとに独立したオペレーティングシステムを動作させ、より高い分離性を提供します。
```
- 戻し方と、戻した結果：
戻し方は、追加したlambda/index.pyの応答指示の前に'#'を追加し、terraform planとterraform applyで変更箇所を反映。戻した結果、再現性のある回答を得た。

### 発展1 の記録

<!-- 発展1 まで進んだら書きます。API キーは書きません。 -->

- 接続先と、使ったモデル：
  Google Gemini APIの`generateContent`エンドポイントに接続した。
  使用モデルは`gemini-3.5-flash-lite`である。
- API の仕様（認証・リクエストとレスポンスの形）：
  HTTPSの`POST`リクエストを送信した。
  エンドポイントは次の形式である。

  `https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash-lite:generateContent`

  認証には、HTTPヘッダーの`x-goog-api-key`を使用した。
  リクエスト本文はJSON形式で、入力文を`contents.parts.text`に入れた。

  リクエストの概要：

  ```json
  {
    "contents": [
      {
        "parts": [
          {
            "text": "質問文"
          }
        ]
      }
    ]
  }
- API キーの渡し方：
 APIキーはAWS Secrets Managerの simplechat/gemini-api-keyに保存した。 Lambdaが実行時にSecrets ManagerからAPIキーを取得し、 Gemini APIへのリクエストのx-goog-api-keyヘッダーに設定した。 APIキーは画面のコード、Lambdaのソースコード、Git、 answer.mdには直接記載していない。
- 観測した失敗と、その原因・修正の根拠：
観測した失敗は Terraform実行時に、次の出力が表示された。

  ```text
  Changes to Outputs:
    ~ model_id = "us.amazon.nova-lite-v1:0" -> "gemini-3.5-flash-lite"

  You can apply this plan to save these new output values to the Terraform state,
  without changing any real infrastructure.

  Error: execution halted
  ```
原因： Gemini API キーをSecrets Managerに登録せずに実行した。
対応： simplechat/gemini-api-key が Secrets Manager にあることを確認し、AWS にログインしてから Terraform の plan/apply を実行した。
- 動作の結果（Lambda のログなど）：
2026-12-05T09:33:25.667000+00:00 2026/12/05/[$LATEST]c7d22f88f60e46b3b43eca06a6170baa Using model: gemini-3.5-flash-lite
2026-12-05T09:33:29.046000+00:00 2026/12/05/[$LATEST]c7d22f88f60e46b3b43eca06a6170baa REPORT RequestId: 51b122a1-3552-49c2-8615-8dda57ff6c72      Duration: 3378.83 ms    Billed Duration: 3716 ms        Memory Size: 128 MB     Max Memory Used: 91 MB  Init Duration: 337.09 ms
- 元に戻した結果（発展2 に進む場合。plan の最後の行と、ログの `Using model:`）：


### 発展2 の記録

<!-- 発展2 まで進んだら書きます。plan やログは、必要な部分を貼り付けてかまいません（アカウント ID・メールアドレスは伏せます。plan は STEP 3 の手順 5 のコマンドの結果から貼ります）。 -->

- 2-1 判断の基準（Green を出す前に決めたもの）：
- 2-1 Green の変更：
- 2-1 各段階の plan の最後の行（エイリアス化・カナリア・切り替え・切り戻し）：
- 2-1 カナリアの結果（バージョンごとの回数、ログで見た違い）：
- 2-1 切り替えたか、切り戻したか、その理由：
- 2-1 切り戻しにかかった時間：
- 2-1 Terraform を通さずに切り戻したときの plan と、どちらにそろえたか：
- 2-2 使った AI と、指示（貼り付け）：
- 2-2 ① デプロイの報告と、自分の判断：
- 2-2 ② カナリアの状況の報告と、自分の判断：
- 2-2 ③ 切り替えの報告と、自分の判断：
- 2-2 AI の誤り・ルールに反した動き、自分で行った 2-1 との違い：

## 片付け

- 片付けの状況：済 / 後で行う（予定の時期：　　）
済
- `terraform destroy` の最後の行：
Apply complete! Resources: 0 added, 0 changed, 37 destroyed.
- state 用のバケットの削除（`delete-state-bucket.sh` の最後の行。バケット名に含まれるアカウント ID は伏せます）：
 aws s3api delete-bucket --bucket "${BUCKET}" --region "${REGION}"
 rm -f "${TF_DIR}/backend.hcl"
 echo "バケット ${BUCKET} を削除しました。"
 
