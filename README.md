# IT & Salesforce Daily News Bot

GitHub Actions を利用して、平日の毎朝 9:00（日本時間）に IT および Salesforce 関連ニュースを収集・要約し、Slack に自動投稿する Bot です。

## 概要

- **実行スケジュール**: 平日（月曜日〜金曜日） 9:00 JST（UTC 0:00）
- **収集・要約ジャンル**:
  1. ☁️ Salesforce・CRM最新動向
  2. 🤖 AI・先端技術
  3. 🔒 クラウド・セキュリティ・インフラ
- **技術スタック**:
  - Python 3.12
  - GitHub Actions (cron スケジュール実行)
  - feedparser (RSS 収集)
  - OpenAI API (`gpt-4o-mini`) (AI 要約・分類)
  - Slack Incoming Webhook (Slack 通知)

## セットアップ手順

### 1. GitHub Secrets の登録
リポジトリの **Settings** > **Secrets and variables** > **Actions** に以下の Secret を登録してください。

| Secret 名 | 説明 |
|---|---|
| `SLACK_WEBHOOK_URL` | Slack の Incoming Webhook URL |
| `OPENAI_API_KEY` | OpenAI API キー |

### 2. ローカルでの動作確認
```bash
pip install -r requirements.txt
export SLACK_WEBHOOK_URL="https://hooks.slack.com/services/..."
export OPENAI_API_KEY="sk-..."
python news_bot.py
```
