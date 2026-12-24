# 재빌드

준비물: Python 3(numpy, Pillow, opencv-python, imageio-ffmpeg), 원본 ISO, 나눔스퀘어네오·서울한강체·갈무리 글꼴, xdelta3. 저장소 최상위에 원본 ISO와 글꼴을 둔다.

```powershell
$env:PYTHONUTF8=1
python tools/dumpall.py          # 원본에서 work/raw.pack 생성
python tools/allimg.py           # 그림 목록 work/img.pkl 생성
python tools/movlogo.py GX_JP    # 오프닝 한글 제목 → work/mv/ko/GX_JP.SFD
python tools/build.py            # (Korean).iso 생성
python tools/verify.py           # 항목 손상·대사 제어 태그 검사
python tools/copies.py           # 같은 그림의 사본이 원문으로 남았는지 검사
xdelta3 -e -0 -S none -f -s 'Saint Seiya - Meiou Hades Juunikyuu-hen (Japan).iso' 'Saint Seiya - Meiou Hades Juunikyuu-hen (Korean).iso' Saint_Seiya_Hades_KO_v1.0.xdelta
```

`movlogo.py`에는 원본 ISO의 LBA 1867880에서 75,683,840바이트를 `work/t/GX_JP.SFD`로 꺼내 두어야 한다.

도구는 번역을 `trans/ko/`에서 읽는다(공개본은 `translation/`). 일본어 원문 표(`trans/ja.tsv`, `trans/pieces.tsv`)와 전작에서 가져온 그림(`trans/port_seiiki.pkl`)은 게임 데이터가 들어 있어 넣지 않았고, 도구 안의 원문은 `□`로 가렸다. 그래서 이 저장소만으로는 바로 빌드되지 않으며, 제작 방법을 살펴보기 위한 자료다.

`tools/emu.py`와 이를 쓰는 확인 도구는 `work/emu`에 휴대용 PCSX2(실행 파일 이름 `pcsx2-hades.exe`, PINE 포트 28067)가 있어야 동작한다.
