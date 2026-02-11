# ADR-0001: Application Server Selection

## Status
Accepted

## Context

Windows Server + IIS 環境で Django を運用する必要がある。  
長期運用・安定性・構成の単純性を重視する。

## Decision

アプリケーションサーバとして Waitress を採用する。

## Rationale

- Windowsで安定動作する
- 構成が単純
- WSGIベースで業務CRUD用途に十分
- ASGIが現時点で不要

## Consequences

- async/awaitは使用しない
- WebSocketは使用しない
- 非同期処理が必要になった場合は再評価する
