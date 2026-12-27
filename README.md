# speetto-data

스피또 오라클 앱(com.susuim.speetto)이 받는 공개 데이터와 그 수집기.
동행복권 공개 페이지에서 스피또 발행내역·판매점·1등 배출점을 모아 JSON으로 만들고 GitHub Pages에 올린다.
본 저장소와 데이터는 개인이 만든 것이며 동행복권과 무관합니다.

## 폴더

```
collector/
  check.py        동행복권 접속 확인 (워크플로 첫 단계)
  rounds.py       회차 목록 + 상세 + 회차별 1등 배출점 → rounds_latest.json
  history.py      회차별 점수 기록 → history/<상품>_<회차>.json (rounds가 끝날 때 하루 1건)
  stores.py       전국 판매점 → stores.json. 시·도 단위로 받아 state/stores/에 저장하고, 막히면 다음 실행 때 이어받는다
  stores_state.py 받은 시·도 저장·이어받기 (35일 지난 것은 버림)
  stores_due.py   이번 달 첫째 일요일 수집을 했는지, 이어받을 것이 있는지 (요청 없음)
  interval.py     실제 요청 간격 출력. 1초 미만이면 거부 (요청 없음)
  notice.py       config.json = public/config.json + 갱신 지연 안내 (요청 없음)
  scoring.py      오라클 지수, 상태(active/endgame/ended), 라벨(grade) — 점수 규칙의 기준
  contract.py     출력 형식 검사. 어긋나면 파일을 쓰지 않는다
  verify.py       올리기 전에 공개 파일을 다시 검사 (내 PC 스크립트가 씀)
  dhlottery.py    요청 공통: User-Agent, 요청 간격(rounds 3초 / stores 5초), 재시도, 차단·형식 오류 구분
  juso.py         행안부 도로명주소 API 지오코딩 (키가 없으면 건너뜀)
  geo.py          좌표 범위, 거리, 도로명 비교, UTM-K → WGS84
  output.py       파일을 다 만든 뒤 한 번에 바꾸기, Actions 오류 표시
tests/            python -m unittest discover -s tests (동행복권을 부르지 않음)
tests/fixtures/   2026-11-26 실제 수집 결과 (배출점·판매점 수만 줄임)
public/config.json  앱 원격 설정. 손으로 고치는 유일한 공개 파일
run_collector_local.ps1  내 PC에서 수집 → 검증 → gh-pages push (-Mode stores|rounds, -Force). 실패 시 1시간 뒤 최대 3번 재시도, 모두 실패하면 Windows 알림. 접속이 막히면 그날은 바로 중단
register_tasks.ps1  위 스크립트를 Windows 작업 스케줄러에 등록 (stores·rounds 둘 다. -Disabled, -DryRun, -StoresOnly, -Unregister)
logs/, .gh-pages/, state/   내 PC 실행의 날짜별 로그, gh-pages 작업 폴더, 이어받기·접속 막힘 기록 (git에 올리지 않음)
.github/workflows/  notice.yml(매시간), rounds.yml·stores.yml(손으로만), test.yml
requirements.txt  (지금은 표준 라이브러리만)
```

## 공개 파일 (gh-pages 브랜치 → GitHub Pages)

| 파일 | 만드는 작업 | 어디서 | 주기 (KST) |
|---|---|---|---|
| `rounds_latest.json` | 회차 발행내역 + 점수 + 회차별 1등 배출점 | **내 PC** 작업 스케줄러 `run_collector_local.ps1 -Mode rounds` | 매일 09:00, 18:00 |
| `history/<상품>_<회차>.json` | 회차별 하루 1건 기록(날짜, 상태, 점수, 입고율, 1·2등 잔여). 같은 날 다시 수집하면 덮어씀. 판매종료 30일 뒤로는 그대로 둠 | rounds 작업이 함께 만든다 | 매일 09:00, 18:00 |
| `stores.json` | 전국 판매점 목록(스피또 판매점만) | **내 PC** 작업 스케줄러 `run_collector_local.ps1 -Mode stores` | 매달 첫째 일요일 03:00 (막혔으면 다음 일요일에 이어받기) |
| `config.json` | `public/config.json` + 갱신 지연 안내(`collector.notice`) | 위 작업이 돌 때마다 + GitHub `notice` 워크플로 | 매시간 |

