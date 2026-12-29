import { atom, read, update } from 'claude-code'
import type { Register } from 'claude-code'

// Rough token estimate from streamed characters; good enough to drive speed.
const CHARS_PER_TOKEN = 4
// Write the running total at most once per this many characters, to limit redraws.
const WRITE_EVERY_CHARS = 40

const tokens = atom({ plugin: 'santa-sleigh', key: 'tokens' } as const, 0)

export const register: Register = (on, options) => {
  // Set in /config; a change there reloads this module with the new value.
  const character = typeof options.character === 'string' ? options.character : 'santa'

  on('turn.step', async function* ($, e, next) {
    const stream = next(e)
    let pending = 0
    for await (const chunk of stream) {
      if (chunk.kind === 'text' || chunk.kind === 'thinking') pending += chunk.text.length
      else if (chunk.kind === 'input') pending += chunk.json.length
      if (pending >= WRITE_EVERY_CHARS) {
        const add = pending / CHARS_PER_TOKEN
        pending = 0
        await update($, tokens, (n) => n + add)
      }
      yield chunk
    }
    if (pending > 0) await update($, tokens, (n) => n + pending / CHARS_PER_TOKEN)
    return await stream.result
  })

  on('ui.render', { component: 'Spinner' }, async ($, e, next) => {
    const line = await next(e)
    if (e.surface !== 'terminal') return line
    const { Box, Client } = $.ui.resolve(e)
    const total = await read($, tokens)
    return (
      <Box flexDirection="row">
        <Client key="santa-sleigh" module="./sleigh.tsx" props={{ tokens: total, character }} />
        {line}
      </Box>
    )
  })
}
