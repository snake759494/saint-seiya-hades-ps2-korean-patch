# 기술 설명

- **아카이브:** 게임 데이터는 ISO의 LBA 924494에 있는 AFS 하나에 들어 있고, 항목 다수가 CMPS(LZSS) 압축이다(`tools/afs.py`, `tools/lznb.py`). 모든 파일은 원래 자리와 섹터 수를 지키며, 바뀐 항목만 덮어쓴다(`tools/isobuild.py`).
- **텍스트:** FJF 컨테이너 안 UTF-16 문자열이다. 루비와 색·버튼 제어 코드를 지키고, 줄 폭이 원문의 가장 긴 줄을 넘지 않는지 검사한다(`tools/fjf.py`, `tools/textio.py`, `tools/check.py`).
- **글꼴:** `font.bin`은 16×22 4bpp 글리프 묶음이고, 실행 파일의 문자 코드 → 글리프 표(1,567쌍)를 함께 고쳐 한글을 넣는다(`tools/font.py`). 실행 파일이 바뀌므로 PCSX2 게임 CRC가 9051D2DF → 65EA7E49로 바뀐다.
- **그림 글자:** TIM2 텍스처 1,891종을 모두 검사했다. 원본 글자의 잉크 영역을 재고 바탕을 복원한 뒤 같은 자리·높이에 한글을 그리고, 원본 팔레트에서 가장 가까운 색으로 되돌린다(`tools/fit.py`, `tools/imgedit.py`, `tools/images.py`). 같은 그림의 사본이 원문으로 남지 않았는지 해시로 확인한다(`tools/copies.py`, `tools/audit.py`).
- **동영상:** 오프닝 `GX_JP.SFD`는 로고가 나오는 구간만 다시 인코딩해 아래에 한글 제목을 넣고, 원래 크기 그대로 Sofdec으로 다시 다중화한다(`tools/movlogo.py`, `tools/sofdec_remux.py`).
- **화면 확인:** PINE으로 메모리를 읽고 쓰는 도구로 스토리 이벤트 133개를 차례로 재생하면서 화면의 대사를 번호로 대조했다(`tools/full.py`, `tools/cap.py`, `tools/surv.py`).
- **16:9 와이드:** 공식 패치가 바꾸는 `0x162C68`의 명령(`lui v1,0x3F80` → `0x3F40`, 가로 비율 1.0 → 0.75)이 한글판 실행 파일에서도 같은 자리에 같은 값인 것을 확인하고 CRC만 바꿔 옮겼다(`patches/`).
