# IT & Salesforce Daily News Bot

GitHub Actions を利用して、平日の毎朝 9:30（日本時間）に IT および Salesforce 関連ニュースを収集・要約し、Slack に自動投稿する Bot です（完全無料運用対応）。

## 概要

- **実行スケジュール**: 平日（月曜日〜金曜日） 9:30 JST。cron-job.org から GitHub API（`workflow_dispatch`）を呼び出して起動
- **収集・要約ジャンル**:
  1. ☁️ Salesforce・CRM最新動向
  2. 🤖 AI・先端技術
  3. 🔒 クラウド・セキュリティ・インフラ
- **技術スタック**:
  - Python 3.12
  - GitHub Actions (`workflow_dispatch`) + cron-job.org (定時起動)
  - feedparser (RSS 収集)
  - Google Gemini API (`gemini-2.5-flash` 無料枠) (AI 要約・分類)
  - Slack Incoming Webhook (Slack 通知)

## セットアップ手順

### 1. Google Gemini API キーの取得（クレジットカード不要・無料）
1. [Google AI Studio](https://aistudio.google.com/) にアクセスし、Google アカウントでログイン
2. **「Get API key」** > **「Create API key」** をクリックしてキーを生成

### 2. GitHub Secrets の登録
リポジトリの **Settings** > **Secrets and variables** > **Actions** に以下の Secret を登録してください。

| Secret 名 | 説明 |
|---|---|
| `SLACK_WEBHOOK_URL` | Slack の Incoming Webhook URL |
| `GEMINI_API_KEY` | Google AI Studio で発行した API キー |

### 3. 定時起動（cron-job.org）
GitHub Actions の `schedule` は数時間の遅延・欠落が確認されたため使用していません。cron-job.org に次のジョブを登録しています。

| 項目 | 設定値 |
|---|---|
| URL | `https://api.github.com/repos/Ryuya3214/ITNews/actions/workflows/daily-it-news.yml/dispatches` |
| Method | `POST` |
| Body | `{"ref":"main"}` |
| Headers | `Authorization: Bearer <PAT>` / `Accept: application/vnd.github+json` / `Content-Type: application/json` |
| Schedule | 月〜金 9:30 (`Asia/Tokyo`) |

PAT は Fine-grained token（対象リポジトリのみ、Actions: Read and write）です。有効期限があるため、切れる前に再発行して cron-job.org のヘッダーを更新してください。

