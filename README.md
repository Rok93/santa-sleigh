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

## 참고 / Notes

- 터미널에서만 표시됩니다. Terminal only.
- 응답의 글자 수만 세어 속도에 씁니다. 내용을 저장하거나 전송하지 않습니다.
  It only counts streamed characters to set the speed; nothing is stored or sent.

## 출처 / Credits

- Fork of **taxi-horse** by felix980131 (MIT). See [LICENSE](LICENSE).
- Gallop frames are based on Eadweard Muybridge's photographs (1887, public domain).
