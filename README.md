# 세인트 세이야 명왕 하데스 12궁편 PS2 한글패치

PS2 일본판 **聖闘士星矢 冥王ハーデス十二宮編 (SLPS-25744)**용 비공식 한국어 패치입니다. 스토리 대사·나레이션·메뉴·기술 이름과 그림 글자를 모두 한국어로 바꿨고 **16:9 와이드 패치**를 함께 제공합니다. 현재 배포판은 **v1.0 (2026-12-24)**입니다.

[패치 다운로드](https://github.com/snake759494/saint-seiya-hades-ps2-korean-patch/releases/latest) · [16:9 와이드 패치](#169-와이드-패치-pcsx2) · [기술 설명](docs/TECHNICAL.md) · [재빌드](docs/BUILD.md) · [변경 기록](CHANGELOG.md) · [권리 안내](RIGHTS.md)

릴리즈 첨부 파일은 한글패치 **Saint_Seiya_Hades_KO_v1.0.xdelta**와 와이드 패치 **SLPS-25744_65EA7E49.pnach**(한글판용)입니다. 원본 및 완성 ISO, 추출한 게임 파일, 글꼴 파일, 외부 실행 파일은 포함하지 않습니다.

![타이틀](docs/images/01_title.jpg)

## 게임 소개 및 대상 버전

딤프스가 개발하고 반다이남코게임스가 2007년 2월 1일 일본에서 낸 3D 대전 격투 게임으로, 「세인트 세이야 성역 12궁편」의 후속작입니다. 『세인트 세이야』의 명왕 하데스 십이궁편을 다뤄, 되살아나 하데스 쪽에 선 옛 골드 세인트들과 성역을 지키는 세인트들의 싸움을 그립니다. 스토리 모드 **명왕 하데스 12궁**, 대전 모드 **천일전쟁**, 연속 대전 **세인트 신화**, 체력이 다할 때까지 싸우는 **영원의 전장**, 클리어 시간을 겨루는 **광속의 사투**, 모은 자료를 보는 **세이야의 휴일**이 있습니다.

전작 한글패치: [세인트 세이야 성역 12궁편](https://github.com/snake759494/saint-seiya-sanctuary-ps2-korean-patch)

## 적용할 원본

| 확인 대상 | 값 |
| --- | --- |
| 원본 파일 | `Saint Seiya - Meiou Hades Juunikyuu-hen (Japan).iso` |
| 원본 크기 | 3,997,761,536 바이트 |
| 원본 MD5 | `8613205c2a052b62481d06a2413378e0` |
| 원본 SHA-256 | `f631e8258021c73cdd360225ccdd4cd061ed6a1003a4f287f3f291f758bf8901` |
| xdelta 크기 | 8,571,142 바이트 |
| xdelta SHA-256 | `a76909fb27a0be27b09573a820a44600cfdb12350e245210029744de36604031` |
| 결과 크기 | 3,997,761,536 바이트 |
| 결과 MD5 | `5aa08e0ec434cea63e9ab75dd0b6a939` |
| 결과 SHA-256 | `af85e5379b023a4cfd953ed1a697c08174c195b65e15f9cfcebc79defcd38624` |

원본 게임 파일은 사용자가 별도로 준비해야 합니다. 다른 패치가 적용된 ISO에 덧씌우지 말고 항상 위 원본에 적용하세요. CHD나 CSO에는 적용되지 않으니 ISO로 바꾼 뒤 적용해야 합니다.

## 패치 적용 방법

1. 릴리즈에서 `Saint_Seiya_Hades_KO_v1.0.xdelta`를 받습니다(약 8.6MB).
2. xdeltaUI의 **Apply Patch** 탭에서 **Patch**에 xdelta 파일, **Source File**에 원본 ISO, **Output File**에 새 이름(예: `Saint Seiya - Meiou Hades Juunikyuu-hen (Korean).iso`)을 지정하고 **Patch**를 누릅니다.
3. 결과 ISO의 해시를 위 표와 비교한 뒤 PCSX2에서 엽니다.

명령줄에서는 다음과 같이 적용합니다.

```powershell
.\xdelta3.exe -d -s '.\Saint Seiya - Meiou Hades Juunikyuu-hen (Japan).iso' '.\Saint_Seiya_Hades_KO_v1.0.xdelta' '.\Saint Seiya - Meiou Hades Juunikyuu-hen (Korean).iso'
```

원본·패치·결과 해시를 자동 검사하는 도구도 있습니다(Python 3 필요).

```powershell
python tools/apply_release.py --xdelta '.\xdelta3.exe' --source '.\Saint Seiya - Meiou Hades Juunikyuu-hen (Japan).iso' --patch '.\Saint_Seiya_Hades_KO_v1.0.xdelta' --output '.\Saint Seiya - Meiou Hades Juunikyuu-hen (Korean).iso'
```

패치판은 실행 파일이 달라 원본판 세이브 스테이트를 쓸 수 없습니다. 이어 하기는 게임 안 메모리 카드 저장으로 하세요.

## 16:9 와이드 패치 (PCSX2)

게임 옵션에 와이드 화면 설정이 없습니다. PCSX2에 들어 있는 일본 원본용 패치는 한글판에 적용되지 않으므로, **한글판에 맞게 옮긴 패치**를 함께 배포합니다. 쓰지 않아도 한글패치는 그대로 작동합니다.

1. `SLPS-25744_65EA7E49.pnach`를 PCSX2의 `patches` 폴더에 넣습니다. 파일 이름은 바꾸지 마세요. 폴더는 PCSX2 메뉴 **도구 → 데이터 폴더 열기**로 찾을 수 있고, 설치판은 보통 `문서\PCSX2\patches`, 포터블판은 PCSX2 폴더 안의 `patches`입니다.
2. PCSX2 게임 목록에서 게임을 오른쪽 클릭 → **속성 → 패치**에서 **Widescreen 16:9**를 켭니다.
3. 게임을 완전히 종료한 뒤 다시 실행합니다. 화면 비율은 패치가 자동으로 16:9로 바꿉니다.

- **대전·3D 이벤트:** 시야가 좌우로 넓어지고 캐릭터 비율이 맞습니다.
- **메뉴·체력 표시·자막·만화 그림·동영상:** 2D라서 화면에 맞춰 가로로 늘어나 보입니다.

문제가 있을 때:

- **패치 탭에 항목이 없을 때:** 게임 속성의 CRC가 `65EA7E49`인지, 파일이 `patches` 폴더 바로 아래에 있는지 확인하세요. CRC가 다르면 다른 버전입니다. 일본 원본(CRC `9051D2DF`)은 PCSX2에 들어 있는 패치를 쓰세요.
- **켰는데 그대로일 때:** 게임을 완전히 껐다가 켜세요.

| | |
| --- | --- |
| ![16:9 와이드 대전](docs/images/13_wide_1.jpg) | ![16:9 와이드 이벤트](docs/images/14_wide_2.jpg) |

## 작업 내용과 범위

| 구분 | 내용 |
| --- | --- |
| 스토리 | 명왕 하데스 12궁 대사·나레이션·회상·선택지, 보너스 결말 3개, 스태프롤 |
| 다른 모드 | 세인트 신화·영원의 전장 이벤트, 세이야의 휴일 메뉴와 해설 |
| 메뉴 | 메인 메뉴와 모드 설명, 옵션, 일시정지, 커맨드 리스트, 저장/불러오기, 메모리 카드 안내 |
| 이름 | 캐릭터·클로스·서플리스·기술·스테이지 |
| 그림 글자 | 메뉴 제목, 궁 이름 명판, 로딩 화면 조작 설명, 결과, 필살기 글씨 등(원본 위치·크기를 재서 맞춤) |
| 타이틀·동영상 | 로고는 원본 그대로 두고 아래에 작은 한글 제목 |
| 와이드 | PCSX2용 16:9 패치 |
| 번역하지 않은 것 | 원본의 영문 표기(READY, YOU WIN, NEXT ENEMY, 체력 표시의 영문 이름 등), 일본어 로고, 음성 |

모든 문장은 기계 번역 없이 직접 번역했습니다. 번역 규칙은 [translation/conventions.md](translation/conventions.md)에 있습니다.

## 스크린샷

| | |
| --- | --- |
| ![메인 메뉴](docs/images/02_menu.jpg) | ![이야기 선택](docs/images/03_story.jpg) |
| ![프롤로그](docs/images/04_prologue.jpg) | ![이벤트](docs/images/05_event.jpg) |
| ![대전](docs/images/06_battle.jpg) | ![커맨드 리스트](docs/images/07_command.jpg) |
| ![조작 설명](docs/images/08_loading.jpg) | ![세인트 신화](docs/images/09_legend.jpg) |
| ![세인트 신화 이벤트](docs/images/10_legend_event.jpg) | ![세이야의 휴일](docs/images/11_holiday.jpg) |

![오프닝 동영상](docs/images/12_opening.jpg)

## 검증 범위와 제한

- 원본 ISO → xdelta → 결과 ISO의 바이트 단위 일치.
- 완성 ISO의 모든 대사 수·제어 태그를 원본과 대조, 게임 안 그림 1,891종을 모두 검사.
- PCSX2에서 테스트용 치트를 써 가며 확인: 스토리 이벤트 133개 전부 재생, 엔딩·스태프롤, 보너스 결말 3개, 천일전쟁, 세인트 신화 전체(마지막 결전까지), 영원의 전장·광속의 사투 진행과 결과, 세이야의 휴일, 옵션, 저장/불러오기 안내.
- 와이드 패치는 pnach를 `patches` 폴더에 넣는 방식으로 대전과 이벤트 장면을 확인.

**이벤트와 전투를 치트로 건너뛰며 본 것이라 처음부터 끝까지 정상적으로 이어서 플레이하지는 않았고, PS2 실기에서는 확인하지 못했습니다.** 마지막에 고친 용어 몇 곳(하프, 세븐센시즈 등)은 고친 뒤 화면으로 다시 보지 않았습니다. 오류 제보에는 패치 버전, PCSX2 버전, 화면과 재현 순서를 적어 주세요. 게임 ISO나 추출 파일은 첨부하지 마세요.

## 저장소 구성 및 권리

- `translation/`: 한국어 번역과 번역 규칙(일본어 원문은 뺌)
- `tools/`: 제작·검사 도구와 패치 적용(`apply_release.py`)
- `patches/`: PCSX2용 16:9 와이드 패치
- `docs/`, `validation/`, `LICENSES/`: 문서, 해시 기록, 글꼴 라이선스

이 프로젝트는 공식 한국어판이 아니며 권리자의 지원·승인을 뜻하지 않습니다. [글꼴 출처](docs/FONT_CREDITS.md)와 [권리 안내](RIGHTS.md)를 참고하세요.
