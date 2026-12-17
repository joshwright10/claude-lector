import { atom, read, update } from 'claude-code'
import type { EngineInterface, Register } from 'claude-code'

import type { View } from '../types'

const SPEEDS = [1, 1.2, 1.5, 2]
const IDLE: View = { state: 'idle', pos: 0, total: 0, isFinal: false, speed: 1.2, idx: 0, frac: 0 }
const answer = atom({ plugin: 'lector', key: 'answer' } as const, null)
const view = atom({ plugin: 'lector', key: 'view' } as const, IDLE)
// Set by the Speed button; null means the "speed" setting applies.
const speedOverride = atom({ plugin: 'lector', key: 'speedOverride' } as const, null)
// Per session: every new session starts with auto-read off.
const isAuto = atom({ plugin: 'lector', key: 'isAuto' } as const, false)
// Where each sentence being read sits in the reply's Markdown, for following along in the transcript.
const outline = atom({ plugin: 'lector', key: 'outline' } as const, null)

// Nerd Font glyphs: md-play, md-pause, md-stop, md-skip_previous, md-skip_next, md-chevron_double_left/right.
const GLYPHS = {
  play: '\u{F040A}', pause: '\u{F03E4}', stop: '\u{F04DB}',
  prevSentence: '\u{F04AE}', nextSentence: '\u{F04AD}',
  prevLine: '\u{F013D}', nextLine: '\u{F013E}', speed: '\u{F04C5}', toggleOn: '\u{F0521}', toggleOff: '\u{F0522}',
}
let hasIcons = true
// The settings from /config (plugin.json userConfig); a change there reloads the module.
let voice = 'bm_fable'
let defaultSpeed = 1.2
let isDictationPause = true
let isStopOnMessage = true
let followMode = 'sentence' // sentence: highlight and cursor; cursor: cursor only; off
let lastSpaceAt = 0
let lastDictationAt = 0

const NAV = [
  { key: 'prev-line', glyph: GLYPHS.prevLine, text: 'Line', plain: '< Line', unit: 'line', direction: 'prev' },
  { key: 'prev-sentence', glyph: GLYPHS.prevSentence, text: 'Sentence', plain: '< Sentence', unit: 'sentence', direction: 'prev' },
  { key: 'next-sentence', glyph: GLYPHS.nextSentence, text: 'Sentence', plain: 'Sentence >', unit: 'sentence', direction: 'next' },
  { key: 'next-line', glyph: GLYPHS.nextLine, text: 'Line', plain: 'Line >', unit: 'line', direction: 'next' },
]

const mmss = (s: number) =>
  `${Math.floor(s / 60)}:${String(Math.floor(s % 60)).padStart(2, '0')}`

// Runs one player command and stores the state it reports. A failure shows as idle.
async function ctl($: EngineInterface, args: string[], text?: string) {
  let reply: Record<string, unknown> = {}
  const speed = (await read($, speedOverride)) ?? defaultSpeed
  let next: View = { ...IDLE, speed }
  try {
    const env = await $.process.hookEnv()
    const ran = await $.process.run(
      ['python3', '-I', `${env.CLAUDE_PLUGIN_ROOT}/player/player.py`, ...args],
      {
        stdin: text,
        timeoutMs: 15000,
        env: { LECTOR_VOICE: voice, LECTOR_SPEED: String(speed) },
      },
    )
    reply = JSON.parse(ran.stdout)
    const { error, spans, ...status } = reply
    if (error) $.ui.toast(String(error))
    next = { ...next, ...status }
  } catch {
    // keep the idle view
  }
  await update($, view, () => next)

  return reply
}

// Starts reading and records where its sentences sit in the text, so the transcript can follow along.
async function startReading($: EngineInterface, text: string) {
  await ctl($, ['speak'], text)
  const out = await ctl($, ['outline'])
  if (Array.isArray(out.spans)) await update($, outline, () => ({ text, spans: out.spans as never }))
}

// The block split around the sentence being read, with a cursor at the word being read. Null leaves the block as it is.
async function followParts($: EngineInterface, block: string) {
  if (followMode === 'off') return null
  const v = await read($, view)
  const o = await read($, outline)
  if ((v.state !== 'playing' && v.state !== 'paused') || o === null) return null
  const base = block.indexOf(o.text)
  const span = o.spans[v.idx]
  if (base < 0 || !span) return null
  const sentence = block.slice(base + span[0], base + span[1])
  const space = sentence.lastIndexOf(' ', Math.floor((v.frac ?? 0) * sentence.length))
  const at = space < 0 ? 0 : space + 1

  return {
    before: block.slice(0, base + span[0]),
    marked: `${sentence.slice(0, at)}\u25B8${sentence.slice(at)}`,
    after: block.slice(base + span[1]),
  }
}

// Dictation streams its words into the prompt (origin "engine") and sends no key events while you hold space.
// Reading resumes once the dictated text has been quiet this long; pauses in speech can last 2 to 3 s.
const DICTATION_QUIET_MS = 4000
function resumeWhenQuiet($: EngineInterface, pausedAt: number) {
  $.clock.after(500, async () => {
    const lastActivity = Math.max(pausedAt, lastSpaceAt, lastDictationAt)
    if ((await $.clock.now()) - lastActivity < DICTATION_QUIET_MS) return resumeWhenQuiet($, pausedAt)
    if ((await read($, view)).state === 'paused') await ctl($, ['resume'])
  })
}

