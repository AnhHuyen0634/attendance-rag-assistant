\# Attendance RAG Assistant



\## 概要



Attendance RAG Assistant は、勤怠・社内ルール・手順書などの文書を対象に、自然言語で検索・質問できる RAG（Retrieval-Augmented Generation）型のAIアシスタントのプロトタイプです。



PDFなどの文書を読み込み、テキスト分割、ベクトル化、類似検索、回答生成を行うことで、必要な情報を効率的に探せる仕組みを検証しています。



本リポジトリはポートフォリオ公開用に作成したものです。

社内資料、実データ、機密文書、個人情報は含めていません。



\## 開発目的



社内規則や手順書はPDFや文書ファイルとして管理されていることが多く、必要な情報を探すのに時間がかかる場合があります。



本プロジェクトでは、RAG構成を用いて、以下のような課題解決を目的としています。



\* 文書検索にかかる時間の削減

\* 社内ルール・手順の確認業務の効率化

\* PDF文書をAI検索対象として活用する検証

\* 社内ナレッジ検索システムのプロトタイプ作成



\## 主な機能



\* PDF文書の読み込み

\* 文書テキストの分割

\* Embeddingによるベクトル化

\* FAISSを用いた類似検索

\* 検索結果をもとにした回答生成

\* `.env` によるAPIキー管理

\* `.gitignore` による機密ファイルの除外

\* ポートフォリオ公開を想定したサンプル構成



\## 技術スタック



\* Python

\* FAISS

\* LangChain

\* OpenAI API / Azure OpenAI API

\* dotenv

\* Streamlit

\* Git / GitHub



\## ディレクトリ構成



```text

attendance-rag-assistant/

├── src/

│   ├── app.py

│   ├── loader.py

│   ├── splitter.py

│   ├── vector\_store.py

│   └── qa.py

├── data/

│   └── sample.pdf

├── .gitignore

├── requirements.txt

└── README.md

```



※ 実際の構成は実装内容により変更される場合があります。



\## セキュリティ・機密情報管理



本リポジトリでは、以下のようなファイルをGit管理対象外としています。



```gitignore

venv/

.env

\_\_pycache\_\_/

\*.pyc



data/faiss\_index.bin

data/chunks.pkl

data/\*.pdf

data/\*.xlsx

data/\*.csv

```



以下の情報はGitHubに公開しません。



\* 社内資料

\* 勤怠規則PDF

\* 実際の業務文書

\* 個人情報

\* APIキー

\* `.env` ファイル

\* 社内文書から生成したFAISS index

\* 社内文書から生成したpickleファイル



\## セットアップ方法



リポジトリをクローンします。



```bash

git clone https://github.com/your-username/attendance-rag-assistant.git

cd attendance-rag-assistant

```



仮想環境を作成します。



```bash

python -m venv venv

```



仮想環境を有効化します。



```bash

venv\\Scripts\\activate

```



必要なライブラリをインストールします。



```bash

pip install -r requirements.txt

```



`.env` ファイルを作成します。



```env

OPENAI\_API\_KEY=your\_api\_key\_here

```



Azure OpenAIを使用する場合は、利用環境に合わせてエンドポイント、APIキー、デプロイメント名を設定します。



\## 実行方法



Pythonアプリとして実行する場合：



```bash

python src/app.py

```



Streamlitを使用する場合：



```bash

streamlit run src/app.py

```



\## 想定ユースケース



\* 勤怠ルールの確認

\* 休暇・申請手順の検索

\* 社内マニュアルの検索

\* 人事・総務関連文書の問い合わせ対応

\* 社内ナレッジ検索AIのPoC



\## 工夫した点



\* RAG構成を用いて、文書検索と回答生成を分離

\* FAISSを利用してローカルで高速な類似検索を実装

\* `.env` によりAPIキーをコードから分離

\* `.gitignore` により機密文書・生成済みindexを除外

\* GitHub公開用に、実データを含まない安全な構成に整理



\## 今後の改善案



\* ログイン機能の追加

\* 文書アップロード機能の追加

\* 回答根拠となる参照箇所の表示

\* Excel、PowerPoint文書への対応

\* メタデータによる検索フィルタ

\* Azure環境へのデプロイ

\* 回答精度向上のためのプロンプト改善

\* 製造業向けに、図面・工程表・仕様書などから必要情報を自動抽出する機能の追加

\* 図面内の寸法、品番、材質、注記、工程条件などをOCRや画像解析により構造化データとして取得

\* 抽出した情報をRAGの検索対象に追加し、図面情報と関連文書を横断的に検索できる仕組みの構築

\* 将来的には、製造管理計画、工程FMEA、設備仕様書などの帳票作成支援への拡張



\## Disclaimer



本リポジトリはポートフォリオ用のデモプロジェクトです。

実際の社内文書、個人情報、機密情報、業務データは含まれていません。



