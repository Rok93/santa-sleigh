# santa-sleigh

Claude Code가 작업하는 동안 스피너 옆에서 루돌프가 산타 썰매를 끕니다. 토큰이 빠르게 나올수록 더 빨리 달립니다.

Rudolph pulls Santa's sleigh beside the Claude Code working spinner, faster as more tokens stream.

![Rudolph pulling Santa's sleigh beside the spinner](assets/demo.gif)

> 플러그인 프레임으로 그린 이미지이며 실제 터미널 녹화가 아닙니다. Rendered from the plugin's own frames, not a terminal recording.

## 설치 / Install

Claude Code에서 입력하세요. Run in Claude Code:

```
/plugin marketplace add Rok93/santa-sleigh
/plugin install santa-sleigh@santa-sleigh
```

## 캐릭터 고르기 / Pick a character

`/config`에서 `Character` 항목을 바꾸면 바로 적용됩니다. Change `Character` in `/config`; it applies right away.

| 값 / Value | 캐릭터 / Character |
| --- | --- |
| `santa` (기본 / default) | 루돌프가 끄는 산타 썰매 / Rudolph pulling Santa's sleigh |
| `horse` | 택시미터기 말 (taxi-horse 원본) / the plain taxi-meter horse |
| `cat-mouse` | 치즈를 든 쥐를 쫓다가 덮치고 놓치는 고양이 / a cat that chases, pounces on and misses a mouse carrying off the cheese |
| `banana-crew` | 바나나를 쫓다가 연쇄 추돌해 도미노처럼 쓰러지는 노란 꼬마 셋 / three little yellow fellows who chase a banana, pile into each other and topple like dominoes |
| `nion` | 직접 만든 프레임. `python3 scripts/set_custom.py frames.json`으로 넣습니다 / your own frames, installed with `python3 scripts/set_custom.py frames.json` |

`cat-mouse`:

![A cat chasing a mouse beside the spinner](assets/demo-cat-mouse.gif)

`nion` (직접 만든 프레임 / your own frames):

프레임 JSON을 만들어 넣으면 `nion`이 그 그림으로 달립니다. 넣기 전에는 기본 캐릭터가 나옵니다.
Make a frames JSON and install it; `nion` then runs your drawing. Until then it shows the default character.

```
python3 scripts/set_custom.py frames.json
```

JSON은 프레임 > 행 > `[색, 점자 문자열]` 구간의 목록입니다. 색은 `#RRGGBB` 또는 `null`(빈 칸)이고, 모든 프레임의 행 수와 칸 수가 같아야 합니다. 아래는 2칸 x 1행짜리 2프레임 예시입니다.
The JSON is a list of frames > rows > `[color, braille text]` segments. A color is `#RRGGBB` or `null` (blank cells), and every frame needs the same rows and cells. A two-frame example, 2 cells x 1 row:

```json
[
  [[["#FFC107", "⣿"], [null, "⠀"]]],
  [[[null, "⠀"], ["#FFC107", "⣿"]]]
]
```

그리는 스크립트는 `scripts/banana_crew.py`를 참고하세요. 넣은 뒤에는 `.claude-plugin/plugin.json`의 `version`을 올리고 플러그인을 갱신해야 적용됩니다.
See `scripts/banana_crew.py` for a drawing script. After installing, bump `version` in `.claude-plugin/plugin.json` and update the plugin to apply.

## 참고 / Notes

- 터미널에서만 표시됩니다. Terminal only.
- 응답의 글자 수만 세어 속도에 씁니다. 내용을 저장하거나 전송하지 않습니다.
  It only counts streamed characters to set the speed; nothing is stored or sent.

## 출처 / Credits

- Fork of **taxi-horse** by felix980131 (MIT). See [LICENSE](LICENSE).
- Gallop frames are based on Eadweard Muybridge's photographs (1887, public domain).
