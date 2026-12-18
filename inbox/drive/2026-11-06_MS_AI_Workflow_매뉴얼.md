---
title: "MS_AI_Workflow_Manual (Microsoft Lists + Power Automate + AI Builder)"
source: gdrive
gdrive_id: 1MmM5O2ubFTQU8riX5Cn4i4YMys1ftdmG
gdrive_url: https://drive.google.com/file/d/1MmM5O2ubFTQU8riX5Cn4i4YMys1ftdmG/view
gdrive_mime: text/html
gdrive_created: 2026-11-06
gdrive_modified: 2026-11-06
imported: 2026-12-17
import_scope: "구조·핵심 결정 발췌(v1.0, 2026-11-06/07)"
processed: true
processed_note: wiki/tools/ms-lists-power-automate-ai-workflow.md
---

# MS AI Workflow 매뉴얼 v1.0 (2026-11-06/07) — 발췌

**전제**: Entra 앱 등록 없음, CLI 없음. Microsoft Lists + Power Automate + AI Builder만으로 업무 접수→초안→승인→알림 흐름을 만든다.

- **Flow A**: 접수(Intake) + AI 초안 생성. **Flow B**: 승인 + 알림.
- **상태값**: 접수/초안/검토/승인/반려 등 목록 컬럼으로 흐름을 제어.
- **모드**: Manual(사람이 초안 작성) / AutoAI(AI Builder가 초안 생성) 전환.
- **UAT U01~U15**: 접수·초안·승인·반려·알림·권한별 수용 시험 항목.
- **라이선스 유의**: Premium 커넥터·AI Builder 크레딧 등 라이선스 조건에 따라 가능한 범위가 달라짐.
