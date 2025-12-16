# ポモドーロタイマーWebアプリケーション アーキテクチャ案

## 概要
このドキュメントは、ポモドーロタイマーWebアプリケーションのアーキテクチャ設計をまとめたものです。Flask (Python) と HTML/CSS/JavaScript を使用し、25分の作業時間と5分の休憩を繰り返すタイマーを実装します。設計はMVCパターンを基調とし、拡張性、保守性、テスト可能性を重視しています。

## アーキテクチャ概要
```
[フロントエンド (Client)]
├── HTML (index.html): タイマーのUI構造
├── CSS (styles.css): スタイリング（モック画像に基づくデザイン）
└── JavaScript (app.js): タイマーロジック、イベントハンドリング

[バックエンド (Flask Server)]
├── app.py: メインアプリ（ルート定義、API）
├── services/: ビジネスロジック（TimerService, SettingsService）
├── models.py: データモデル（SQLAlchemy）
├── protocols.py: インターフェース定義（Protocol/ABC）
├── config.py: 設定管理（Config/TestConfig）
└── tests/: ユニットテスト・統合テスト

[データベース]
└── SQLite (開発用) / PostgreSQL (本番用): ユーザー設定・統計保存

[インフラ]
├── Docker: コンテナ化
└── Gunicorn: WSGIサーバー
```

### 主要技術スタック
- **バックエンド**: Flask, Flask-SQLAlchemy, Flask-SocketIO
- **フロントエンド**: Vanilla JavaScript, HTML5, CSS3
- **データベース**: SQLAlchemy ORM
- **テスト**: pytest (バックエンド), Jest (フロントエンド)
- **デプロイ**: Docker, Heroku/AWS

## バックエンド設計 (Flask)
- **MVCパターン**: Model (models.py), View (templates/), Controller (app.py + services/)
- **RESTful API**: フロントエンドとの通信
  - `GET /`: メインUI
  - `POST /api/timer/start`: タイマー開始
  - `GET /api/settings`: 設定取得
  - `POST /api/settings`: 設定更新
- **リアルタイム通信**: Flask-SocketIOでタイマー同期
- **セキュリティ**: Flask-WTF (CSRF), 入力バリデーション
- **エラーハンドリング**: カスタム例外 + ログ出力

### サービス層 (services/)
- **TimerService**: タイマーロジック（依存性注入: TimeProvider）
- **SettingsService**: 設定管理（依存性注入: DatabaseInterface）
- **利点**: ビジネスロジックを分離し、テスト容易

### インターフェース (protocols.py)
- **DatabaseInterface**: DB操作の抽象化
- **TimeProvider**: 時間関数の抽象化
- **利点**: テスト時のモック作成を容易化

## フロントエンド設計 (HTML/CSS/JavaScript)
- **HTML**: シンプル構造（円形タイマー、ボタン、設定フォーム）
- **CSS**: レスポンシブデザイン（Bootstrap推奨）
- **JavaScript**:
  - **タイマーロジック**: setIntervalでカウントダウン
  - **API通信**: Fetch APIでバックエンド連携
  - **通知**: Notification API + 音声
  - **状態管理**: localStorageでオフライン対応

## データフロー
1. ユーザーロード → FlaskがHTML/JS提供
2. タイマー開始 → JSカウントダウン + APIでセッション記録
3. 設定変更 → JSがAPI POST → DB更新
4. タイマー終了 → 通知 + 統計更新

## ユニットテストの考慮
ユニットテストのしやすさを重視し、以下の改善を適用:
- **依存性注入**: DB/TimeProviderを注入可能
- **サービス層**: ロジックをテスト可能なクラスに分離
- **インターフェース**: 抽象化でモック作成
- **設定管理**: TestConfigでテスト環境分離
- **テストユーティリティ**: fixtures/conftest.pyで再利用
- **フロントエンド**: JSをモジュール化し、Jestでテスト

### テスト構造
- **ユニットテスト**: services/ をpytestで
- **統合テスト**: Flask-TestClientでAPI
- **フロントエンドテスト**: JestでJSロジック
- **カバレッジ**: pytest-covで90%以上目標

## 改善点 (ユニットテスト観点)
1. **依存性注入強化**: 外部依存をコンストラクタ注入
2. **サービス層追加**: ビジネスロジック分離
3. **インターフェース導入**: Protocol/ABCで抽象化
4. **設定改善**: Configクラス + 環境変数
5. **時間抽象化**: TimeProviderでテスト制御
6. **テストユーティリティ**: fixturesでデータ生成
7. **フロントエンドテスト**: モジュール化 + Jest
8. **統合テスト分離**: ユニット vs 統合
9. **エラーハンドリング**: カスタム例外でテスト
10. **CI/CD**: GitHub Actionsで自動テスト

## 実装ステップ
1. **プロトタイプ**: 基本タイマー (Flask + JS)
2. **API追加**: 設定保存機能
3. **UI改善**: モック画像準拠デザイン
4. **テスト実装**: pytest/Jestでカバレッジ確保
5. **デプロイ**: Dockerコンテナ化 + Heroku

## 潜在的な課題と解決策
- **リアルタイム性**: WebSocketでサーバー管理
- **モバイル対応**: PWA化
- **スケーラビリティ**: Redisセッション
- **セキュリティ**: XSS/CSRF対策

このアーキテクチャで、保守性・拡張性・テスト可能性の高いアプリを実現します。</content>
<parameter name="filePath">/workspaces/2025-Github-Copilot-Workshop-Python/architecture.md