- GitHub 러너(해외 IP)에서는 동행복권 응답이 자주 끊겨 판매점 전체도, 회차도 끝까지 받지 못했다(2026-11-26 시험: stores 38/1448쪽에서 54분, rounds 9번째 요청에서 7분 만에 실패). `stores`, `rounds` 워크플로는 예약 없이 손으로 시험할 때만 쓴다. 설정: 앱 저장소 docs/github-setup.md 11절.
- rounds는 지난 `rounds_latest.json`에서 **이미 판매종료였던 회차를 다시 요청하지 않고 그대로 쓴다.** 판매중·막바지·새 회차·이번에 판매종료된 회차만 상세와 1등 배출점을 받는다(요청 수 = 1 + 다시 받는 회차 수 × 2. 2026-11-26 첫 실행은 지난 파일이 없어 36개 회차를 모두 받아 73번, 그 뒤로는 판매종료 30개를 재사용해 약 13번). 지난 파일이 없거나 형식 검사를 통과하지 못하면 전부 받는다(약 73번). `--full`로 강제할 수 있다. 다시 쓰는 회차의 배출점이 지금 판매점 목록에서 빠졌으면 `inStoreList: false`로 바꾼다.

- 각 작업은 gh-pages 브랜치를 받아 **자기 파일만** 바꿔 커밋한다. 실패하면 커밋하지 않으므로 지난번 파일이 그대로 남는다.
- 내 PC의 두 작업은 같은 뮤텍스를 써서 동시에 돌지 않는다. 워크플로 두 개도 같은 `concurrency` 그룹이다.
- 형식: 앱 저장소 docs/data-contract.md. 요청 주소와 응답 필드: docs/data-source.md.

## 수집 규칙

- 동행복권 요청 간격은 **rounds 3초, stores 5초**이고 코드(`collector/dhlottery.py`의 `INTERVALS`)에 있다. 환경 변수가 없어도 이 값으로 돈다. `COLLECTOR_INTERVAL`(초)로 바꿀 수 있지만 1초 미만이면 실행을 거부한다. 실제 간격은 로그 첫 줄에 찍힌다.
  - 배경: 예전 기본값은 내 PC 1초였고 3초는 사용자 환경 변수에 기댔다. 그 변수가 등록돼 있지 않아 2026-11-29부터 stores가 매주 1초 간격으로 돌다 막혔고, 2026-12-20부터는 집 IP가 계속 막혔다.
