# renault-cafeteria

르노중앙연구소 카카오톡 채널에 올라오는 사내식당 메뉴를 모아서 한 페이지로 보여줍니다.

- GitHub Actions가 한국 시간 06:00~21:30 사이 30분마다 채널 게시물을 확인하고, 메뉴 이미지를 내려받아 GitHub Pages로 배포합니다.
- 이미지는 저장소에 커밋하지 않고 배포본에만 들어갑니다. 저장소 용량이 늘지 않아요.
- 페이지: `https://liopop622.github.io/renault-cafeteria/`

## 처음 설정

1. Settings → Pages → Build and deployment → Source를 **GitHub Actions**로 바꿉니다.
2. Actions 탭 → "메뉴 업데이트" → **Run workflow**로 한 번 실행합니다.

## 구조

| 파일 | 역할 |
|---|---|
| `scripts/build.py` | 채널 게시물 수집, 이미지 다운로드, `menu.json` 생성 (표준 라이브러리만 사용) |
| `site/index.html` | 메뉴 페이지. `menu.json`을 읽어 오늘 / 주간 / 다가오는 날 / 지난 메뉴로 정리 |
| `.github/workflows/update.yml` | 예약 실행 + Pages 배포 |

## 참고

- 카카오 채널의 비공식 주소(`rocket-web`)를 사용합니다. 구조가 바뀌면 수집이 실패하고, GitHub가 실패 알림 메일을 보냅니다.
- 저장소에 60일 동안 활동이 없으면 GitHub가 예약 실행을 멈춥니다. 알림 메일이 오면 Actions 탭에서 다시 켜면 됩니다.
