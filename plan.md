# ポモドーロタイマーWebアプリケーション 段階的実装計画

## 概要
このドキュメントは、ポモドーロタイマーWebアプリケーションの段階的実装計画をまとめたものです。アーキテクチャ案（architecture.md）と機能一覧（features.md）、UIモック画像を基に、Phase 1-3に分けて開発を進めます。各Phaseは1-2週間のスプリントとし、バックエンドからフロントエンドへ依存関係を考慮した順序で実装。テストは各ステップで並行実施し、品質を確保します。

## 全体計画の原則
- **粒度**: 各ステップは独立して完了可能（例: バックエンドAPIのみ）。1ステップあたり2-5日の作業量を目安。
- **依存関係**: バックエンド（Flask）を先に実装し、フロントエンド（JS）を後で統合。DBはPhase 2から導入。
- **テスト**: 各ステップでユニットテストを追加。Phase終了時に統合テスト。
- **レビュー**: 各Phase終了時にUIモックとの整合性確認。
- **リスク**: リアルタイム機能（WebSocket）はPhase 3に遅らせる。
- **総期間**: 約8-12週間（個人開発の場合）。

## Phase 1: MVP (Minimum Viable Product) - 基本タイマー機能 (2-3週間)
**目標**: 動作するタイマーアプリのプロトタイプ。UIモック画像のコア部分（タイマー表示 + ボタン）を実装。ユーザーがタイマーを開始/停止でき、通知が出る。

- **ステップ1: バックエンド基本セットアップ (1週間)**
  - **内容**: Flaskアプリの骨組み作成。APIエンドポイント（タイマー開始/停止）のプロトタイプ。
  - **実装ファイル**: `app.py` (Flask routes), `config.py` (基本設定), `requirements.txt` (Flask, Flask-WTF)。
  - **機能**: GET / (HTMLテンプレート), POST /api/timer/start (JSONレスポンス)。
  - **テスト**: pytestでAPIレスポンステスト。ユニットテスト: ルート関数。

- **ステップ2: タイマーロジックの実装 (1週間)**
  - **内容**: TimerServiceクラスでカウントダウンロジック。TimeProviderインターフェース導入。
  - **実装ファイル**: `services/timer_service.py`, `protocols.py` (TimeProvider Protocol)。
  - **機能**: タイマー開始/停止/リセット。サイクル管理（作業→休憩）。
  - **テスト**: pytestでTimerServiceのユニットテスト（モックTimeProvider使用）。

- **ステップ3: フロントエンド基本UI + 統合 (1週間)**
  - **内容**: UIモック画像に基づくHTML/CSS/JS。タイマー表示（円形プログレスバー）、スタート/ストップボタン。
  - **実装ファイル**: `templates/index.html`, `static/styles.css`, `static/app.js`。
  - **機能**: JSでカウントダウン、Fetch APIでバックエンド連携。ブラウザ通知。
  - **テスト**: JestでJS関数テスト。統合テスト: SeleniumでUI操作。

## Phase 2: 拡張機能 - 設定・統計・品質向上 (3-4週間)
**目標**: ユーザビリティ向上。設定変更、統計表示、レスポンシブデザイン。DB導入で永続化。

- **ステップ4: 設定機能の実装 (1週間)**
  - **内容**: 時間設定フォーム。SettingsServiceクラス。
  - **実装ファイル**: `services/settings_service.py`, `models.py` (UserSettingsモデル), `static/app.js` (設定UI更新)。
  - **機能**: 作業/休憩時間の変更。API: GET/POST /api/settings。
  - **テスト**: pytestでSettingsServiceテスト。統合テスト: 設定保存/取得。

- **ステップ5: 統計機能の追加 (1週間)**
  - **内容**: 完了ポモドーロ数の集計。DB保存。
  - **実装ファイル**: `models.py` (PomodoroSessionモデル), `services/stats_service.py`, `static/app.js` (統計表示)。
  - **機能**: 今日の完了数表示。API: GET /api/stats。
  - **テスト**: pytestで統計計算テスト。DBテスト（SQLite使用）。

- **ステップ6: UI/UX改善 + テスト強化 (1-2週間)**
  - **内容**: レスポンシブデザイン、音声通知。Docker化。
  - **実装ファイル**: `static/styles.css` (Media Queries), `Dockerfile`, `tests/` (統合テスト追加)。
  - **機能**: モバイル対応、音声通知。コードカバレッジ90%以上。
  - **テスト**: pytest-cov, Jest coverage。CI/CD (GitHub Actions)。

## Phase 3: 高度機能 - リアルタイム・PWA・デプロイ (2-3週間)
**目標**: プロダクション対応。リアルタイム同期、オフライン対応、デプロイ。

- **ステップ7: リアルタイム機能の実装 (1週間)**
  - **内容**: WebSocketでタイマー同期。Flask-SocketIO。
  - **実装ファイル**: `app.py` (SocketIO統合), `static/app.js` (リアルタイム更新)。
  - **機能**: 複数タブ/デバイスで同期。
  - **テスト**: SocketIOテストライブラリ使用。

- **ステップ8: PWA化 + オフライン対応 (1週間)**
  - **内容**: Service Workerでオフライン機能。ダークモード。
  - **実装ファイル**: `static/sw.js` (Service Worker), `static/manifest.json`, `static/styles.css` (テーマ切り替え)。
  - **機能**: バックグラウンド通知、オフラインタイマー。
  - **テスト**: PWAテストツール。

- **ステップ9: デプロイ + 最終調整 (1週間)**
  - **内容**: Heroku/AWSデプロイ。ログ管理、セキュリティ最終チェック。
  - **実装ファイル**: `docker-compose.yml`, `.github/workflows/deploy.yml`, `README.md` (使用説明)。
  - **機能**: 本番環境デプロイ。エラーハンドリング強化。
  - **テスト**: E2Eテスト (Playwright)。全テスト通過確認。

## 追加の考慮点
- **並行作業**: テストは各ステップで実施。ドキュメント（README.md）はPhaseごとに更新。
- **リスク管理**: Phase 1でMVPを確認。UIモックとのズレがあれば調整。
- **メトリクス**: 各Phase終了時に機能完了率（features.md参照）を測定。
- **ツール**: Trello/Jiraでタスク管理。Gitでブランチ運用（feature/timer, feature/settings）。

この計画で、段階的に品質を確保しながら実装できます。</content>
<parameter name="filePath">/workspaces/2025-Github-Copilot-Workshop-Python/plan.md