- **접속이 막히면 그날은 끝낸다.** 접속 확인에서 3번 연속 시간 초과거나 수집 중 시간 초과가 계속되면 종료 코드 6으로 끝내고 `state/blocked.txt`에 날짜를 적는다. 그날의 재시도와 남은 예약 실행(rounds·stores 모두)은 요청 없이 건너뛴다.
- 회차 데이터가 24시간 넘게 멈추면 `noticeMessage`에 "데이터 갱신이 지연되고 있어요…"가 들어가고, 복구되면 빠진다. `public/config.json`에 직접 쓴 공지가 있으면 그것이 우선이다.
- 응답 시간 초과가 나면 **60초 쉬고 같은 요청을 최대 3번** 다시 한다. 그 밖의 일시 오류(5xx, 연결 끊김)는 5초·10초 쉬고 다시 한다. 403·429·HTML 응답은 다시 하지 않는다.
- User-Agent는 `SpeettoDataCollector/1.0 (com.susuim.speetto; <연락처>)`. 연락처는 코드에 적지 않고 저장소 **Secret** `COLLECTOR_CONTACT`에서 읽는다. 로그에는 연락처 값 대신 "연락처 설정됨/없음"만 남긴다(공개 저장소 로그는 누구나 본다).
- 판매점 전체 목록(약 1,450번 요청, 5초 간격 약 2시간)은 **시·도 16곳을 모두 받고 합계가 전국 total과 맞을 때만**(오차 1%) stores.json을 바꾼다. 그 전까지는 지난 파일을 유지한다.
- 좌표가 비었거나 한국 범위(위도 33~39, 경도 124~132) 밖인 판매점만 행안부 도로명주소 API로 좌표를 구한다. 키는 Actions secret `JUSO_API_KEY`. 행안부로도 못 찾으면 `lat`/`lng`를 null로 둔다(앱은 목록에만 표시). Nominatim 등 다른 지오코더는 쓰지 않는다.
- 1등 배출점은 최신 stores.json과 **좌표 30 m 이내 + 도로명 주소 앞부분 일치**로 짝을 짓는다. 짝이 없으면 배출 데이터의 좌표를 쓰고 `inStoreList: false`("현재 판매점 목록에 없음").

## 명령

```
python -m collector.check --target rounds        # 접속 확인 (stores도 있음)
python -m collector.stores --sido 서울 --sigungu 서초구   # 시험: out/stores.sample.json (약 10초)
python -m collector.stores                        # 전국: out/stores.json (5초 간격 약 2시간, 막히면 이어받기)
python -m collector.rounds --stores out/stores.sample.json   # out/rounds_latest.json (첫 실행 약 75초, 그다음은 판매종료 회차 재사용)
python -m collector.verify out/rounds_latest.json public/config.json
powershell -NoProfile -ExecutionPolicy Bypass -File .\run_collector_local.ps1 -Mode stores   # 내 PC: 수집 → 검증 → push
python -m unittest discover -s tests
```

- `out/`은 커밋하지 않는다. 워크플로에서는 `out/`이 gh-pages 브랜치를 받은 폴더다.
- 시군구 시험 결과는 `stores.json`이라는 이름으로 쓸 수 없다(전국 파일을 덮어쓰지 않게).
- 진행 로그는 줄마다 바로 내보낸다(워크플로는 `python -u`). 판매점은 10쪽마다 `N/1448쪽, 경과 M분`, 실패하면 `실패 지점: N쪽, K번째 요청, 시작 M분 뒤`.
- 환경 변수: `COLLECTOR_CONTACT`(User-Agent 연락처, Secret), `COLLECTOR_INTERVAL`(요청 간격 초, 비우면 rounds 3 / stores 5), `JUSO_API_KEY`, `JUSO_COORD_API_KEY`(좌표제공 API 키가 따로일 때). 키가 없으면 지오코딩만 건너뛴다.
- Windows 콘솔에서 한글이 깨지면 `PYTHONIOENCODING=utf-8`.

| 종료 코드 | 뜻 | 기존 JSON |
|---|---|---|
| 0 | 성공 | 새 파일로 교체 |
| 2 | 접속 차단 (HTTP 403·429, 연결 거부·끊김, JSON 대신 HTML·점검 페이지) | 그대로 |
| 3 | 응답 형식 변경, 목록을 끝까지 못 받음, 판매점이 10% 넘게 줄어듦, 출력 형식 검사 실패 | 그대로 |
| 4 | (rounds) 짝지을 stores.json이 없음 → stores를 먼저 | 그대로 |
| 5 | 요청 간격 설정이 1초 미만이거나 숫자가 아님 → 실행 거부 | 그대로 |
| 6 | 시간 초과가 계속됨(IP 차단으로 봄) → 그날은 다시 하지 않음 | 그대로 |
| 10 | (stores_due) 받을 차례가 아님 | 그대로 |