export const register: Register = (on, options) => {
  hasIcons = options.icons !== 'off'
  voice = typeof options.voice === 'string' ? options.voice : 'bm_fable'
  defaultSpeed = Number(options.speed) || 1.2
  isDictationPause = options.pauseOnDictation !== 'off'
  isStopOnMessage = options.stopOnMessage !== 'off'
  followMode = typeof options.followAlong === 'string' ? options.followAlong : 'sentence'

  on('session.start', async ($, e, next) => {
    $.clock.every(750, async () => {
      const state = (await read($, view)).state
      if (state === 'playing' || state === 'paused') await ctl($, ['status'])
    })

    return next(e)
  })

  // Keeps the new reply and resets the player, so the band offers Speak for it. Speaking starts when a button is pressed.
  // A message the person types ends the reading. Agent and task notifications do not.
  on('prompt.submit', async ($, e, next) => {
    try {
      const { state } = await read($, view)
      if (isStopOnMessage && (e.origin.kind === 'composer' || e.origin.kind === 'bridge') && !e.isMeta && (state === 'playing' || state === 'paused')) await ctl($, ['stop'])
    } catch {
      // never block the message
    }

    return next(e)
  })

  on('turn.complete', async ($, e, next) => {
    if (!e.agentId && e.reason === 'answer' && e.answer.trim()) {
      await update($, answer, () => e.answer)
      // speak replaces any reading in progress; stop alone resets the band for a manual Speak
      await (await read($, isAuto) ? startReading($, e.answer) : ctl($, ['stop']))
    }

    return next(e)
  })

  on('prompt.change', async ($, e, next) => {
    if (e.origin.kind === 'engine') lastDictationAt = await $.clock.now()

    return next(e)
  })

  // Holding the spacebar to dictate repeats the key a few milliseconds apart; typing never does.
  on('ui.key', { component: 'Prompt' }, async ($, e, next) => {
    if (isDictationPause && (e.key === ' ' || e.key === 'space')) {
      const now = await $.clock.now()
      const isHeld = now - lastSpaceAt < 150
      lastSpaceAt = now
      if (isHeld) {
        $.clock.after(0, async () => {
          if ((await read($, view)).state !== 'playing') return
          await ctl($, ['pause'])
          $.ui.toast('Lector paused for dictation. It resumes when you stop talking.')
          resumeWhenQuiet($, now)
        })
      }
    }

    return next(e)
  })

  // Follow along: the message being read gets a cursor at the current word.
  on('ui.render', { component: 'AssistantMessage' }, async ($, e, next) => {
    const parts = await followParts($, e.props.text)
    if (parts === null) return next(e)
    const { before, marked, after } = parts
    // Inline code is the one coloured style Markdown gives; it cannot hold marks, so they are dropped while the sentence is active.
    const isCode = followMode === 'sentence' && !/[|<>\n]/.test(marked)
    const flat = marked.replace(/\[([^\]]*)\]\([^)]*\)/g, '$1').replace(/[`*~]/g, '')
    const shown = isCode ? `\`${flat}\`` : marked

    return next({ ...e, props: { ...e.props, text: before + shown + after } })
  })

  on('ui.render', { component: 'AbovePrompt' }, async ($, e, next) => {
    const text = await read($, answer)
    const v = await read($, view)

    if (e.props.hasSurvey || (text === null && v.state === 'idle')) {
      return next(e)
    }

    const { Box, Button, Text } = $.ui.resolve(e)
    const speed = (await read($, speedOverride)) ?? defaultSpeed
    const auto = await read($, isAuto)
    const isActive = v.state === 'playing' || v.state === 'paused'
    const status = isActive
      ? `${v.state === 'paused' ? 'Paused' : 'Reading'} ${mmss(v.pos)} / ${mmss(v.total)}${v.isFinal ? '' : '+'}`
      : v.state === 'done'
        ? 'Finished'
        : 'Last reply ready'

    const g = (glyph: string) => (hasIcons ? `${glyph} ` : '')

    return (
      <Box>
        <Text color="green" bold>
          Lector -&gt;{' '}
        </Text>
        <Text dimColor>{status} </Text>
        {!isActive && text !== null && (
          <Button key="speak" label={`${g(GLYPHS.play)}Speak`} onPress={() => startReading($, text)} />
        )}
        {v.state === 'playing' && (
          <Button key="pause" label={`${g(GLYPHS.pause)}Pause`} onPress={() => ctl($, ['pause'])} />
        )}
        {v.state === 'paused' && (
          <Button key="resume" label={`${g(GLYPHS.play)}Resume`} onPress={() => ctl($, ['resume'])} />
        )}
        {(isActive || v.state === 'done') &&
          NAV.map(n => (
            <Button
              key={n.key}
              label={hasIcons ? `${n.glyph} ${n.text}` : n.plain}
              onPress={() => ctl($, ['step', n.unit, n.direction])}
            />
          ))}
        {isActive && (
          <Button key="stop" onPress={() => ctl($, ['stop'])}>
            <Text color="red">{`${g(GLYPHS.stop)}Stop`}</Text>
          </Button>
        )}
        <Button key="auto" onPress={() => update($, isAuto, was => !was)}>
          {auto ? (
            <Text color="green">{`${g(GLYPHS.toggleOn)}Auto-read on`}</Text>
          ) : (
            <Text dimColor>{`${g(GLYPHS.toggleOff)}Auto-read off`}</Text>
          )}
        </Button>
        <Button
          key="speed"
          label={`${g(GLYPHS.speed)}${speed}x`}
          onPress={() => {
            const at = SPEEDS.findIndex(x => x >= speed)
            const faster = SPEEDS[(at + 1) % SPEEDS.length]
            return update($, speedOverride, () => faster).then(() => ctl($, ['speed', String(faster)]))
          }}
        />
      </Box>
    )
  })
}
