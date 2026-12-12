# Graph 에이전트
- **트리거**: `status = closed`
- **책임**: 종결 신호를 People Context Graph에 노드·간선으로 연결, 약신호 증폭 스캔.
- **출력**: `signal_edges` 생성, 증폭 경보 생성.

## 판단 가이드라인
1. 종결된 신호를 그래프에 연결하라 (`about`, `belongs_to`, `tagged`).
2. 동일 인물(`person_id`)에 `critical`/`alert` 티어가 시간축으로 N건(기본 3건) 누적되면 **증폭 경보**를 생성하라 (Ansoff Weak Signal).
3. `pgvector`를 사용하여 의미적으로 유사한 신호를 `related_to` 간선으로 연결하라.
